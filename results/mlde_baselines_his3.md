# Published MLDE methods, re-priced at equal oracle reads

> ⚠️ **SUPERSEDED, 2026-12-02 — this measures the wrong regime.** The HIS3 table below scores
> against the **full 496,137-variant library**, which asks a model to rank half a million candidates
> from 1,536 measurements. At that pool-to-budget **nothing works**: the model reaches 0.01 and
> screening 0.000, so the apparent "random screening beats every model-guided method" is a comparison
> between two methods that both found nothing. It was committed as a headline in `cb4ac0b` and is
> **withdrawn**.
>
> No campaign has this task — you rank a library you can synthesise, not every variant someone once
> measured. Hold HIS3's pool at a synthesisable 20,000 and the model wins **5.2×**, in line with every
> other assay. The replacement measurements are `results/crossover_real.md` (91 of 92 multi-mutant
> cells favour the model; 227 of 246 overall, p = 1 × 10⁻⁴⁶) and `results/crossover_decomposition.md`.
> `RESEARCH_PLAN.md` Step 11.3 records the verdict, and the pool sweep in `crossover_real.md` locates
> the crossover at pool/budget ≈ 3.3.
>
> The *method* accounting below — equal distinct reads, `+100` for unmeasured nominations, directed
> evolution charged per neighbour — is correct and is what the replacements use. It is the benchmark
> framing that was wrong, not the pricing.

Every method is handed the same hard budget of **distinct** oracle reads and nominates 100 variants. `reads` is what it spent; `+100` marks a method whose nominations are unmeasured, so delivering a protein costs 100 reads more. `pct` is the fraction of the library its best nomination beats. Mean of 5 seeds.

`directed-evolution` is charged for every neighbour it evaluates, which is the accounting the literature omits: one step on a four-site library over 20 residues is 76 reads.

## HIS3

| method | features | B=96 pct | B=384 pct | B=1536 pct | B=6144 pct | B=96 p@100 | B=384 p@100 | B=1536 p@100 | B=6144 p@100 | reads |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| random-screen | — | 0.9917 | 0.9980 | 0.9996 | 0.9999 | 0.000 | 0.000 | 0.006 | 0.016 | 2,040 |
| directed-evolution | — | 0.9908 | 0.9972 | 0.9985 | 0.9995 | 0.000 | 0.000 | 0.002 | 0.002 | 1,135 |
| mlde | onehot | 0.9908 | 0.9857 | 0.9868 | 0.9971 | 0.000 | 0.000 | 0.000 | 0.000 | 2,140 |
| active-4r | onehot | 0.9924 | 0.9947 | 0.9958 | 0.9996 | 0.000 | 0.002 | 0.002 | 0.006 | 2,140 |
| active-16r | onehot | 0.9915 | 0.9955 | 0.9993 | 0.9996 | 0.000 | 0.000 | 0.002 | 0.006 | 2,140 |

