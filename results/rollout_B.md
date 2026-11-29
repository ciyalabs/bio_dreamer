# Phase 3, Steps 3.3 and 3.4 — one-step accuracy and rollout error growth

**Run:** 2026-11-28/29, rented A40, `planning` instance, frozen `SaProt_650M_AF2`,
per-residue state, `--latent-norm`. Reproduce with `bash scripts/phase3_full_pod.sh`,
which encodes, trains and evaluates each assay in one pass. Everything below is the
`--latent-norm` configuration; the registered baseline is reported alongside it, and the
reason it is not the headline is in "The registered baseline cannot be rolled out at all".

---

## The control everything is reported against

A variant differs from its parent at **one residue out of 118–735**, so `h_{t+1}` is very
close to `h_t` and "predict no change" is a strong predictor by any absolute error measure.
Every number here is a **ratio to that identity baseline**: below 1 the model beats doing
nothing, at or above 1 it does not, whatever the raw MSE looks like. A table of raw MSEs
would make a useless model look excellent.

---

## Step 3.4 deviates from its registered design

**Registered:** *"error growth over 2 steps on held-out GB1 all-doubles"* and *"3–9 steps
on HIS3 hypercubes by dimension"*.

**Run instead:** k-step chains, k = 1…9, through the **planning assays' own transition
graphs**.

**Two independent reasons, either sufficient.**

1. **The firewall.** `splits/heldout.yaml` opens by stating that every entry there is
   *"excluded from BOTH reward-head and dynamics training"*, and GB1 is an entry. Rolling
   a world model out on GB1 requires a model that has learned GB1's dynamics. The
   registered experiment and the registered firewall contradict each other.
2. **The architecture.** World Model B is per-protein: its adapter is fitted to one
   protein's encoder states and its position embedding is sized to that protein's length.
   It cannot be rolled out on a protein it never saw. The registered experiment
   presupposes a cross-protein model that Phase 3 does not build and the plan does not
   specify.

**What this costs, stated plainly.** GB1 all-doubles and the HIS3 hypercubes are *dense*:
every 2-step path exists, so error growth would be measured over a complete neighbourhood.
The planning assays' graphs are sparse and their chains are **sampled**, and the paths that
exist are paths whose intermediates happened to be measured — which is not a random subset
of mutational space. The k-step curve below is therefore over a biased sample, and it is
weaker evidence than the registered design would have produced.

**What would restore it:** a cross-protein world model (Phase 4 or later), or an explicit
amendment moving GB1 out of the firewall — which would cost GB1 its role as an H4
landscape. Registered in `plan.yaml` under step 3.4 with the same wording, before the run.

### Two sampling decisions that change what the curve means

- **Chains come from the UNCAPPED graph.** Training uses a 60,000-transition cap; sampling
  chains from that capped graph fragments it and the paths die out. Measured on `D7PM05`:
  a 60k cap left **300 one-step chains, 54 two-step, and zero four-step**. The cap is a
  training budget, not a property of the data, so it must not silently bound the rollout
  horizon.
- **Overlap with training is measured, not assumed.** Because chains are drawn from the
  full graph while the model trained on a capped subset, some chain edges were seen in
  training. A rollout over memorised edges is a different claim from one over unseen
  edges, so `frac_edges_seen_in_training` is reported per k.

### The rollout is not re-anchored

The model is rolled forward from `encode(v_0)` through k actions, **fed its own output at
every step**, and compared against `encode(v_k)`. Re-encoding the true intermediate at each
step would measure one-step error k times over and would hide compounding entirely — a
model whose dynamics head ignored its input would score the same. A unit test pins this.

---

## Results

**Run:** 2026-11-28/29, RunPod A40, `planning` instance, uncapped encode, 20 epochs,
seed 0, `--latent-norm`. `GCN4_YEAST` skipped at 144 transitions; six assays evaluated.
Every column is a ratio to the identity baseline ("predict no change") except the
correlations.

### Step 3.3 — one step, held out

| assay | n | latent ÷ identity | reward ÷ identity | corr(pred, true) | **corr vs MEASURED via predicted** | via true |
|---|---:|---:|---:|---:|---:|---:|
| CAPSD | 384 | 0.164 | 0.248 | 0.992 | **0.881** | 0.879 |
| D7PM05 | 2,048 | 0.084 | 0.362 | 0.980 | **0.568** | 0.569 |
| GFP | 2,048 | 0.101 | 0.354 | 0.986 | **0.703** | 0.707 |
| PHOT | 4,096 | 0.039 | 0.142 | 0.998 | **0.961** | 0.964 |
| Q6WV12 | 2,048 | 0.067 | 0.279 | 0.988 | **0.905** | 0.909 |
| Q8WTC7 | 2,048 | 0.071 | 0.421 | 0.978 | **0.728** | 0.743 |

**Step 3.3 passes on its own terms.** One-step latent error is 0.04–0.16 of the identity
baseline, so the dynamics head is doing real work on every assay, and the reward reached
*through* a predicted state tracks the reward through the true state at 0.98–1.00.

**The two right-hand columns are the result that matters, and they are equal.** They differ
by at most 0.015 on any assay, and on CAPSD the predicted state is marginally *better*
than the true one. Substituting the model's predicted next state for the encoder's own
next state costs essentially nothing in how well the resulting reward tracks measured
fitness. That is the property planning actually needs.

The caveat that keeps this honest: **the level of those correlations is set by the reward
head, not by the dynamics.** Where the head is weak the pair is equally weak — D7PM05 sits
at 0.57 through both routes. The claim supported here is "rolling the state forward adds
no error", not "the pipeline predicts fitness well". Note also that CAPSD's n is 384, a
fifth of the others, because its held-out set is small; its 0.881 is the least precisely
estimated number in the table.

