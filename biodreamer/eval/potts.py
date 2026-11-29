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

    def variance_split(self) -> tuple[float, float]:
        """(additive variance, pure-pair variance) over the uniform sequence measure.

        Only meaningful on CENTRED couplings, which is what `random` and
        `from_slip_npz` produce: once each coupling block has zero marginal means,
        the additive and pair parts are orthogonal under a uniform product
        measure, so the two variances add to the total and neither contaminates
        the other.

        Computed by enumeration, which works for any alphabet.
        `walsh_variance_by_order` is exact too but only for binary sites, and
        restricting the calibration to binary was an unnecessary limit -- the
        real assays are 20-letter, and matching their measured ruggedness needs
        this.
        """
        seqs = self.enumerate_sequences()
        idx = {a: i for i, a in enumerate(self.alphabet)}
        S = np.array([[idx[c] for c in s] for s in seqs], dtype=np.intp)
        n = self.n_sites
        add = self.field[np.arange(n), S].sum(axis=1)
        pair = np.zeros(len(seqs))
        for i in range(n):
            for j in range(i + 1, n):
                pair += self.coupling[i, j][S[:, i], S[:, j]]
        return float(np.var(add)), float(np.var(pair))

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

        if epistatic_fraction == 0.0:
            return PottsLandscape(
                self.name, self.alphabet, self.field, np.zeros_like(self.coupling), self.wild_type
            )

        v1, v2 = self.variance_split()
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
        n_residues: int | None = None,
        name: str | None = None,
    ) -> "PottsLandscape":
        """Load a SLIP / Mogwai Potts state dict and restrict it to a sub-landscape.

        The file holds `bias` (L, A), `weight` (L, A, L, A) and `query_seq` (L,),
        and the conventions are not the obvious ones. Both arrays are **negated**
        -- Mogwai stores logits, so its couplings are the negative of the energy
        couplings -- and `weight` is axis-ordered (i, a, j, b), not (i, j, a, b).
        Both are taken from `potts_model.load_from_mogwai_npz` in
        `data/raw/slip/repo`, not guessed; an earlier version of this method
        guessed keys `h`/`J` and the wrong axis order, and would have produced a
        silently transposed landscape.

        A full-length Potts model is not something a planner can be validated on,
        so a handful of `sites` are made mutable and the rest frozen at the wild
        type. Freezing is exact: a frozen site's couplings become a field on the
        mutable ones, which is computed here rather than dropped.

        Residues are reindexed so that index 0 is the wild type at every site,
        matching `random`, where the wild type is `alphabet[0] * n_sites`. With
        `n_residues` set, each site keeps its wild type plus the next
        `n_residues - 1` residues in file order.

        The parameter files for the five real proteins are NOT in this
        repository; `data/raw/slip/repo/download_data.sh` fetches them. The test
        fixture that ships with SLIP is, and
        `test_the_slip_loader_reproduces_slips_own_energy` checks this method
        against SLIP's own einsum on it.
        """
        with np.load(Path(path)) as d:
            missing = {"bias", "weight", "query_seq"} - set(d.files)
            if missing:
                raise KeyError(f"{path} is missing {sorted(missing)}; found {sorted(d.files)}")
            bias = -1.0 * np.asarray(d["bias"], dtype=float)
            w = -1.0 * np.asarray(d["weight"], dtype=float)
            wt_full = np.asarray(d["query_seq"], dtype=int)

        # (L, A, L, A) -> (L, L, A, A), exactly as load_from_mogwai_npz does
        j_full = np.moveaxis(w, [0, 1, 2, 3], [0, 2, 1, 3])
        L, A = bias.shape
        if j_full.shape != (L, L, A, A):
            raise ValueError(f"weight gives {j_full.shape}, expected {(L, L, A, A)}")

        sites = list(range(L)) if sites is None else list(sites)
        keep = np.array(sites, dtype=int)
        n_res = A if n_residues is None else int(n_residues)
        if not 2 <= n_res <= A:
            raise ValueError(f"n_residues must be in [2, {A}], got {n_res}")

        # Per site: the wild-type residue first, then the next in file order.
        sel = np.array(
            [[wt_full[i]] + [r for r in range(A) if r != wt_full[i]][: n_res - 1] for i in sites],
            dtype=int,
        )

        # The two assumptions this method makes about the file, checked rather
        # than assumed: a zero coupling diagonal and symmetric blocks. Both hold
        # for SLIP's own fixture; a file that broke either would be silently
        # mis-read, since `fitness` sums ordered pairs and halves.
        for i in range(L):
            if not np.allclose(j_full[i, i], 0.0):
                raise ValueError(f"{path}: coupling block [{i},{i}] is not zero")
        if not np.allclose(j_full, np.transpose(j_full, (1, 0, 3, 2))):
            raise ValueError(f"{path}: couplings are not symmetric")

        frozen = np.array([i for i in range(L) if i not in set(sites)], dtype=int)
        n = len(sites)
        h = np.empty((n, n_res))
        for k, i in enumerate(sites):
            h[k] = bias[i, sel[k]]
            for f in frozen:
                # a frozen partner contributes a field, not a constant
                h[k] += j_full[i, f, sel[k], wt_full[f]]

        # ...and the frozen sites' own fields and mutual couplings are a genuine
        # constant. Dropping it would leave every sub-landscape fitness shifted
        # relative to the full model, which no result depends on but which makes
        # "freezing is exact" false. Parked on site 0, as in `centre_couplings`.
        if len(frozen):
            const = float(bias[frozen, wt_full[frozen]].sum())
            for a_i, f in enumerate(frozen):
                for g in frozen[a_i + 1 :]:
                    const += float(j_full[f, g, wt_full[f], wt_full[g]])
            h[0] += const

        J = np.zeros((n, n, n_res, n_res))
        for k, i in enumerate(sites):
            for m, jj in enumerate(sites):
                if k != m:
                    J[k, m] = j_full[np.ix_([i], [jj], sel[k], sel[m])][0, 0]

        alphabet = tuple("ACDEFGHIKLMNPQRSTVWY"[:n_res])
        wt = alphabet[0] * n
        label = name or f"slip_{Path(path).stem}_d{n}_a{n_res}"
        return cls(label, alphabet, h, J, wt)
