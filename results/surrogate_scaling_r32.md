# Can a fitted surrogate reach the accuracy planning needs, as the region grows?

Potts landscapes, 20 residues per site. Trained on `budget` random measurements, scored by Spearman against exact fitness on 4000 held-out random sequences. Mean of 3 seeds. **The bar is ρ ≥ 0.8**, from `results/dimension_sweep.md`.

| sites | budget | additive | pairwise | factorised-r32 | params (add / pair / fact) |
|---:|---:|---:|---:|---:|---:|
| 4 | 2000 | +0.680 | **+0.922** | **+0.875** | 80 / 2,480 / 2,640 |
| 4 | 8000 | +0.693 | **+0.999** | **+0.984** | 80 / 2,480 / 2,640 |
| 8 | 2000 | +0.656 | +0.731 | +0.577 | 160 / 11,360 / 5,280 |
| 8 | 8000 | +0.680 | **+0.925** | +0.687 | 160 / 11,360 / 5,280 |
| 16 | 2000 | +0.670 | +0.677 | +0.562 | 320 / 48,320 / 10,560 |
| 16 | 8000 | +0.702 | +0.761 | +0.501 | 320 / 48,320 / 10,560 |
| 32 | 2000 | +0.599 | +0.580 | +0.331 | 640 / 199,040 / 21,120 |
| 32 | 8000 | — | — | — | 640 / 199,040 / 21,120 |

**Bold** clears the bar planning needs.

