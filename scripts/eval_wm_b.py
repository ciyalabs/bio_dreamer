"""Steps 3.3 and 3.4 — read one-step accuracy and rollout error growth from a checkpoint.

Separate from `train_wm_b.py` on purpose: these are evaluations of a trained model, they
need no gradients, and keeping them apart means a rollout can be re-read without
retraining. Both read the PER-RESIDUE cache, so on a rented box this must run before that
cache is freed.

**Step 3.3** is one-step: latent error against the encoder's own next state, and reward
error through the predicted latent against the true one. Both as ratios to the identity
baseline ("predict no change"), which is strong here because one substitution moves a
118-735 residue state very little.

**Step 3.4** rolls k steps from `encode(v_0)` through k real actions WITHOUT re-anchoring,
and compares against `encode(v_k)`. Deviation from the registered design, argued in
`biodreamer/world_model/rollout.py`: chains come from the planning assays' own transition
graph rather than GB1 all-doubles and HIS3 hypercubes, because both of those are in the
leakage firewall and World Model B is per-protein.

    python -I scripts/eval_wm_b.py --assay PHOT_CHLRE_Chen_2023 \
        --checkpoint results/pod_phase3/checkpoints/wm_residue__PHOT_CHLRE_Chen_2023.pt
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import torch

from biodreamer.world_model import (
    ResidueWorldModelA,
    ResidueWorldModelB,
    build,
    build_chains,
    one_step,
    rollout,
    split,
)

KS = [1, 2, 3, 4, 5, 6, 7, 8, 9]


def _edge_lookup(tr_chain) -> dict:
    """`(src, position, aa) -> dst`, built once.

    The obvious inner-loop alternative, `np.flatnonzero(src == node)` per step, is a full
    scan of the edge list each time: on PHOT that is 2,000 chains x 9 steps x 1.23M
    edges, which does not finish.
    """
    return {
        (int(s), int(p_), int(a)): int(d)
        for s, d, p_, a in zip(tr_chain.src, tr_chain.dst,
                               tr_chain.position, tr_chain.aa)
    }


def _edges_seen(tr_chain, chain, trained_edges: set, lookup: dict) -> float:
    """Fraction of this chain set's steps that the model trained on.

    Reported rather than assumed to be zero: chains are sampled from the full graph
    while the model trained on a capped subset, so some overlap is expected and a
    rollout over edges the model memorised is a different claim from one over unseen
    edges.
    """
    if len(chain) == 0:
        return float("nan")
    used = tr_chain.used
    total = hit = 0
    for s0, acts in zip(chain.start, chain.actions):
        node = int(s0)
        for pos, aa in acts:
            nxt = lookup.get((node, int(pos), int(aa)))
            if nxt is None:
                break
            total += 1
            if (int(used[node]), int(used[nxt])) in trained_edges:
                hit += 1
            node = nxt
    return hit / max(total, 1)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--assay", required=True)
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--max-transitions", type=int, default=60000)
    ap.add_argument("--eval-batch", type=int, default=512)
    ap.add_argument("--max-chains", type=int, default=2000)
    ap.add_argument(
        "--chain-max-transitions", type=int, default=0,
        help="0 = no cap. Step 3.4's chains are sampled from the FULL transition graph, "
             "not the capped one the model trained on: a cap fragments the graph and the "
             "chains die out (on D7PM05 a 60k cap left 54 two-step chains and no "
             "four-step ones). The fraction of chain edges the model actually trained on "
             "is measured and reported rather than assumed to be zero.",
    )
    ap.add_argument("--chain-batch", type=int, default=256)
    ap.add_argument("--ks", default=",".join(str(k) for k in KS))
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--device", default="cuda" if torch.cuda.is_available() else "cpu")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    device = torch.device(args.device)
    ck = torch.load(args.checkpoint, map_location=device, weights_only=False)
    tr = build(args.assay, max_transitions=args.max_transitions, seed=args.seed,
               state="residue")
    length = tr.z.shape[1]
    if length != ck["length"]:
        raise ValueError(
            f"{args.assay}: checkpoint was trained at L={ck['length']} but the cache is "
            f"L={length}; the position embedding would be misaligned"
        )
    cfg = ck["config"]
    common = dict(
        d_in=tr.z.shape[2], d_model=cfg["d_model"], length=length,
        latent_norm=cfg.get("latent_norm", False),
        # an 'orth' adapter stores its weights under a parametrisation, so the model has
        # to be rebuilt the same way or load_state_dict sees a different key set
        adapter_mode=cfg.get("adapter", "free"),
        recon=cfg.get("recon_weight", 0.0) > 0,
        seed=cfg["seed"],
    )
    # A Phase 4 checkpoint carries `arch`; a Phase 3 one predates the flag and is 'b'.
    arch = cfg.get("arch", "b")
    if arch == "b":
        model = ResidueWorldModelB(**common).to(device)
    else:
        model = ResidueWorldModelA(
            **common, mode=arch, n_steps=cfg.get("sample_steps", 4),
        ).to(device)
    # The token head (remedy 1) was added after the first checkpoints were written, so a
    # pre-remedy checkpoint has no `token.*` weights. That is the ONLY absence this will
    # tolerate, and it is reported: silently accepting a missing adapter or dynamics head
    # would evaluate a randomly initialised model and report the numbers as real.
    missing, unexpected = model.load_state_dict(ck["model"], strict=False)
    tolerated = [k for k in missing if k.startswith("token.")]
    fatal = [k for k in missing if not k.startswith("token.")]
    if fatal or unexpected:
        raise ValueError(
            f"{args.checkpoint} does not match this model: missing {fatal}, "
            f"unexpected {list(unexpected)}"
        )
    if tolerated:
        print(f"  note: checkpoint predates remedy 1; {len(tolerated)} token-head "
              f"tensors left at init. The token head is not read by Step 3.3 or 3.4.")
    model.eval()

    def gather(rows) -> torch.Tensor:
        return torch.from_numpy(np.asarray(tr.z[rows], dtype=np.float32)).to(device)

    # the SAME validation split the training run held out, so 3.3 is not read on data
    # the dynamics head was fitted to
    _, iva = split(len(tr), seed=cfg["seed"])
    y = torch.tensor(tr.score, device=device)
    y = (y - y.mean()) / (y.std() + 1e-8)

    print(f"{args.assay}: {len(tr):,} transitions, {len(iva):,} held out, L={length}, "
          f"transitions retained {tr.transition_coverage:.0%}")

    # ---------------- Step 3.3 ----------------
    acc: list[dict] = []
    for s0 in range(0, min(len(iva), 4 * args.eval_batch), args.eval_batch):
        b = iva[s0 : s0 + args.eval_batch]
        if len(b) < 8:
            continue
        acc.append(one_step(
            model, gather(tr.src[b]), gather(tr.dst[b]),
            torch.tensor(tr.position[b], device=device),
            torch.tensor(tr.aa[b], device=device),
            y_true=y[tr.dst[b]],
        ))
    step3_3 = {k: float(np.average([a[k] for a in acc], weights=[a["n"] for a in acc]))
               for k in acc[0] if k != "n"}
    step3_3["n"] = int(sum(a["n"] for a in acc))
    print("\n  Step 3.3 — one step, held out")
    print(f"    latent error / identity        {step3_3['latent_vs_identity']:.3f}")
    print(f"    reward error / identity        {step3_3['reward_vs_identity']:.3f}")
    print(f"    reward corr, predicted vs true {step3_3['reward_corr_predicted_vs_true']:.3f}")
    print(f"    reward corr vs MEASURED, through predicted "
          f"{step3_3['reward_corr_vs_measured_through_predicted']:.3f} / through true "
          f"{step3_3['reward_corr_vs_measured_through_true']:.3f}")

    # ---------------- Step 3.4 ----------------
    # Chains come from the full graph; the capped graph the model trained on fragments
    # into paths too short to show error growth at all.
    cap = args.chain_max_transitions or None
    tr_chain = tr if cap == args.max_transitions else build(
        args.assay, max_transitions=cap, seed=args.seed, state="residue")

    def gather_chain(rows) -> torch.Tensor:
        return torch.from_numpy(np.asarray(tr_chain.z[rows], dtype=np.float32)).to(device)

    # which edges the model actually saw, as GLOBAL variant pairs so the two builds are
    # comparable. Reported, not assumed: a rollout over edges the model trained on is a
    # memorisation check, not a generalisation one.
    itr_ids, _ = split(len(tr), seed=cfg["seed"])
    trained_edges = {
        (int(tr.used[tr.src[i]]), int(tr.used[tr.dst[i]])) for i in itr_ids
    }
    lookup = _edge_lookup(tr_chain)
    print(f"\n  Step 3.4 — rollout, no re-anchoring "
          f"({len(tr_chain):,} transitions in the chain graph, "
          f"{len(trained_edges):,} seen in training)")
    print(f"    {'k':>3} {'chains':>7} {'latent/id':>10} {'reward/id':>10} "
          f"{'r corr':>8} {'seen':>9}")
    curve = []
    for k in [int(x) for x in args.ks.split(",")]:
        chain = build_chains(tr_chain, k=k, max_chains=args.max_chains, seed=args.seed)
        if len(chain) < 32:
            print(f"    {k:>3} {len(chain):>7}   too few chains, skipped")
            continue
        seen = _edges_seen(tr_chain, chain, trained_edges, lookup)
        parts = []
        for s0 in range(0, len(chain), args.chain_batch):
            sl = slice(s0, s0 + args.chain_batch)
            sub = type(chain)(chain.start[sl], chain.end[sl], chain.actions[sl])
            if len(sub) < 8:
                continue
            parts.append(rollout(model, gather_chain, sub, device))
        w = [p["n_chains"] for p in parts]
        row = {key: float(np.average([p[key] for p in parts], weights=w))
               for key in parts[0] if key not in ("k", "n_chains")}
        row["k"] = k
        row["n_chains"] = int(sum(w))
        row["frac_edges_seen_in_training"] = seen
        curve.append(row)
        print(f"    {k:>3} {row['n_chains']:>7} {row['latent_vs_identity']:>10.3f} "
              f"{row['reward_vs_identity']:>10.3f} {row['reward_corr']:>8.3f} "
              f"{seen:>9.1%}")

    out = args.out or f"results/pod_phase3/eval_{args.assay}.json"
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps({
        "assay": args.assay, "length": length, "n_transitions": len(tr),
        "transition_coverage": tr.transition_coverage,
        "checkpoint": args.checkpoint, "step_3_3": step3_3, "step_3_4": curve,
        "deviation": ("Step 3.4 chains come from this assay's own transition graph, not "
                      "GB1 all-doubles or HIS3 hypercubes: both are in splits/heldout.yaml "
                      "and excluded from dynamics training, and World Model B is "
                      "per-protein so it cannot roll out an unseen protein."),
    }, indent=2) + "\n")
    print(f"\nwrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
