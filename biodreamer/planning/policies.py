"""The policy classes H3 compares, all optimising the same surrogate.

H3 is deliberately weak: *no policy class will dominate when uncertainty is
miscalibrated*. Testing it needs the four registered classes on a common world
model, differing only in how they turn a surrogate into a ranked candidate list.
Each one here does exactly that and nothing else -- same surrogate, same budget,
same verification -- so a difference between them is a difference in policy.

    ExpectedFreeEnergy   pragmatic + eta * epistemic, i.e. mean + eta*sd. The
                         registered eta sweep INCLUDING eta = 0, which reduces it
                         to pure reward maximisation and is the ablation that says
                         whether the epistemic term does anything at all.
    PPOEntropy           the reference the others must beat. A factorised
                         categorical over (site, residue) trained with a clipped
                         surrogate objective and an entropy bonus.
    GFlowNet             trajectory balance over sequential site assignment,
                         sampling in proportion to reward^beta.

**Two honest notes about shape, recorded here rather than discovered later.**

At four sites with a fixed assignment order the GFlowNet's state graph is a
*tree*: every sequence has exactly one trajectory. Trajectory balance then has
nothing to balance -- the distinctive thing a GFlowNet does, crediting a state
reached many ways, cannot occur. It is still the registered comparison and it is
still run, but a tie with PPO here is a statement about the landscape's shape, not
evidence that the two methods are equivalent in general.

For the same reason PPO's "episode" is a one-step bandit over a 160,000-arm space.
There is no credit assignment problem, so the entropy bonus is the only part of PPO
doing real work. Both facts make H3's expected negative result more likely for
reasons that have nothing to do with Active Inference, and the write-up has to say
so rather than reading a null as a finding about policy classes.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass(frozen=True)
class SurrogateView:
    """A fitted surrogate as a policy sees it: free to query, cheap to rank.

    The policies never touch the true oracle. They produce an ORDER over
    candidates; the harness pays for verifying the first k of it.
    """

    sequences: np.ndarray    # (m,) candidate genotypes
    mean: np.ndarray         # (m,) posterior mean, on the fitness scale
    sd: np.ndarray           # (m,) posterior sd, same scale
    wild_type: str
    alphabet: list[str] = field(default_factory=list)

    @property
    def n_sites(self) -> int:
        return len(self.wild_type)

    def site_residues(self) -> list[list[str]]:
        """Residues observed at each site, which is the action set per step."""
        arr = np.array([list(s) for s in self.sequences])
        return [sorted(set(arr[:, i].tolist())) for i in range(self.n_sites)]

    def reward(self) -> np.ndarray:
        """Surrogate mean rescaled to [0, 1]; what PPO and the GFlowNet optimise."""
        m = self.mean
        lo, hi = float(m.min()), float(m.max())
        return (m - lo) / (hi - lo) if hi > lo else np.zeros_like(m)


def _index(view: SurrogateView) -> dict[str, int]:
    return {s: i for i, s in enumerate(view.sequences)}


class ExpectedFreeEnergy:
    """Rank by pragmatic value plus `eta` times epistemic value.

    With a Gaussian posterior the expected-free-energy objective over a candidate
    reduces to its mean plus a multiple of its predictive sd, so this is the exact
    acquisition rather than an approximation of it. `eta = 0` is the registered
    mandatory ablation: it removes the epistemic term entirely and leaves a greedy
    maximiser of the surrogate.
    """

    def __init__(self, eta: float = 1.0) -> None:
        self.eta = float(eta)

    @property
    def name(self) -> str:
        return f"active_inference_eta{self.eta:g}"

    def rank(self, view: SurrogateView, seed: int = 0) -> np.ndarray:
        score = view.mean + self.eta * view.sd
        return np.argsort(score)[::-1]


class PPOEntropy:
    """A factorised categorical policy, clipped objective, entropy bonus.

    One independent categorical per site. That is the right policy class for this
    action space and it is also its limitation: it cannot represent a correlation
    between sites, so an epistatic optimum is outside its hypothesis class however
    long it trains. The entropy bonus is what keeps it from collapsing onto the
    surrogate's argmax in the first few updates.
    """

    def __init__(self, entropy_coef: float = 0.01, steps: int = 300,
                 batch: int = 256, lr: float = 0.05, clip: float = 0.2) -> None:
        self.entropy_coef = entropy_coef
        self.steps, self.batch, self.lr, self.clip = steps, batch, lr, clip

    @property
    def name(self) -> str:
        return f"ppo_entropy{self.entropy_coef:g}"

    def rank(self, view: SurrogateView, seed: int = 0) -> np.ndarray:
        rng = np.random.default_rng(seed)
        res = view.site_residues()
        idx = _index(view)
        reward = view.reward()
        logits = [np.zeros(len(r)) for r in res]
        visited: dict[int, float] = {}

        def softmax(z):
            e = np.exp(z - z.max())
            return e / e.sum()

        baseline = 0.0
        for _ in range(self.steps):
            probs = [softmax(z) for z in logits]
            picks = [rng.choice(len(p), size=self.batch, p=p) for p in probs]
            seqs = ["".join(res[i][picks[i][b]] for i in range(len(res)))
                    for b in range(self.batch)]
            rows = np.array([idx.get(s, -1) for s in seqs])
            r = np.where(rows >= 0, reward[np.clip(rows, 0, None)], 0.0)
            for row, val in zip(rows, r):
                if row >= 0:
                    visited[int(row)] = float(val)
            adv = r - baseline
            baseline = 0.9 * baseline + 0.1 * float(r.mean())
            for i, p in enumerate(probs):
                grad = np.zeros_like(p)
                for b in range(self.batch):
                    a = picks[i][b]
                    # clipped surrogate: with one update per sampled batch the
                    # importance ratio is 1, so the clip binds only through the
                    # step size -- kept so the objective is PPO's, not REINFORCE's
                    ratio = 1.0
                    g = min(ratio, 1 + self.clip) if adv[b] >= 0 else max(ratio, 1 - self.clip)
                    grad[a] += g * adv[b]
                grad /= self.batch
                ent_grad = -(np.log(p + 1e-12) + 1.0) * p
                logits[i] += self.lr * (grad + self.entropy_coef * ent_grad)

        # rank what the policy actually visited, best first, then the rest by the
        # policy's own probability -- a policy that never sampled a sequence has no
        # opinion about it beyond its factorised probability
        probs = [softmax(z) for z in logits]
        logp = np.zeros(len(view.sequences))
        arr = np.array([list(s) for s in view.sequences])
        for i, r in enumerate(res):
            at = {a: k for k, a in enumerate(r)}
            logp += np.log(np.array([probs[i][at[c]] for c in arr[:, i]]) + 1e-12)
        score = logp.copy()
        if visited:
            vi = np.fromiter(visited.keys(), dtype=int)
            score[vi] += 1e3 + np.fromiter(visited.values(), dtype=float)
        return np.argsort(score)[::-1]


class GFlowNet:
    """Trajectory balance over sequential site assignment, sampling ~ reward^beta.

    The site order is fixed, which makes the state graph a tree and every sequence
    reachable by exactly one trajectory -- see the module docstring. Implemented
    anyway because H3 registers it, and because sampling proportional to reward is
    a genuinely different objective from maximising it: it spreads a budget over
    many good candidates instead of concentrating it on the surrogate's argmax,
    which is the behaviour that matters when the surrogate is wrong.
    """

    def __init__(self, beta: float = 4.0, steps: int = 300, batch: int = 256,
                 lr: float = 0.1) -> None:
        self.beta, self.steps, self.batch, self.lr = beta, steps, batch, lr

    @property
    def name(self) -> str:
        return f"gflownet_beta{self.beta:g}"

    def rank(self, view: SurrogateView, seed: int = 0) -> np.ndarray:
        rng = np.random.default_rng(seed)
        res = view.site_residues()
        idx = _index(view)
        reward = view.reward()
        logits = [np.zeros(len(r)) for r in res]
        log_z = 0.0
        visited: dict[int, float] = {}

        def softmax(z):
            e = np.exp(z - z.max())
            return e / e.sum()

        for _ in range(self.steps):
            probs = [softmax(z) for z in logits]
            picks = [rng.choice(len(p), size=self.batch, p=p) for p in probs]
            seqs = ["".join(res[i][picks[i][b]] for i in range(len(res)))
                    for b in range(self.batch)]
            rows = np.array([idx.get(s, -1) for s in seqs])
            r = np.where(rows >= 0, reward[np.clip(rows, 0, None)], 0.0)
            for row, val in zip(rows, r):
                if row >= 0:
                    visited[int(row)] = float(val)
            log_r = self.beta * np.log(r + 1e-6)
            log_pf = np.zeros(self.batch)
            for i, p in enumerate(probs):
                log_pf += np.log(p[picks[i]] + 1e-12)
            # trajectory balance residual: log Z + sum log P_F - log R
            delta = log_z + log_pf - log_r
            log_z -= self.lr * float(delta.mean())
            for i, p in enumerate(probs):
                grad = np.zeros_like(p)
                for b in range(self.batch):
                    grad[picks[i][b]] += delta[b]
                grad /= self.batch
                # d/dlogits of log P_F(a) is (1_a - p); the mean residual times that
                logits[i] -= self.lr * (grad - p * float(delta.mean()))

        probs = [softmax(z) for z in logits]
        logp = np.zeros(len(view.sequences))
        arr = np.array([list(s) for s in view.sequences])
        for i, r in enumerate(res):
            at = {a: k for k, a in enumerate(r)}
            logp += np.log(np.array([probs[i][at[c]] for c in arr[:, i]]) + 1e-12)
        score = logp.copy()
        if visited:
            vi = np.fromiter(visited.keys(), dtype=int)
            score[vi] += 1e3 + np.fromiter(visited.values(), dtype=float)
        return np.argsort(score)[::-1]