### Step 3.4 — rollout error growth

Only PHOT and CAPSD have graphs dense enough to reach k=9 at full chain count. The other
four fragment after two steps, and their k=2 chain counts (54–253) are too small to carry
weight; they are reported below for completeness, not as evidence.

**PHOT** — L=118, the densest graph

| k | chains | latent ÷ identity | reward ÷ identity | corr(pred, true) | edges seen in training |
|---:|---:|---:|---:|---:|---:|
| 1 | 2,000 | 0.042 | 0.152 | 0.997 | 0.044 |
| 2 | 2,000 | 0.040 | 0.152 | 0.995 | 0.047 |
| 3 | 2,000 | 0.037 | 0.155 | 0.992 | 0.042 |
| 4 | 2,000 | 0.036 | 0.150 | 0.989 | 0.040 |
| 5 | 2,000 | 0.034 | 0.147 | 0.987 | 0.041 |
| 6 | 2,000 | 0.032 | 0.147 | 0.984 | 0.040 |
| 7 | 2,000 | 0.031 | 0.145 | 0.982 | 0.041 |
| 8 | 2,000 | 0.029 | 0.146 | 0.981 | 0.044 |
| 9 | 2,000 | 0.027 | 0.151 | 0.977 | 0.041 |

**CAPSD** — L=735, the longest protein

| k | chains | latent ÷ identity | reward ÷ identity | corr(pred, true) | edges seen in training |
|---:|---:|---:|---:|---:|---:|
| 1 | 2,000 | 0.218 | 0.362 | 0.991 | 0.891 |
| 2 | 2,000 | 0.236 | 0.367 | 0.982 | 0.898 |
| 3 | 2,000 | 0.232 | 0.309 | 0.973 | 0.907 |
| 4 | 2,000 | 0.236 | 0.282 | 0.964 | 0.898 |
| 5 | 2,000 | 0.232 | 0.253 | 0.950 | 0.901 |
| 6 | 2,000 | 0.229 | 0.229 | 0.938 | 0.899 |
| 7 | 2,000 | 0.227 | 0.212 | 0.915 | 0.900 |
| 8 | 2,000 | 0.228 | 0.195 | 0.881 | 0.901 |
| 9 | 2,000 | 0.230 | 0.179 | 0.835 | 0.901 |

**Error does not compound.** This is the question Step 3.4 was registered to ask, and the
answer is clean on both assays. The ratio to identity is *flat* — CAPSD 0.218 → 0.230 over
nine steps, PHOT 0.042 → **0.027**, i.e. the model's advantage over "predict no change"
*grows* with horizon. Absolute latent error does rise (PHOT 116 → 713), but the identity
baseline's rises faster, which is what a usable planning model needs. Reward correlation
decays gracefully rather than falling off a cliff: PHOT 0.997 → 0.977, CAPSD 0.991 → 0.835.

**PHOT's chains are almost entirely edges the model never saw.**
`frac_edges_seen_in_training` sits at **0.04** at every k — 96% of the transitions in those
chains are new — and nine composed steps of them still land at 0.977 reward correlation.
That is the strongest generalisation evidence in Phase 3, and it comes from the metric
added precisely because the registered design could not be run as written.

**CAPSD decays faster on 0.90 seen edges than PHOT does on 0.04.** Familiarity with the
edges is therefore not what governs the decay here; protein length and the narrower
held-out set are the more likely drivers. This is an observation, not an explanation — it
is not something this run was designed to separate.

| assay | k | chains | latent ÷ identity | reward ÷ identity | corr(pred, true) | edges seen |
|---|---:|---:|---:|---:|---:|---:|
| D7PM05 | 1 | 1,891 | 0.084 | 0.377 | 0.980 | 0.900 |
| D7PM05 | 2 | 54 | 0.074 | 0.487 | 0.979 | 0.843 |
| GFP | 1 | 2,000 | 0.102 | 0.350 | 0.984 | 0.897 |
| GFP | 2 | 134 | 0.094 | 0.373 | 0.969 | 0.881 |
| Q6WV12 | 1 | 2,000 | 0.067 | 0.296 | 0.988 | 0.900 |
| Q6WV12 | 2 | 72 | 0.061 | 0.250 | 0.982 | 0.951 |
| Q8WTC7 | 1 | 2,000 | 0.066 | 0.437 | 0.981 | 0.892 |
| Q8WTC7 | 2 | 253 | 0.049 | 0.521 | 0.972 | 0.885 |

All four show the same flat-or-improving latent ratio from k=1 to k=2.

### The registered baseline cannot be rolled out at all

Run on the same chains, the no-LayerNorm baseline gives `latent_vs_identity` = **1.0000**
at every k on CAPSD, with latent MSE of order 1e13 — the state has diverged numerically,
and the model is exactly as good as predicting no change. On GFP, Q6WV12 and Q8WTC7 its
reward head is constant, so every reward column is 0.0 and every correlation is 0.000.
Only D7PM05 and PHOT produce a meaningful baseline rollout. Steps 3.3 and 3.4 are
therefore reported on the `--latent-norm` configuration because the registered one does
not survive them on four of six assays — a deviation, and the reason for it.

### What this means for the Step 3.2 failure

Steps 3.3 and 3.4 pass while Step 3.2 fails, and the two are not in contradiction. Step
3.2 asks whether the latent *retains the input's directions*; Steps 3.3/3.4 ask whether
the latent *predicts and composes*. A model can step forward accurately inside a subspace
it has shrunk to a third of the input's effective rank — which is exactly what the numbers
say it is doing. Whether a subspace that small is enough for planning in Phase 4 is the
open question, and it is the owner's call, not this document's.

