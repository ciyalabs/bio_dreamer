"""Synthetic Potts landscapes with exact ground truth — Step 5.1 of RESEARCH_PLAN.md.

Phase 5 exists because you cannot debug a planner and a world model at the same
time. A Potts landscape gives what the real assays cannot: every sequence has an
exact fitness, queries are free and unlimited, the global optimum is knowable, and
the amount of epistasis is a dial rather than a property of the data. A planner
that cannot find a planted optimum here has a bug, and that is worth knowing
*before* the held-out combinatorially complete landscapes are spent on H4.

The model is the standard one,

    f(s) = sum_i h[i, s_i] + sum_{i<j} J[i, j, s_i, s_j]

with `h` the site fields and `J` the pair couplings. Fitness is this sum directly:
higher is better, and the sign convention of "energy" is not used anywhere, so
there is no minus sign to get backwards.

**Two knobs, and only one of them is reported.** `coupling_strength` scales `J`
and `coupling_radius` limits which pairs may interact at all — the "tunable
epistatic horizon" Step 5.1 registers. Neither is used as the x-axis of any
result. Ruggedness is *measured* on the generated landscape, exactly, by
`biodreamer.eval.decompose.walsh_variance_by_order` for binary alphabets and by
the additive null's R^2 otherwise. A knob records what was asked for; only the
measurement records what was produced, and on a random draw the two differ.

**Relationship to SLIP.** `RESEARCH_PLAN.md` Step 5.1 registers SLIP
(google-research/slip, Apache-2.0, cloned to `data/raw/slip`), whose couplings are
fit to real Pfam alignments. Those parameter files are not in the repository and
must be downloaded. `from_slip_npz` reads them in the same shape as everything
here, so switching from a locally generated draw to a real-alignment fit is one
argument. Until that download happens the couplings are drawn from a Gaussian,
which is a deviation recorded in `PREREGISTRATION.md` — it costs the *realism* of
the coupling structure and costs nothing in exactness, which is the property
Phase 5 actually depends on. Phase 5's hard rule already forbids any biological
claim from this phase.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .landscape import Landscape

# Enumerating a Potts landscape into a `Landscape` table is what lets every
# existing baseline and metric run on it unchanged. The guard is here because
# |alphabet|^n_sites grows fast enough that a typo turns into an OOM rather than
# an error: 20^8 is 2.56e10.
MAX_ENUMERATED = 2_000_000


def centre_couplings(field: np.ndarray, coupling: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Move the additive part of `coupling` into `field`, leaving pure interaction.

    A raw coupling block is not a pure epistatic term. Averaging J[i,j,a,b] over
    `b` leaves a function of `a` alone -- a *field* on site i wearing a coupling's
    clothes. Until that is removed, "field" and "coupling" are not the additive
    and epistatic parts of the landscape, they are two overlapping parameter
    arrays, and scaling the couplings changes the additive variance too.

    This cost me an exact calibration: `calibrated_to` solves c^2*V2/(V1+c^2*V2)=t,
    which is only correct when scaling J leaves V1 untouched. On uncentred
    couplings it asked for 0.05 and produced 0.093.

    The transformation is exact -- the landscape is unchanged at every sequence,
    including the additive constant, which is folded into site 0's field.
    """
    h = field.copy()
    J = coupling.copy()
    n = h.shape[0]
    for i in range(n):
        for j in range(i + 1, n):
            block = J[i, j]
            row = block.mean(axis=1)  # a field on site i
            col = block.mean(axis=0)  # a field on site j
            m = float(block.mean())
            J[i, j] = block - row[:, None] - col[None, :] + m
            J[j, i] = J[i, j].T
            h[i] += row
            h[j] += col
            h[0] -= m  # a constant; parked on site 0 so no sequence changes value
    return h, J


