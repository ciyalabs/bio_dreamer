# Can a fitted surrogate reach the accuracy planning needs, as the region grows?

Potts landscapes, 20 residues per site. Trained on `budget` random measurements, scored by Spearman against exact fitness on 4000 held-out random sequences. Mean of 3 seeds. **The bar is ρ ≥ 0.8**, from `results/dimension_sweep.md`.

| sites | budget | additive | pairwise | factorised-r8 | params (add / pair / fact) |
|---:|---:|---:|---:|---:|---:|
| 4 | 500 | +0.650 | +0.728 | +0.496 | 80 / 2,480 / 720 |
| 4 | 2000 | +0.681 | **+0.925** | +0.703 | 80 / 2,480 / 720 |
| 8 | 500 | +0.565 | +0.595 | +0.469 | 160 / 11,360 / 1,440 |
| 8 | 2000 | +0.656 | +0.727 | +0.412 | 160 / 11,360 / 1,440 |
| 16 | 500 | +0.502 | +0.514 | +0.466 | 320 / 48,320 / 2,880 |
| 16 | 2000 | +0.674 | +0.681 | +0.417 | 320 / 48,320 / 2,880 |
| 32 | 500 | +0.323 | +0.389 | +0.225 | 640 / 199,040 / 5,760 |
| 32 | 2000 | +0.595 | +0.578 | +0.371 | 640 / 199,040 / 5,760 |

**Bold** clears the bar planning needs.

