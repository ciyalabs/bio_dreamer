"""Steps 3.1-3.3 — train World Model B and log the collapse gate every run.

    python -I scripts/train_wm_b.py --dry-run
    python -I scripts/train_wm_b.py --assay GFP_AEQVI_Sarkisyan_2016 --epochs 30

Uses the **`planning` instance** (Step 0.3's two-instance rule). The `benchmark` assays
are the reward model's evaluation set and must not be trained on here.

The loss is

    L = w(epoch) * ||f(h_t, a) - sg[h_{t+1}]||^2      dynamics, ramped
      + CE(position) + CE(amino acid)                 inverse dynamics
      + reward MSE                                    gives the latent something to hold
      + lambda * SIGReg(h)                            the only anti-collapse term

with `sg` a stop-gradient and no EMA target, per the registered design. `w` is zero for
`--warmup` epochs and then ramps, so the inverse and reward heads shape the latent before
the dynamics loss -- whose target is produced by the adapter it is training -- can start
flattening it.

Collapse diagnostics are written for **every epoch**, not just the last, because the
question Step 3.2 asks is whether the representation degrades over training.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn

from biodreamer import tracking
from biodreamer.reward.data import assays_for
from biodreamer.world_model import (
    ResidueWorldModelA,
    ResidueWorldModelB,
    WorldModelB,
    build,
    diagnostics,
    dynamics_weight,
    residue_diagnostics,
    split,
)

OUT = Path("data/processed/wm_b.json")
# plan.yaml step 3.2. The ORIGINAL floor is kept and still reported: it is a fraction of
# d_model, it reads +0.022, and it is recorded as a FAIL. It was superseded on 2026-11-28
# because it is arithmetically unreachable -- the frozen encoder's own states have
# effective rank 6.6-21.8 of 1280 -- not because it was merely unmet.
RANK_FLOOR = 0.5                 # latent_effective_rank_ratio, superseded, still reported
PRESERVED_FLOOR_MEAN = 0.7       # rank_preserved_vs_input, mean over assays
PRESERVED_FLOOR_MIN = 0.5        # rank_preserved_vs_input, worst assay
# Strengthened 2026-11-29 (plan.yaml step 3.2). The rank clauses are one-sided: an
# UNTRAINED adapter preserves 0.71-0.79 of the input rank (scripts/where_rank_dies.py),
# so they can be cleared by a model that has learned nothing. These require the model to
# also be a model, at a level the --latent-norm configuration already meets.
ONE_STEP_CEIL_MEAN = 0.25        # one_step_vs_identity, mean over assays
ONE_STEP_CEIL_MAX = 0.5          # one_step_vs_identity, worst assay


def run_residue(tr, args, device) -> dict:
    """Step 3.1 proper: the per-residue state.

    The state table is a disk-backed memmap of 26-52 GB, so unlike `run_one` this never
    holds it in memory: each batch reads only the 2 * batch states it touches. That makes
    the batch size a memory decision about the GPU, not about the assay.
    """
    torch.manual_seed(args.seed)
    z = tr.z                                   # (n_states, L, 1280) memmap view
    length = z.shape[1]
    tokens = torch.tensor(tr.tokens, device=device) if tr.tokens is not None else None
    if args.token_loss != "none" and tokens is None:
        raise ValueError("--token-loss needs per-residue tokens, which only the "
                         "residue state carries")
    pos_all = torch.tensor(tr.position)
    aa_all = torch.tensor(tr.aa)
    y = torch.tensor(tr.score)
    y = (y - y.mean()) / (y.std() + 1e-8)

    itr, iva = split(len(tr), seed=args.seed)
    # Phase 4's three arms go through THIS path, not a second script, so the data, the
    # splits, the seeds, the auxiliary losses and the diagnostics are identical by
    # construction and H2 compares dynamics heads rather than training harnesses.
    common = dict(
        d_in=z.shape[2], d_model=args.d_model, length=length,
        latent_norm=args.latent_norm, adapter_mode=args.adapter,
        recon=args.recon_weight > 0, seed=args.seed,
    )
    if args.arch == "b":
        model = ResidueWorldModelB(**common).to(device)
    else:
        model = ResidueWorldModelA(
            **common, mode=args.arch, n_steps=args.sample_steps,
        ).to(device)
    # Weight decay must NOT touch an orthogonal parametrisation's coordinates. Those
    # coordinates are Householder reflectors, not the weight: the weight they generate
    # already has all singular values equal to 1, so decaying them cannot shrink it --
    # it only corrupts them. Measured: with weight_decay=1e-4 on the reflectors, the
    # adapter weight goes to EXACTLY zero on the first AdamW step and stays there, which
    # would have been reported as a total collapse caused by the fix meant to prevent it.
    decay, no_decay = [], []
    for n_, q in model.named_parameters():
        if q.requires_grad:
            (no_decay if "parametrizations" in n_ else decay).append(q)
    opt = torch.optim.AdamW(
        [{"params": decay, "weight_decay": 1e-4},
         {"params": no_decay, "weight_decay": 0.0}], lr=args.lr)
    ce = nn.CrossEntropyLoss()

    # Remedy 2 on Step 3.2's ladder: an EMA target encoder. World Model B removes it by
    # design -- SIGReg is meant to replace teacher-student machinery -- so switching it
    # on is a deviation from the registered architecture, taken only if remedy 1 fails.
    # The dynamics target then comes from a slowly-trailing copy of the adapter rather
    # than a stop-gradient on the adapter being trained, which removes the degenerate
    # solution of flattening the target to make the loss small.
    target_adapter = None
    if args.ema_decay > 0:
        import copy  # noqa: PLC0415
        target_adapter = copy.deepcopy(model.adapter).to(device)
        for q in target_adapter.parameters():
            q.requires_grad_(False)

    def gather(rows: np.ndarray) -> torch.Tensor:
        return torch.from_numpy(np.asarray(z[rows], dtype=np.float32)).to(device)

    history = []
    for epoch in range(args.epochs):
        model.train()
        w = dynamics_weight(epoch, args.warmup, args.ramp)
        # The self-consistency term's own schedule. It bootstraps off the field it is
        # training, so it needs the flow term to have grounded that field first.
        sc_w = args.shortcut_weight * dynamics_weight(
            epoch, args.warmup + args.shortcut_warmup, args.shortcut_ramp)
        perm = itr[np.random.default_rng(args.seed + epoch).permutation(len(itr))]
        tot = {"dyn": 0.0, "inv": 0.0, "rew": 0.0, "sig": 0.0, "tok": 0.0,
               "con": 0.0, "rec": 0.0}
        nb = 0
        for s0 in range(0, len(perm), args.batch):
            b = perm[s0 : s0 + args.batch]
            if len(b) < 8:
                continue
            z_dst = gather(tr.dst[b])
            h_t = model.encode(gather(tr.src[b]))
            h_next = model.encode(z_dst)
            if target_adapter is not None:
                with torch.no_grad():
                    h_target = target_adapter(z_dst)
            else:
                h_target = h_next.detach()
            pos = pos_all[b].to(device)
            aa = aa_all[b].to(device)
            # World Model A regresses a velocity field instead of a point, so there is
            # no `pred` to difference. Its loss is multiplied by `d_model` to match B's
            # convention below of SUMMING over the feature axis: without that the
            # dynamics term would sit 256x lighter than l_inv, l_rew and l_sig and the
            # generative head would barely train, which would make H2 a statement about
            # loss weighting rather than about architectures.
            pred = None
            if args.arch == "b":
                pred = model.step(h_t, pos, aa)
            elif args.arch == "flow":
                l_dyn = args.d_model * model.dynamics_loss(
                    h_t, h_target, pos, aa, shortcut_weight=sc_w)
            else:
                l_dyn = args.d_model * model.dynamics_loss(h_t, h_target, pos, aa)
            # Sum over the FEATURE axis, mean over residues and batch. Summing over
            # L*d_model instead -- the obvious `.flatten(1).sum(-1)` -- makes this term
            # L times heavier than it is in the pooled model (235x on D7PM05, 735x on
            # CAPSD) while l_inv, l_rew and l_sig keep their scale. The cheapest way to
            # minimise a dynamics loss that dominates everything is to make the target
            # constant, so the model collapses the latent on purpose. Measured: with the
            # L-summed version D7PM05 scored rank_preserved_vs_input 0.025. This matches
            # `run_one`'s per-state convention, one row at a time.
            if pred is not None:
                l_dyn = (pred - h_target).pow(2).sum(-1).mean()
            lp, la = model.inverse_logits(h_t, h_next)
            l_inv = ce(lp, pos) + ce(la, aa)
            l_rew = (model.predict_reward(h_next) - y[tr.dst[b]].to(device)).pow(2).mean()
            l_sig = model.sigreg(model.rows(h_next))
            # fraction of input variance left UNexplained by a linear read-out of the
            # latent: 0 is perfect recovery, 1 is predicting the input's mean. Scaling it
            # this way makes it comparable to the other terms and makes the logged value
            # directly interpretable as 1 - R^2.
            l_rec = torch.zeros((), device=device)
            if args.recon_weight > 0:
                l_rec = ((model.reconstruct(h_next) - z_dst).pow(2).mean()
                         / z_dst.var().clamp(min=1e-8))
            # Remedy 1 on Step 3.2's registered ladder. `mutated` is the ladder's own
            # wording -- the token at the substituted site only -- and `all` is the
            # stronger MLM-style anchor over every residue. Both are reported; neither
            # is chosen by which one clears the gate.
            l_tok = torch.zeros((), device=device)
            if args.token_loss != "none":
                tgt = tokens[tr.dst[b]]                       # (B, L)
                logits = model.token_logits(h_next)           # (B, L, 20)
                if args.token_loss == "mutated":
                    rows_ = torch.arange(len(b), device=device)
                    l_tok = ce(logits[rows_, pos], tgt[rows_, pos])
                else:
                    l_tok = ce(logits.reshape(-1, logits.shape[-1]), tgt.reshape(-1))
            # remedy 3: action-contrastive (AC-MTM). Ramped with the dynamics loss,
            # because it is a statement about the dynamics head and is meaningless
            # before that head has started training.
            l_con = torch.zeros((), device=device)
            # skip it entirely while the dynamics weight is zero: the term is a
            # statement about the dynamics head, it is multiplied by `w` anyway, and it
            # costs n forward passes of that head per batch -- about 15% of a 20-epoch
            # run spent computing a loss that is then multiplied by nothing.
            if args.contrastive > 0 and w > 0:
                l_con = model.contrastive(h_t, h_next, pos, aa, args.temperature)
            loss = (w * l_dyn + args.inverse_weight * l_inv + l_rew
                    + args.sigreg * l_sig
                    + args.token_weight * l_tok + w * args.contrastive * l_con
                    + args.recon_weight * l_rec)
            opt.zero_grad()
            loss.backward()
            if args.clip_grad > 0:
                nn.utils.clip_grad_norm_(model.parameters(), args.clip_grad)
            opt.step()
            tot["dyn"] += float(l_dyn)
            tot["inv"] += float(l_inv)
            tot["rew"] += float(l_rew)
            if target_adapter is not None:
                with torch.no_grad():
                    for q, o in zip(target_adapter.parameters(),
                                    model.adapter.parameters()):
                        q.mul_(args.ema_decay).add_(o, alpha=1 - args.ema_decay)
            tot["sig"] += float(l_sig)
            tot["tok"] += float(l_tok)
            tot["con"] += float(l_con)
            tot["rec"] += float(l_rec)
            nb += 1
            if nb % 50 == 0:
                print(f"    ep{epoch} batch {nb}/{len(perm) // args.batch}", flush=True)

        vb = iva[: args.val_batch]
        d = residue_diagnostics(
            model, gather(tr.src[vb]), gather(tr.dst[vb]),
            pos_all[vb].to(device), aa_all[vb].to(device),
        )
        d.update({k: v / max(nb, 1) for k, v in tot.items()})
        d["epoch"] = epoch
        d["dynamics_weight"] = w
        history.append(d)
        print(
            f"  ep{epoch:>3d} w={w:.2f} dyn={d['dyn']:.4f} inv={d['inv']:.4f} "
            f"rew={d['rew']:.4f} sig={d['sig']:.4f} con={d['con']:.4f} "
            f"rec={d['rec']:.4f} | "
            f"preserved={d['rank_preserved_vs_input']:.3f} "
            f"pos@1={d['inverse_position_top1']:.3f} "
            f"vs_identity={d['one_step_vs_identity']:.3f}",
            flush=True,
        )
    out = {"history": history, "final": history[-1], "n_transitions": len(tr),
           "length": length, "state": "residue"}
    if args.save_checkpoint:
        ck = Path(args.save_checkpoint) / f"wm_residue__{tr.assay}.pt"
        ck.parent.mkdir(parents=True, exist_ok=True)
        torch.save({"model": model.state_dict(), "config": vars(args),
                    "assay": tr.assay, "length": length}, ck)
        print(f"  checkpoint -> {ck} ({ck.stat().st_size / 1e6:.0f} MB)")
        out["checkpoint"] = str(ck)
    return out


def run_one(tr, args, device) -> dict:
    torch.manual_seed(args.seed)
    z = torch.tensor(tr.z, device=device)
    src = torch.tensor(tr.src, device=device)
    dst = torch.tensor(tr.dst, device=device)
    pos = torch.tensor(tr.position, device=device)
    aa = torch.tensor(tr.aa, device=device)
    y = torch.tensor(tr.score, device=device)
    y = (y - y.mean()) / (y.std() + 1e-8)

    itr, iva = split(len(tr), seed=args.seed)
    itr_t = torch.tensor(itr, device=device)
    iva_t = torch.tensor(iva, device=device)

    model = WorldModelB(
        d_in=z.shape[1], d_model=args.d_model,
        length=int(pos.max().item()) + 1, seed=args.seed,
    ).to(device)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)
    ce = nn.CrossEntropyLoss()

    history = []
    for epoch in range(args.epochs):
        model.train()
        w = dynamics_weight(epoch, args.warmup, args.ramp)
        perm = itr_t[torch.randperm(len(itr_t), device=device)]
        tot = {"dyn": 0.0, "inv": 0.0, "rew": 0.0, "sig": 0.0}
        nb = 0
        for s0 in range(0, len(perm), args.batch):
            b = perm[s0 : s0 + args.batch]
            if len(b) < 8:
                continue
            # encode only the rows this batch touches. Encoding the whole state table
            # here costs ~50x on PHOT (86,313 states against a 512-row batch) and buys
            # nothing: no loss term reads a state outside the batch.
            h_t = model.encode(z[src[b]])
            h_next = model.encode(z[dst[b]])
            pred = model.step(h_t, pos[b], aa[b])
            l_dyn = (pred - h_next.detach()).pow(2).sum(-1).mean()
            lp, la = model.inverse_logits(h_t, h_next)
            l_inv = ce(lp, pos[b]) + ce(la, aa[b])
            l_rew = (model.predict_reward(h_next) - y[dst[b]]).pow(2).mean()
            l_sig = model.sigreg(h_next)
            loss = (w * l_dyn + args.inverse_weight * l_inv + l_rew
                    + args.sigreg * l_sig)
            opt.zero_grad()
            loss.backward()
            if args.clip_grad > 0:
                nn.utils.clip_grad_norm_(model.parameters(), args.clip_grad)
            opt.step()
            tot["dyn"] += float(l_dyn)
            tot["inv"] += float(l_inv)
            tot["rew"] += float(l_rew)
            tot["sig"] += float(l_sig)
            nb += 1

        d = diagnostics(model, z, src[iva_t], dst[iva_t], pos[iva_t], aa[iva_t])
        d.update({k: v / max(nb, 1) for k, v in tot.items()})
        d["epoch"] = epoch
        d["dynamics_weight"] = w
        history.append(d)
        print(
            f"  ep{epoch:>3d} w={w:.2f} dyn={d['dyn']:.4f} inv={d['inv']:.4f} "
            f"rew={d['rew']:.4f} sig={d['sig']:.4f} | rank_ratio={d['latent_effective_rank_ratio']:.3f} "
            f"pos@1={d['inverse_position_top1']:.3f} vs_identity={d['one_step_vs_identity']:.3f}",
            flush=True,
        )
    return {"history": history, "final": history[-1], "n_transitions": len(tr)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--assay", default=None, help="default: every planning assay")
    ap.add_argument("--epochs", type=int, default=20)
    ap.add_argument("--warmup", type=int, default=3)
    ap.add_argument("--ramp", type=int, default=5)
    ap.add_argument("--batch", type=int, default=512)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--d-model", type=int, default=256)
    ap.add_argument("--sigreg", type=float, default=1.0)
    ap.add_argument(
        "--token-loss", default="none", choices=["none", "mutated", "all"],
        help="remedy 1 on Step 3.2's ladder: an explicit token readout from the latent. "
             "'mutated' is the ladder's wording (the substituted site only); 'all' is "
             "the stronger MLM-style anchor over every residue.",
    )
    ap.add_argument("--token-weight", type=float, default=1.0)
    ap.add_argument(
        "--inverse-weight", type=float, default=1.0,
        help="weight on the inverse-dynamics cross-entropies. 1.0 is the registered "
             "architecture; 0 removes the head's gradient, which is Step 7.1's "
             "`abl_inverse_head`. Step 1.4 recovers position and residue at 0.999 from "
             "the FROZEN rows, so the term is expected to contribute almost nothing -- "
             "and that expectation is what the ablation is for.",
    )
    ap.add_argument(
        "--contrastive", type=float, default=0.0,
        help="remedy 3 on Step 3.2's ladder: weight on the action-contrastive (AC-MTM) "
             "term. Each state must match its own action's prediction better than every "
             "other action's in the batch, which a collapsed latent cannot do.",
    )
    ap.add_argument("--temperature", type=float, default=0.1)
    ap.add_argument(
        "--adapter", choices=["free", "orth", "frozen"], default="free",
        help="How the adapter's two Linear layers are trained. 'free' is the registered "
             "architecture. 'orth' keeps their rows orthonormal via an orthogonal "
             "parametrisation, which targets the measured cause of the Step 3.2 failure: "
             "the rank is destroyed inside those two matrices, while the same "
             "architecture at random init preserves 0.71-0.79 of the input rank. "
             "'frozen' holds them at init and is a CONTROL that bounds preservation.",
    )
    ap.add_argument(
        "--recon-weight", type=float, default=0.0,
        help="Weight on linear reconstruction of the 1280-d input row from the latent, "
             "reported as fraction of input variance UNexplained (so 0 is perfect and 1 "
             "is predicting the mean). The registered objective never asks the latent to "
             "retain the input's directions; this term's optimum is exactly the input's "
             "principal subspace. A deviation, reported as one.",
    )
    ap.add_argument(
        "--latent-norm", action="store_true",
        help="LayerNorm the adapter output. NOT part of the registered architecture: it "
             "removes a degenerate direction where the inverse and token cross-entropies "
             "are lowered simply by growing the latent's norm, which SIGReg cannot "
             "penalise because it is scale-invariant. A deviation, reported as one.",
    )
    ap.add_argument(
        "--ema-decay", type=float, default=0.0,
        help="remedy 2 on Step 3.2's ladder: 0 keeps the registered no-EMA design and "
             "takes the dynamics target from a stop-gradient on the online adapter. A "
             "value such as 0.996 trails a target copy instead. A deviation from the "
             "registered architecture, used only if remedy 1 fails.",
    )
    ap.add_argument("--max-transitions", type=int, default=60000)
    ap.add_argument(
        "--min-transitions", type=int, default=1000,
        help="skip an assay with fewer usable transitions than this. A transition needs "
             "BOTH endpoints in the pooled cache, and that cache was built for the H1 and "
             "literature splits rather than whole assays, so four planning assays fall "
             "below 1,000 and would contribute noise rather than signal. Skipped assays "
             "are recorded, not dropped quietly.",
    )
    ap.add_argument(
        "--arch", choices=["b", "flow", "ddpm"], default="b",
        help="dynamics head. 'b' is the registered deterministic residual head "
             "(Phase 3). 'flow' is conditional flow matching with the shortcut "
             "objective and 'ddpm' is a cosine-schedule diffusion, both over the SAME "
             "residual with the SAME conditioning network -- the three arms of H2.")
    ap.add_argument(
        "--sample-steps", type=int, default=4,
        help="K, the number of denoiser passes per transition at inference. A rollout "
             "costs N x H x K, so this is the feasibility knob Step 4.1 gates on. Must "
             "be a power of two: the shortcut objective trains dyadic step sizes only.")
    ap.add_argument(
        "--shortcut-warmup", type=int, default=0,
        help=(
            "Epochs to hold the self-consistency term at ZERO before ramping it in, on "
            "top of --warmup. The bootstrap distils the field into itself; with the "
            "default 0 it is live from the dynamics head's FIRST gradient step, so "
            "levels j=0..LOG2_STEPS-1 are trained only off a randomly-initialised field. "
            "Measured 2026-11-29 on PHOT: that diverges on 3/3 seeds (dyn 131 -> 6.1e17 "
            "in one epoch), and the same run WITHOUT the bootstrap never explodes. "
            "Default 0 keeps the registered Phase 4 arm reproducible."))
    ap.add_argument("--shortcut-ramp", type=int, default=5,
                    help="Epochs over which the self-consistency term ramps in after "
                         "--shortcut-warmup.")
    ap.add_argument(
        "--shortcut-weight", type=float, default=1.0,
        help="weight on the self-consistency term that makes few-step sampling work. "
             "0 disables it, which is the ablation showing what it buys.")
    ap.add_argument(
        "--clip-grad", type=float, default=0.0,
        help="gradient-norm clip. OFF by default so Phase 3's runs stay reproducible; "
             "the H2 comparison sets it for ALL THREE arms, because the generative "
             "arms need it and giving only them a stabiliser would confound H2.")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument(
        "--track-step", default="3.2",
        help="which plan step this run belongs to. Default 3.2, because that is what "
             "this script normally measures. An ABLATION of the architecture is not a "
             "reading of Step 3.2's gate and must not be averaged into it: three "
             "pooled-state runs recorded here on 2026-11-30 moved the gate's "
             "`rank_preserved_vs_input` mean from 0.1597 to 0.2725, because the tracker "
             "aggregates every run at a step. Pass the step the run actually belongs "
             "to, or `none` for a run that is evidence for a decision not yet taken.",
    )
    ap.add_argument(
        "--state", default="pooled", choices=["pooled", "residue"],
        help="'residue' is the state Step 3.1 registers and the one the amended Step 3.2 "
             "gate is read on; 'pooled' reproduces the superseded validation run.",
    )
    ap.add_argument("--val-batch", type=int, default=256,
                    help="per-residue only: validation transitions per diagnostic pass")
    ap.add_argument("--save-checkpoint", default=None,
                    help="per-residue only: directory for one checkpoint per assay")
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    names = [args.assay] if args.assay else list(assays_for("planning"))
    device = torch.device(args.device)
    print(f"device={device}  state={args.state}  assays={len(names)}  "
          f"max_transitions={args.max_transitions}")

    results: dict = {}
    skipped: dict = {}
    for n in names:
        t0 = time.time()
        # `or None` so 0 means UNCAPPED, matching scripts/encode_residue_states.py.
        # Without it the two scripts read the same flag differently: 0 asks the encoder
        # for every transition and asks `transition_index` for a sample of size zero,
        # and the run then skips every assay below --min-transitions with no error.
        # Measured 2026-11-30: fifteen Step 7.1 runs produced empty results that way.
        tr = build(n, max_transitions=args.max_transitions or None, seed=args.seed,
                   state=args.state)
        print(f"{n}: {len(tr):,} transitions over {len(tr.z):,} states, "
              f"transitions retained {tr.transition_coverage:.0%} "
              f"(variants cached {tr.coverage:.0%}) "
              f"({time.time() - t0:.0f}s to build)")
        if args.dry_run:
            continue
        if len(tr) < args.min_transitions:
            print(f"  SKIPPED: {len(tr):,} < --min-transitions {args.min_transitions:,}")
            skipped[n] = {"n_transitions": len(tr), "coverage": tr.coverage}
            continue
        results[n] = (run_residue if args.state == 'residue' else run_one)(
            tr, args, device
        )

    if args.dry_run:
        return 0

    finals = [r["final"] for r in results.values()]
    if not finals:
        # Every assay asked for fell below --min-transitions. That is a legitimate
        # outcome when the script is driven one assay at a time (phase3_pod.sh does
        # exactly that, and GCN4_YEAST has 144 transitions), so it is recorded and
        # exits clean rather than crashing the surrounding run on an empty min().
        print(f"\n  every assay was skipped below --min-transitions "
              f"{args.min_transitions:,}; no gate is read on this run")
        Path(args.out).write_text(json.dumps(
            {"summary": None, "collapse_gate_passed": None,
             "skipped_for_too_few_transitions": skipped,
             "config": vars(args), "per_assay": {}}, indent=2, default=str) + "\n")
        print(f"wrote {args.out}")
        return 0

    summary = {
        "latent_effective_rank_ratio": float(
            np.mean([f["latent_effective_rank_ratio"] for f in finals])
        ),
        "min_rank_ratio": float(min(f["latent_effective_rank_ratio"] for f in finals)),
        "input_effective_rank": float(np.mean([f["input_effective_rank"] for f in finals])),
        "rank_preserved_vs_input": float(
            np.mean([f["rank_preserved_vs_input"] for f in finals])
        ),
        "min_rank_preserved_vs_input": float(
            min(f["rank_preserved_vs_input"] for f in finals)
        ),
        "inverse_position_top1": float(np.mean([f["inverse_position_top1"] for f in finals])),
        "inverse_aa_top1": float(np.mean([f["inverse_aa_top1"] for f in finals])),
        "one_step_vs_identity": float(np.mean([f["one_step_vs_identity"] for f in finals])),
        "max_one_step_vs_identity": float(max(f["one_step_vs_identity"] for f in finals)),
        "one_step_normalised": float(np.mean([f["one_step_normalised"] for f in finals])),
        "sigreg_stat": float(np.mean([f["sigreg_stat"] for f in finals])),
    }
    superseded_passed = summary["latent_effective_rank_ratio"] >= RANK_FLOOR
    passed = (
        summary["rank_preserved_vs_input"] >= PRESERVED_FLOOR_MEAN
        and summary["min_rank_preserved_vs_input"] >= PRESERVED_FLOOR_MIN
        and summary["one_step_vs_identity"] <= ONE_STEP_CEIL_MEAN
        and summary["max_one_step_vs_identity"] <= ONE_STEP_CEIL_MAX
    )
    print(f"\n{'=' * 72}")
    for k, v in summary.items():
        print(f"  {k:34s} {v:+.4f}")

    print(f"\n  SUPERSEDED reading, reported not hidden:")
    print(f"    latent_effective_rank_ratio >= {RANK_FLOOR} (of d_model "
          f"{int(finals[0]['latent_dim'])})  -> "
          f"{'PASS' if superseded_passed else 'FAIL as registered'}")
    print(f"    the frozen encoder's OWN states have effective rank only "
          f"{summary['input_effective_rank']:.1f} of 1280, so no adapter\n"
          f"    could pass this floor on single-protein variant data. Unreachable, not "
          f"merely unmet.")

    print(f"\n  GATE (amended 2026-11-28, registered before this run):")
    print(f"    rank_preserved_vs_input mean >= {PRESERVED_FLOOR_MEAN}  "
          f"{summary['rank_preserved_vs_input']:+.4f}  "
          f"{'PASS' if summary['rank_preserved_vs_input'] >= PRESERVED_FLOOR_MEAN else 'FAIL'}")
    print(f"    rank_preserved_vs_input min  >= {PRESERVED_FLOOR_MIN}  "
          f"{summary['min_rank_preserved_vs_input']:+.4f}  "
          f"{'PASS' if summary['min_rank_preserved_vs_input'] >= PRESERVED_FLOOR_MIN else 'FAIL'}")
    print(f"    one_step_vs_identity mean <= {ONE_STEP_CEIL_MEAN}   "
          f"{summary['one_step_vs_identity']:+.4f}  "
          f"{'PASS' if summary['one_step_vs_identity'] <= ONE_STEP_CEIL_MEAN else 'FAIL'}")
    print(f"    one_step_vs_identity max  <= {ONE_STEP_CEIL_MAX}   "
          f"{summary['max_one_step_vs_identity']:+.4f}  "
          f"{'PASS' if summary['max_one_step_vs_identity'] <= ONE_STEP_CEIL_MAX else 'FAIL'}")
    print(f"    -> {'PASS -- no collapse' if passed else 'FAIL'}")
    if not passed:
        print("    The threshold was set ABOVE the 0.55 already in hand (the originally\n"
              "    proposed 0.5 would have passed), calibrated on PHOT_CHLRE preserving\n"
              "    1.10. Before applying the remedy ladder, check transition counts: on\n"
              "    the pooled run preservation tracked them 0.22/0.34/1.10 at\n"
              "    3,769/20,142/60,000. Starvation and collapse look alike in this metric\n"
              "    and the ladder only fixes one of them.")

    Path(args.out).write_text(
        json.dumps({"summary": summary, "collapse_gate_passed": passed,
                    "superseded_gate_passed": superseded_passed,
                    "thresholds": {
                        "latent_effective_rank_ratio": RANK_FLOOR,
                        "rank_preserved_vs_input_mean": PRESERVED_FLOOR_MEAN,
                        "rank_preserved_vs_input_min": PRESERVED_FLOOR_MIN,
                        "one_step_vs_identity_mean": ONE_STEP_CEIL_MEAN,
                        "one_step_vs_identity_max": ONE_STEP_CEIL_MAX,
                    },
                    "config": vars(args),
                    "skipped_for_too_few_transitions": skipped,
                    "per_assay": results}, indent=2, default=str) + "\n"
    )
    print(f"wrote {args.out}")

    if args.track_step.lower() == "none":
        print("  --track-step none: not recorded in the ledger")
    else:
        with tracking.run(
            args.track_step, "latent_rank",
            variant={"instance": "planning", "model": "world_model_B",
                     "state": args.state, "ema": False},
            config={k: v for k, v in vars(args).items() if k != "out"},
            seed=args.seed,
            datasets=[f"data/processed/{'residue' if args.state == 'residue' else 'pooled'}"
                      "_cache"],
            notes=("World Model B with no EMA target; SIGReg is the only anti-collapse "
                   "mechanism, so the effective-rank ratio is the gate. Diagnostics are "
                   "logged every epoch because the question is whether the representation "
                   "degrades over training, which the loss curve cannot answer -- a "
                   "collapsed model has a LOW prediction loss."),
        ) as r:
            r.log_metrics(summary)
            r.log_artifact(args.out, kind="table")
    return 0


if __name__ == "__main__":
    sys.exit(main())