@dataclass(frozen=True)
class PottsLandscape:
    """A Potts model over `n_sites` positions, queryable exactly and for free.

    Unlike `Landscape`, which is a measured table, this is a *function*: it has no
    finite set of rows and `fitness` is defined everywhere in the sequence space.
    `to_landscape` materialises it when a table is what a baseline wants.
    """

    name: str
    alphabet: tuple[str, ...]
    field: np.ndarray  # (n_sites, A)
    coupling: np.ndarray  # (n_sites, n_sites, A, A), symmetric, zero diagonal
    wild_type: str

    def __post_init__(self) -> None:
        n, a = self.field.shape
        if a != len(self.alphabet):
            raise ValueError(f"field has {a} residues, alphabet has {len(self.alphabet)}")
        if self.coupling.shape != (n, n, a, a):
            raise ValueError(f"coupling must be {(n, n, a, a)}, got {self.coupling.shape}")
        if len(self.wild_type) != n:
            raise ValueError(f"wild type has {len(self.wild_type)} sites, field has {n}")
        if set(self.wild_type) - set(self.alphabet):
            raise ValueError("wild type uses residues outside the alphabet")

    @property
    def n_sites(self) -> int:
        return self.field.shape[0]

    @property
    def n_residues(self) -> int:
        return self.field.shape[1]

    def _encode(self, seq: str) -> np.ndarray:
        idx = {a: i for i, a in enumerate(self.alphabet)}
        try:
            return np.array([idx[c] for c in seq], dtype=int)
        except KeyError as e:  # pragma: no cover - defensive
            raise ValueError(f"residue {e.args[0]!r} is outside the alphabet") from None

    # ---- the oracle ----

    def fitness(self, seq: str) -> float:
        """Exact fitness of one sequence. This is the ground truth, not an estimate."""
        if len(seq) != self.n_sites:
            raise ValueError(f"expected {self.n_sites} sites, got {len(seq)}")
        s = self._encode(seq)
        rows = np.arange(self.n_sites)
        total = float(self.field[rows, s].sum())
        # Sum over ordered pairs and halve: `coupling` is stored symmetric, so
        # this counts each unordered pair exactly once without an explicit loop.
        total += 0.5 * float(self.coupling[rows[:, None], rows[None, :], s[:, None], s[None, :]].sum())
        return total

    def fitness_many(self, seqs: list[str]) -> np.ndarray:
        """Vectorised over sequences; the horizon sweep enumerates 2^16 of them.

        Identical to `fitness` per sequence -- `test_the_table_and_the_function_agree
        _everywhere` checks that rather than trusting the rewrite.
        """
        if not seqs:
            return np.zeros(0)
        idx = {a: i for i, a in enumerate(self.alphabet)}
        S = np.array([[idx[c] for c in s] for s in seqs], dtype=np.intp)
        n = self.n_sites
        out = self.field[np.arange(n), S].sum(axis=1)
        for i in range(n):
            for j in range(i + 1, n):
                out += self.coupling[i, j][S[:, i], S[:, j]]
        return out.astype(float)

    def oracle(self):
        """The `Oracle` callable the baselines and the planner share."""
        return self.fitness

    # ---- materialisation ----

    def enumerate_sequences(self) -> list[str]:
        size = self.n_residues**self.n_sites
        if size > MAX_ENUMERATED:
            raise ValueError(
                f"{self.n_residues}^{self.n_sites} = {size} sequences exceeds "
                f"MAX_ENUMERATED={MAX_ENUMERATED}; query `fitness` directly instead"
            )
        return ["".join(c) for c in itertools.product(self.alphabet, repeat=self.n_sites)]

    def to_landscape(self) -> Landscape:
        """Enumerate into the table form every existing baseline and metric expects.

        The row order is `itertools.product` over the alphabet, which for a binary
        alphabet is exactly the corner order `walsh_variance_by_order` documents:
        row index bit `n_sites-1-i` selects site `i`'s second residue.
        """
        seqs = self.enumerate_sequences()
        variants = np.array([list(s) for s in seqs])
        y = self.fitness_many(seqs)
        return Landscape(self.name, variants, y, self.wild_type)

    def global_optimum(self) -> tuple[str, float]:
        """Exact global optimum by enumeration — the thing a real assay cannot give."""
        seqs = self.enumerate_sequences()
        y = self.fitness_many(seqs)
        i = int(np.argmax(y))
        return seqs[i], float(y[i])

    # ---- construction ----

    @classmethod
    def random(
        cls,
        n_sites: int = 6,
        n_residues: int = 2,
        coupling_strength: float = 1.0,
        coupling_radius: int | None = None,
        seed: int = 0,
        name: str | None = None,
    ) -> "PottsLandscape":
        """Draw fields and couplings from a Gaussian.

        `coupling_strength` 0 gives an exactly additive landscape — not
        approximately, exactly — which is what makes it a usable control: the
        additive null must score R^2 = 1 on it and any planning margin must be 0.

        `coupling_radius` r couples only sites with |i - j| <= r, the registered
        "epistatic horizon". None couples every pair.

        The fields are scaled by 1/sqrt(n_sites) and the couplings by
        1/sqrt(number of coupled pairs) so that `coupling_strength` means roughly
        the same thing as `n_sites` changes. Without it the horizon sweep would
        confound ruggedness with dimension, and the sweep is the whole point.
        """
        rng = np.random.default_rng(seed)
        alphabet = tuple("ACDEFGHIKLMNPQRSTVWY"[:n_residues])
        if len(alphabet) < n_residues:  # pragma: no cover - defensive
            raise ValueError("n_residues exceeds the 20-letter amino-acid alphabet")

        h = rng.normal(0.0, 1.0, size=(n_sites, n_residues)) / np.sqrt(n_sites)

        pairs = [
            (i, j)
            for i in range(n_sites)
            for j in range(i + 1, n_sites)
            if coupling_radius is None or (j - i) <= coupling_radius
        ]
        J = np.zeros((n_sites, n_sites, n_residues, n_residues))
        if pairs and coupling_strength != 0.0:
            scale = coupling_strength / np.sqrt(len(pairs))
            for i, j in pairs:
                block = rng.normal(0.0, 1.0, size=(n_residues, n_residues)) * scale
                J[i, j] = block
                J[j, i] = block.T

        # Couplings are centred so `field` and `coupling` really are the additive
        # and the pure-interaction parts. The landscape is identical either way;
        # the parameterisation is what changes, and `calibrated_to` needs this one.
        h, J = centre_couplings(h, J)

        # The wild type is the first residue everywhere, so that "order" in the
        # Landscape sense is Hamming distance from it and the binary case lines
        # up with the hypercube convention used in Step 1.1.
        wt = alphabet[0] * n_sites
        label = name or f"potts_d{n_sites}_a{n_residues}_k{coupling_strength:g}_s{seed}"
        return cls(label, alphabet, h, J, wt)

    def calibrated_to(self, epistatic_fraction: float) -> "PottsLandscape":
        """Rescale the couplings so the MEASURED order->=2 variance hits a target.

        `coupling_strength` turned out to be a poor handle: across 24 seeds at a
        fixed knob the realised epistatic fraction has sd ~= 0.11-0.14 at every
        dimension from 4 to 10, so two landscapes drawn at the same knob can
        differ more in ruggedness than two drawn three knob settings apart.
        Sweeping the knob and plotting against it would have produced a scatter
        that is mostly draw noise, which `test_ONE_DRAW_is_a_bad_measure...`
        pins.

        Scaling `J` by c scales the order->=2 variance by exactly c^2 and leaves
        the order-1 variance alone, so the correction is closed form. Binary
        alphabets only: the exact Walsh decomposition that makes this exact is
        defined on 2^d corners.
        """
        if not 0.0 <= epistatic_fraction < 1.0:
            raise ValueError("epistatic_fraction must be in [0, 1)")
        if self.n_residues != 2:
            raise ValueError("calibrated_to needs a binary alphabet for an exact decomposition")
        from .decompose import walsh_variance_by_order

        if epistatic_fraction == 0.0:
            return PottsLandscape(
                self.name, self.alphabet, self.field, np.zeros_like(self.coupling), self.wild_type
            )

        frac = walsh_variance_by_order(self.to_landscape().fitness, self.n_sites)
        v2 = sum(v for o, v in frac.items() if o >= 2)
        v1 = frac.get(1, 0.0)
        if v2 <= 0 or v1 <= 0:
            raise ValueError(f"cannot calibrate a draw with v1={v1}, v2={v2}")
        # c^2 * v2 / (v1 + c^2 * v2) = t  ->  c^2 = t * v1 / ((1 - t) * v2)
        c = float(np.sqrt(epistatic_fraction * v1 / ((1.0 - epistatic_fraction) * v2)))
        return PottsLandscape(
            f"{self.name}_eps{epistatic_fraction:g}",
            self.alphabet,
            self.field,
            self.coupling * c,
            self.wild_type,
        )

    @classmethod
    def from_slip_npz(
        cls,
        path: str | Path,
        sites: list[int] | None = None,
        n_residues: int = 2,
        name: str | None = None,
    ) -> "PottsLandscape":
        """Load a SLIP Potts state dict and restrict it to a mutable sub-landscape.

        SLIP ships `{protein}_model_state_dict.npz` holding a full-length model:
        `h` of shape (L, 20) and `J` of shape (L, L, 20, 20), fit to a Pfam
        alignment. A full-length Potts model is not a landscape a planner can be
        validated on — L is in the hundreds — so a handful of `sites` are made
        mutable and the rest are frozen at the wild type. Freezing a site folds
        its couplings into the remaining fields, which is done here exactly rather
        than dropped.

        The parameter files are NOT in this repository; `data/raw/slip/repo/
        download_data.sh` fetches them. Until then this path is untested against
        real files and is marked as such in `results/synthetic_planner.md`.
        """
        with np.load(Path(path)) as d:
            keys = {k.lower(): k for k in d.files}
            if "h" not in keys or "j" not in keys:
                raise KeyError(f"expected 'h' and 'J' in {path}, found {sorted(d.files)}")
            h_full = np.asarray(d[keys["h"]], dtype=float)
            j_full = np.asarray(d[keys["j"]], dtype=float)

        L, A = h_full.shape
        if j_full.shape != (L, L, A, A):
            raise ValueError(f"J is {j_full.shape}, expected {(L, L, A, A)}")

        sites = list(range(min(6, L))) if sites is None else list(sites)
        alphabet = tuple("ACDEFGHIKLMNPQRSTVWY"[:n_residues])
        keep = np.array(sites, dtype=int)
        res = np.arange(n_residues)

        # Wild type = argmax field at every position, including the frozen ones.
        wt_full = h_full.argmax(axis=1)

        frozen = np.array([i for i in range(L) if i not in set(sites)], dtype=int)
        h = h_full[np.ix_(keep, res)].copy()
        if len(frozen):
            # sum_f J[i, f, a, wt_f] -- the frozen sites' contribution is a field
            # on the mutable ones, not a constant, and dropping it would change
            # which sequence is optimal.
            contrib = np.zeros_like(h)
            for n_i, i in enumerate(keep):
                for f in frozen:
                    contrib[n_i] += j_full[i, f, res, wt_full[f]]
            h += contrib

        J = j_full[np.ix_(keep, keep, res, res)].copy()
        for k in range(len(keep)):
            J[k, k] = 0.0

        wt = "".join(alphabet[min(int(wt_full[i]), n_residues - 1)] for i in sites)
        label = name or f"slip_{Path(path).stem}_d{len(sites)}_a{n_residues}"
        return cls(label, alphabet, h, J, wt)
