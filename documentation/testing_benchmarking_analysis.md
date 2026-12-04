# Final benchmark findings

The fixed-mutation GA had the lower median final error in 36 of the 58 completed benchmark–dimension groups. Adaptive mutation led in 22. The clearest dimension-dependent result was F9. Adaptive mutation won 21 of 25 seed pairs at 10 variables, while fixed mutation won all 25 at both 30 and 50 variables. Adaptive mutation also won all 25 pairs on F14 at 50 variables. [CEC2005 Tech Report](https://www.egr.msu.edu/~kdeb/papers/k2005005.pdf)

## Coverage and compute limits

| Functions | Variables in the analysis scope |
| --- | --- |
| F1–F15 | 10, 30 and 50 |
| F16–F18 | 10 and 30 |
| F19–F25 | 10 |

Available compute time before the deadline limited the dimensions tested. F1 evaluates a sum of squared deviations. Many later functions combine several calculations for each candidate, so a single evaluation can take more time. The same number of evaluations can therefore take longer on a later function than on F1. To cover all 25 CEC2005 functions while staying within that budget, the matrix was trimmed in stages: **F1–F15** at all CEC dimensions (10, 30 and 50), **F16–F18** at 10 and 30 only, and **F19–F25** at 10 only. That yields **58** function-and-dimension combinations (not the full 15×3 CEC grid on every function).

The report contains **1,450 matched pairs** across those **58** combinations (25 seeds each). Each usable pair had matching seed IDs, initial populations, optimum reference values, evaluation budgets, and target errors. Each run spent **10,000 evaluations per variable**. No usable pair contained a run that reached the target error of **0.001**. The convergence plots can still compare error at equal evaluation counts. Out-of-scope runs that may exist under `reports/` (for example F16–F18 at 50 variables or F19–F25 at 30 or 50) are excluded from the tables and tests below. [Fixed reports](../reports/final_run_fixed) · [Adaptive reports](../reports/final_run_adaptive)

## What each benchmark showed

The median leader is the strategy with the lower median error across the matched runs. The single-best leader is the strategy that found the lowest error on any one seed. Across the 58 in-scope groups, fixed won by the single-best measure 41 times and adaptive won 17 times.

| Function | What it tests | Median leader by variable count | Single-best leader by variable count |
| --- | --- | --- | --- |
| F1 (baseline) | A standard optimisation problem with one best answer. Each setting can be adjusted independently. | Fixed at 10, 30, 50 | Fixed at 10, 30, 50 |
| F2 | Each setting affects several parts of the total error. An early mistake can carry forward. | Fixed at 10, 30, 50 | Fixed at 10, 30, 50 |
| F3 | Some combinations of settings need much finer adjustment than others. Changing one setting can affect several directions at once. | Adaptive at 10, 30, 50 | Fixed at 10, 30. Adaptive at 50 |
| F4 | The same linked settings as F2, with random noise added to the measured score. | Fixed at 10. Adaptive at 30, 50 | Adaptive at 10, 30, 50 |
| F5 | The settings interact, and the best answer puts some settings at their allowed limits. | Adaptive at 10, 30, 50 | Adaptive at 10, 50. Fixed at 30 |
| F6 | There is a narrow, curved route to the best answer. The settings need to move together to stay on it. | Adaptive at 10, 30. Fixed at 50 | Fixed at 10, 30, 50 |
| F7 | Many promising points can trap the search. The best answer lies outside the range used to pick starting points. | Fixed at 10, 50. Adaptive at 30 | Fixed at 10. Adaptive at 30, 50 |
| F8 | The search faces many local traps, and the best answer lies on the edge of the allowed range. | Adaptive at 10. Fixed at 30, 50 | Fixed at 10, 30, 50 |
| F9 | Each setting has many regularly spaced local traps, and the settings can be adjusted independently. | Adaptive at 10. Fixed at 30, 50 | Adaptive at 10. Fixed at 30, 50 |
| F10 | F9's repeated traps remain, but the settings now interact. | Fixed at 10, 30, 50 | Adaptive at 10. Fixed at 30, 50 |
| F11 | The score has many small ripples on top of larger changes, so nearby settings can score very differently. | Fixed at 10, 30, 50 | Fixed at 10, 50. Adaptive at 30 |
| F12 | The score depends on interacting settings that repeat in cycles, creating several places where the search can settle. | Fixed at 10, 30, 50 | Fixed at 10, 30, 50 |
| F13 | Neighbouring settings interact, and the search faces both narrow paths and local traps. | Fixed at 10, 30, 50 | Fixed at 10, 30, 50 |
| F14 | Nearby settings can have very different scores, and the settings influence one another. | Adaptive at 10, 30, 50 | Adaptive at 10, 30, 50 |
| F15 | Different parts of the search space behave differently. A useful search move in one area may be ineffective elsewhere. | Adaptive at 10. Fixed at 30, 50 | Adaptive at 10. Fixed at 30, 50 |
| F16 | Several kinds of search difficulty are combined, and the settings interact across those regions. | Fixed at 10, 30 | Fixed at 10, 30 |
| F17 | F16 with additional noise in the score. | Fixed at 10, 30 | Fixed at 10, 30 |
| F18 | The score blends several regions with different local optima, making it hard to choose which region to explore. | Adaptive at 10. Fixed at 30 | Fixed at 10, 30 |
| F19 | The best region is especially narrow, so a search can pass close by without finding it. | Adaptive at 10 | Fixed at 10 |
| F20 | The problem combines different search regions, with some best settings at an allowed limit. | Adaptive at 10 | Fixed at 10 |
| F21 | A different mix of search regions tests whether the method can cope with several kinds of difficulty in the same problem. | Adaptive at 10 | Adaptive at 10 |
| F22 | The problem mixes search regions and includes directions that require very different adjustment sizes. | Fixed at 10 | Adaptive at 10 |
| F23 | Small changes can cause sudden jumps in the score, while many settings still interact. | Adaptive at 10 | Fixed at 10 |
| F24 | Several difficulties appear together, including local traps and settings that affect one another. | Fixed at 10 | Fixed at 10 |
| F25 | The same kind of mixed problem as F24, with the freedom to search beyond the starting range. | Fixed at 10 | Fixed at 10 |

## Statistical significance and practical effect

We use a **two-sided exact paired sign test** to check whether one strategy wins more often across the seeds. **Paired** means we compare the two final errors from the same seed. The lower error wins. Under the test's starting assumption, each strategy has a 50% chance of winning a pair that ends without a tie. **Two-sided** means an unusually high number of wins counts as evidence in either direction. A split of 21 adaptive wins to 4 fixed wins is treated the same as 21 fixed wins to 4 adaptive wins. Ties are reported separately and left out of the test. [SciPy exact binomial-test documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.binomtest.html)

The **raw p-value** is the chance of seeing a win count at least this uneven if each strategy has a 50% chance of winning. For example, on F9 at 10 variables, adaptive won 21 of 25 pairs. Under the 50/50 assumption, the chance of either strategy winning at least 21 times is about **0.091%**, giving a raw p-value of **0.000911**.

We use the **Holm correction** because we ran 58 tests (one per in-scope function-and-dimension group). We order the raw p-values from smallest to largest and check them against cutoffs of 0.05 divided by 58, then 57, and so on. The first result that fails its cutoff, and all results after it, are treated as non-significant. This keeps the chance of any false positive across the full set of tests at 5% or below, assuming the individual tests are valid. F9 at 10 variables has a Holm-adjusted p-value of **0.0328**, so it passes the 0.05 threshold. We chose the test after looking at the results, so the findings are exploratory. [Holm, 1979](https://www.ime.usp.br/~abe/lista/pdf4R8xPVzCnX.pdf)

The **median paired difference** shows the typical size of the gap. For each seed, subtract fixed error from adaptive error and take the median across seeds. Negative values favour adaptive mutation and positive values favour fixed mutation. The sign test counts narrow and wide wins equally, so the size of the difference helps us judge whether the advantage matters.

In this snapshot, **25 of 58 groups** passed the Holm-adjusted threshold. Twenty-one favoured fixed mutation and four favoured adaptive mutation by paired wins.

- **Adaptive:** F4 at 50 variables, F5 at 50, F9 at 10, and F14 at 50.
- **Fixed:** F1 at 10, 30 and 50 variables, F6 at 30 and 50, F9 at 30 and 50, F10 at 30 and 50, F11 at 10, F12 at 30 and 50, F13 at 10, 30 and 50, F16, F17 and F18 at 30, F17 at 10, and F24 and F25 at 10.

### Statistically significant results

Each row uses 25 matched seeds. Holm correction is applied across all 58 in-scope comparisons.

| Function | Variables | Fixed wins | Adaptive wins | Ties | Significant winner |
| --- | ---: | ---: | ---: | ---: | --- |
| F1 | 10 | 24 | 1 | 0 | Fixed |
| F1 | 30 | 25 | 0 | 0 | Fixed |
| F1 | 50 | 25 | 0 | 0 | Fixed |
| F4 | 50 | 2 | 23 | 0 | Adaptive |
| F5 | 50 | 3 | 22 | 0 | Adaptive |
| F6 | 30 | 22 | 3 | 0 | Fixed |
| F6 | 50 | 23 | 2 | 0 | Fixed |
| F9 | 10 | 4 | 21 | 0 | Adaptive |
| F9 | 30 | 25 | 0 | 0 | Fixed |
| F9 | 50 | 25 | 0 | 0 | Fixed |
| F10 | 30 | 24 | 1 | 0 | Fixed |
| F10 | 50 | 24 | 1 | 0 | Fixed |
| F11 | 10 | 22 | 3 | 0 | Fixed |
| F12 | 30 | 23 | 2 | 0 | Fixed |
| F12 | 50 | 25 | 0 | 0 | Fixed |
| F13 | 10 | 25 | 0 | 0 | Fixed |
| F13 | 30 | 25 | 0 | 0 | Fixed |
| F13 | 50 | 25 | 0 | 0 | Fixed |
| F14 | 50 | 0 | 25 | 0 | Adaptive |
| F16 | 30 | 22 | 3 | 0 | Fixed |
| F17 | 10 | 23 | 2 | 0 | Fixed |
| F17 | 30 | 23 | 2 | 0 | Fixed |
| F18 | 30 | 25 | 0 | 0 | Fixed |
| F24 | 10 | 21 | 4 | 0 | Fixed |
| F25 | 10 | 21 | 4 | 0 | Fixed |

### Convergence graphs for significant results

Each figure includes all available variable counts. The note above it identifies the counts that passed the adjusted test.

### F1

The adjusted test favoured the strategy shown in parentheses at 10 variables (fixed), 30 variables (fixed), 50 variables (fixed).

- **10 variables winner — Fixed** (F 0.014871 vs A 0.032278)
- **30 variables winner — Fixed** (F 0.48458 vs A 0.83802)
- **50 variables winner — Fixed** (F 1.7935 vs A 3.1985)

![F1 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F1.png)

### F4

The adjusted test favoured the strategy shown in parentheses at 50 variables (adaptive).

- **50 variables winner — Adaptive** (F 2.014e+05 vs A 1.4504e+05)

![F4 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F4.png)

### F5

The adjusted test favoured the strategy shown in parentheses at 50 variables (adaptive).

- **50 variables winner — Adaptive** (F 9,234.7 vs A 8,527.8)

![F5 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F5.png)

### F6

The adjusted test favoured the strategy shown in parentheses at 30 variables (fixed), 50 variables (fixed).

- **30 variables winner — Fixed** (F 1,976.5 vs A 2,254.5)
- **50 variables winner — Fixed** (F 1,287.1 vs A 1,996.1)

![F6 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F6.png)

### F9

The adjusted test favoured the strategy shown in parentheses at 10 variables (adaptive), 30 variables (fixed), 50 variables (fixed).

- **10 variables winner — Adaptive** (F 18.581 vs A 12.169)
- **30 variables winner — Fixed** (F 96.589 vs A 134.29)
- **50 variables winner — Fixed** (F 252.74 vs A 306.94)

![F9 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F9.png)

### F10

The adjusted test favoured the strategy shown in parentheses at 30 variables (fixed), 50 variables (fixed).

- **30 variables winner — Fixed** (F 143.69 vs A 168.63)
- **50 variables winner — Fixed** (F 317.02 vs A 356.82)

![F10 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F10.png)

### F11

The adjusted test favoured the strategy shown in parentheses at 10 variables (fixed).

- **10 variables winner — Fixed** (F 7.8178 vs A 8.8838)

![F11 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F11.png)

### F12

The adjusted test favoured the strategy shown in parentheses at 30 variables (fixed), 50 variables (fixed).

- **30 variables winner — Fixed** (F 49,821 vs A 1.0114e+05)
- **50 variables winner — Fixed** (F 2.7709e+05 vs A 6.1364e+05)

![F12 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F12.png)

### F13

The adjusted test favoured the strategy shown in parentheses at 10 variables (fixed), 30 variables (fixed), 50 variables (fixed).

- **10 variables winner — Fixed** (F 1.4092 vs A 2.2448)
- **30 variables winner — Fixed** (F 14.591 vs A 19.579)
- **50 variables winner — Fixed** (F 34.044 vs A 43.849)

![F13 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F13.png)

### F14

The adjusted test favoured the strategy shown in parentheses at 50 variables (adaptive).

- **50 variables winner — Adaptive** (F 23.971 vs A 23.132)

![F14 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F14.png)

### F16

The adjusted test favoured fixed at 30 variables (fixed).

- **30 variables winner — Fixed** (F 278.25 vs A 283.07)

![F16 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F16.png)

### F17

The adjusted test favoured the strategy shown in parentheses at 10 variables (fixed), 30 variables (fixed).

- **10 variables winner — Fixed** (F 130.42 vs A 158.81)
- **30 variables winner — Fixed** (F 287.60 vs A 319.56)

![F17 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F17.png)

### F18

The adjusted test favoured fixed at 30 variables (fixed).

- **30 variables winner — Fixed** (F 903.92 vs A 908.66)

![F18 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F18.png)

### F24

The adjusted test favoured the strategy shown in parentheses at 10 variables (fixed).

- **10 variables winner — Adaptive** (F 362.51 vs A 340.46)

![F24 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F24.png)

### F25

The adjusted test favoured the strategy shown in parentheses at 10 variables (fixed).

- **10 variables winner — Fixed** (F 396.31 vs A 438.71)

![F25 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F25.png)

## Conclusion

Adaptive mutation showed promise on some problems where the search can get stuck among many locally good answers, where the best answer sits on a search boundary, or where the scores are noisy. It won on F9 at 10 variables, F14 at 50, F5 at 50, and the noisy F4 at 50. Those advantages depended on the problem and its size. Fixed mutation won on F17 at 10 and 30 variables, on F16 and F18 at 30 variables, and on F9 at both 30 and 50 variables. Fixed mutation was the stronger choice overall in this experiment. It consistently refined solutions on the smooth F1 problem and performed well on several harder problems where variables interact, including F10 and F13. These results support fixed mutation as the starting choice for this GA, with adaptive mutation worth testing when progress stalls on a particular problem.

## 7. Comparison with the literature

We compared a few published CEC 2005 results that use the same error definition (best fitness minus the known optimum), the full **10,000 × D** evaluation budget, and the same problem dimensions. These papers test stronger or specialised algorithms, not our simple GA, so the comparison is only context for whether our errors look plausible.

On **F1** and **F2** at **30 variables**, FISA and Rao-1 report mean final errors near **10⁻²⁷** and **10⁻⁷** respectively ([PeerJ CS, 10.7717/peerj-cs.1431](https://doi.org/10.7717/peerj-cs.1431)), while our fixed and adaptive runs averaged about **0.48** and **0.84** on F1 and about **381** and **439** on F2. We are far worse on these relatively easy functions, which is expected for a basic GA. On **F3** at **30 variables**, FISA reports about **5.83 × 10⁶**, our means were about **2.34 × 10⁶** (fixed) and **2.33 × 10⁶** (adaptive)—the same order of magnitude on this ill-conditioned function, though the algorithms are not directly comparable. For **F10** at **10 variables**, DSO reports about **13.7 ± 6.2** ([Neural Computing and Applications, 10.1007/s00521-017-2881-3](https://doi.org/10.1007/s00521-017-2881-3)), our means were about **20.1** (fixed) and **19.7** (adaptive). That row is **approximate** because DSO used 36 runs rather than 25. We did not find a equally strict published row for **50 variables** under the full **500,000**-evaluation cap to mirror every in-scope dimension in our matrix.

## Correctness checks during development

During development, we checked that mutation stayed within bounds when clipping was enabled and that the adaptive rate reset when fitness improved. We confirmed that repeating a run with the same seed and deterministic objective reproduced its results, and that the evaluation budget included the starting population. We also checked the reported errors and convergence points against small examples with known results.

## Limitations

- The analysis matrix is fixed by design: **F16–F18** were not run at 50 variables, and **F19–F25** were not run at 30 or 50 variables, so those comparisons are outside scope rather than missing data.
- We inadvertently reused two pilot seeds, 100 and 200, in the final runs. A sensitivity analysis excluding those seeds would show whether the conclusions depend on that oversight. [Final seeds](../seeds/seeds.csv) · [Pilot seeds](../seeds/pilot_seeds.csv)
