# Final benchmark findings

The fixed-mutation GA had the lower median final error in 33 of the 55 completed benchmark–dimension groups. Adaptive mutation led in 22. The clearest dimension-dependent result was F9. Adaptive mutation won 21 of 25 seed pairs at 10 variables, while fixed mutation won all 25 at both 30 and 50 variables. Adaptive mutation also won all 25 pairs on F14 at 50 variables. [CEC2005 Tech Report](https://www.egr.msu.edu/~kdeb/papers/k2005005.pdf)

## Coverage and compute limits

| Functions | Variables in the analysis scope |
| --- | --- |
| F1–F15 | 10, 30 and 50 |
| F16–F20 | 10 and 30 |
| F21–F25 | 10 |

Available compute time before the deadline limited the dimensions tested. F1 evaluates a sum of squared deviations. Many later functions combine several calculations for each candidate, so a single evaluation can take more time. The same number of evaluations can therefore take longer on a later function than on F1. The scope was reduced at higher dimensions to retain coverage of all 25 functions. The CEC protocol uses dimensions 10, 30 and 50, so the results cover a reduced experimental matrix.

The report snapshot contained **1,375 matched pairs** out of 1,500 planned across 60 benchmark and variable-count combinations. Each usable pair had matching seed IDs, initial populations, optimum reference values, evaluation budgets, and target errors. Each run spent **10,000 evaluations per variable**. No usable pair contained a run that reached the target error of **0.001**. The convergence plots can still compare error at equal evaluation counts. [Fixed reports](../reports/final_run_fixed) · [Adaptive reports](../reports/final_run_adaptive)

## What each benchmark showed

The median leader is the strategy with the lower median error across the matched runs. The single-best leader is the strategy that found the lowest error on any one seed. Across the 55 complete groups, fixed won by the single-best measure 38 times and adaptive won 17 times.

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
| F16 | Several kinds of search difficulty are combined, and the settings interact across those regions. | Fixed at 10. **30 VARIABLES PENDING** | Fixed at 10. **30 VARIABLES PENDING** |
| F17 | F16 with additional noise in the score. | Fixed at 10. **30 VARIABLES PENDING** | Fixed at 10. **30 VARIABLES PENDING** |
| F18 | The score blends several regions with different local optima, making it hard to choose which region to explore. | Adaptive at 10. **30 VARIABLES PENDING** | Fixed at 10. **30 VARIABLES PENDING** |
| F19 | The best region is especially narrow, so a search can pass close by without finding it. | Adaptive at 10. **30 VARIABLES PENDING** | Fixed at 10. **30 VARIABLES PENDING** |
| F20 | The problem combines different search regions, with some best settings at an allowed limit. | Adaptive at 10. **30 VARIABLES PENDING** | Fixed at 10. **30 VARIABLES PENDING** |
| F21 | A different mix of search regions tests whether the method can cope with several kinds of difficulty in the same problem. | Adaptive at 10 | Adaptive at 10 |
| F22 | The problem mixes search regions and includes directions that require very different adjustment sizes. | Fixed at 10 | Adaptive at 10 |
| F23 | Small changes can cause sudden jumps in the score, while many settings still interact. | Adaptive at 10 | Fixed at 10 |
| F24 | Several difficulties appear together, including local traps and settings that affect one another. | Fixed at 10 | Fixed at 10 |
| F25 | The same kind of mixed problem as F24, with the freedom to search beyond the starting range. | Fixed at 10 | Fixed at 10 |

## Statistical significance and practical effect

We use a **two-sided exact paired sign test** to check whether one strategy wins more often across the seeds. **Paired** means we compare the two final errors from the same seed. The lower error wins. Under the test's starting assumption, each strategy has a 50% chance of winning a pair that ends without a tie. **Two-sided** means an unusually high number of wins counts as evidence in either direction. A split of 21 adaptive wins to 4 fixed wins is treated the same as 21 fixed wins to 4 adaptive wins. Ties are reported separately and left out of the test. [SciPy exact binomial-test documentation](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.binomtest.html)

The **raw p-value** is the chance of seeing a win count at least this uneven if each strategy has a 50% chance of winning. For example, on F9 at 10 variables, adaptive won 21 of 25 pairs. Under the 50/50 assumption, the chance of either strategy winning at least 21 times is about **0.091%**, giving a raw p-value of **0.000911**.

We use the **Holm correction** because we ran 55 tests. We order the raw p-values from smallest to largest and check them against cutoffs of 0.05 divided by 55, then 54, and so on. The first result that fails its cutoff, and all results after it, are treated as non-significant. This keeps the chance of any false positive across the full set of tests at 5% or below, assuming the individual tests are valid. F9 at 10 variables has a Holm-adjusted p-value of **0.0328**, so it passes the 0.05 threshold. We chose the test after looking at the results, so the findings are exploratory. [Holm, 1979](https://www.ime.usp.br/~abe/lista/pdf4R8xPVzCnX.pdf)

The **median paired difference** shows the typical size of the gap. For each seed, subtract fixed error from adaptive error and take the median across seeds. Negative values favour adaptive mutation and positive values favour fixed mutation. The sign test counts narrow and wide wins equally, so the size of the difference helps us judge whether the advantage matters.

In this snapshot, **22 of 55 groups** passed the Holm-adjusted threshold. Eighteen favoured fixed mutation and four favoured adaptive mutation by paired wins.

- **Adaptive:** F4 at 50 variables, F5 at 50, F9 at 10, and F14 at 50.
- **Fixed:** F1 at 10, 30 and 50 variables, F6 at 30 and 50, F9 at 30 and 50, F10 at 30 and 50, F11 at 10, F12 at 30 and 50, F13 at 10, 30 and 50, and F17, F24 and F25 at 10.

### Statistically significant results

Each row uses 25 matched seeds. The F16 to F20 results at 30 variables are pending and excluded from the correction.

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
| F17 | 10 | 23 | 2 | 0 | Fixed |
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

### F17

The adjusted test favoured the strategy shown in parentheses at 10 variables (fixed).

- **10 variables winner — Fixed** (F 130.42 vs A 158.81)

**30-VARIABLE RESULTS PENDING. ADD THE COMPARISON WHEN ALL 25 MATCHED PAIRS ARE COMPLETE.**

![F17 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F17.png)

### F24

The adjusted test favoured the strategy shown in parentheses at 10 variables (fixed).

- **10 variables winner — Adaptive** (F 362.51 vs A 340.46)

![F24 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F24.png)

### F25

The adjusted test favoured the strategy shown in parentheses at 10 variables (fixed).

- **10 variables winner — Fixed** (F 396.31 vs A 438.71)

![F25 convergence for fixed and adaptive mutation](../results/final_run_fixed_v_final_run_adaptive/convergence_F25.png)

## Conclusion

Adaptive mutation showed promise on some problems where the search can get stuck among many locally good answers, where the best answer sits on a search boundary, or where the scores are noisy. It won on F9 at 10 variables, F14 at 50, F5 at 50, and the noisy F4 at 50. Those advantages depended on the problem and its size. Fixed mutation won on the noisy F17 at 10 variables and on F9 at both 30 and 50 variables. Fixed mutation was the stronger choice overall in this experiment. It consistently refined solutions on the smooth F1 problem and performed well on several harder problems where variables interact, including F10 and F13. These results support fixed mutation as the starting choice for this GA, with adaptive mutation worth testing when progress stalls on a particular problem.

## 7. Comparison with the literature

**TO DO:** Find published CEC 2005 results for the same functions, variable counts, and evaluation budgets. Check that the reported error measures and stopping rules are comparable before comparing the numbers.

## Correctness checks during development

During development, we checked that mutation stayed within bounds when clipping was enabled and that the adaptive rate reset when fitness improved. We confirmed that repeating a run with the same seed and deterministic objective reproduced its results, and that the evaluation budget included the starting population. We also checked the reported errors and convergence points against small examples with known results.

## Limitations

- **F16–F20 AT 30 VARIABLES PENDING. ADD THE RESULTS WHEN ALL 25 MATCHED PAIRS ARE COMPLETE.** At the latest check, F16 had 7 matched pairs and F20 had 16. F17–F19 had 0, 0 and 0, respectively.
- We inadvertently reused two pilot seeds, 100 and 200, in the final runs. A sensitivity analysis excluding those seeds would show whether the conclusions depend on that oversight. [Final seeds](../seeds/seeds.csv) · [Pilot seeds](../seeds/pilot_seeds.csv)
- Results at 10 variables for F21–F25 give no evidence about performance at 30 or 50 variables.

### Updates after F16–F20 finish at 30 variables

- [ ] Verify that each of the five functions has 25 completed fixed and adaptive pairs with matching seeds, starting populations, targets, and evaluation budgets.
- [ ] Update the number of completed pairs and comparisons in the opening and coverage sections. Recalculate the overall counts for the median and single-best winners.
- [ ] Fill in the five 30-variable entries in the benchmark table with the median and single-best winners.
- [ ] Regenerate the solution-quality table and convergence figures. Update any F16–F20 figures shown in the findings with the completed 30-variable panels and their final average errors.
- [ ] Rerun the paired sign tests and apply the Holm correction across all 60 comparisons. Update the significance totals, winner table, and corresponding graphs and captions. Adding tests can change the adjusted p-values for earlier comparisons.
- [ ] Remove the pending placeholders after the updated results have been checked.
