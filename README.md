# Evolutionary algorithms — fixed vs adaptive mutation

Examining the effects of fixed versus stagnation-based adaptive mutation in a custom real-coded genetic algorithm on CEC 2005 benchmarks.

## Project structure

| Path | Purpose |
| --- | --- |
| `genetic_algorithm.py` | Core GA: selection, crossover, mutation, evaluation budget, JSON reports |
| `genetic_algorithm_builder.py` | Builds a GA for a given CEC 2005 function and dimension |
| `config.py` / `config.json` | Validated hyperparameters (shared by both strategies except `adaptive_mutation`) |
| `set_runner.py` | Runs all benchmarks × dimensions × seeds from `seeds/seeds.csv` |
| `main.py` | Entry point (`SetRunner.run_all_sets`) |
| `plot_results.py` | Compares two report folders → CSV tables and convergence PNGs |
| `documentation/design_documentation.md` | Architecture, operators, parameters, pilot work |
| `documentation/testing_benchmarking_analysis.md` | Benchmark results, statistics, literature comparison |
| `reports/` | Per-run JSON logs (`final_run_fixed`, `final_run_adaptive`, etc.) |
| `results/` | Aggregated outputs from `plot_results.py` |
| `seeds/seeds.csv` | 25 reproducible RNG seeds |

## Requirements

- Python 3.10+ (developed on 3.12)
- Packages: `numpy`, `pydantic`, `opfunu` (CEC 2005 objectives), plus for analysis only: `matplotlib`, `pandas`

Install:

```bash
pip install numpy pydantic opfunu matplotlib pandas
```

No EA frameworks (DEAP, PyGAD, pymoo, etc.) are used for the algorithm itself.

## Configuration

Edit `config.json`:

| Field | Role |
| --- | --- |
| `adaptive_mutation` | `false` = fixed mutation rate; `true` = stagnation-based adaptive rate |
| `mutation_rate` | Fixed rate, or floor when adaptive |
| `mutation_step` | Uniform perturbation range per mutated gene |
| `crossover_rate`, `crossover_signal`, `population_size`, `number_of_offspring` | Standard GA settings |
| `evaluations_per_variable` | 10,000 per CEC 2005 (budget = value × number of genes) |
| `target_error` | Threshold for recording first hit (reports `first_target_evaluation`) |

## Running the GA

From the repository root:

```bash
python main.py
```

By default this runs all CEC 2005 functions (F1–F25) at 10, 30, and 50 genes for every seed in `seeds/seeds.csv`, and writes JSON under `reports/run_<id>/`.

To run a single function, use Python interactively or extend `SetRunner` (e.g. `SetRunner().run_set("F1", save_report=True, run_name="my_run")`).

For the published comparison:

1. Set `"adaptive_mutation": false`, run and save reports under `reports/final_run_fixed/`.
2. Set `"adaptive_mutation": true`, repeat into `reports/final_run_adaptive/` with the same seeds so pairs match.

Each JSON report includes `best_error`, `evaluation_budget`, `initial_population`, per-generation `best_so_far_error`, and other fields used in analysis.

## Reproducing analysis outputs

Compare the two final folders:

```bash
python plot_results.py
```

Defaults in `plot_results.py`:

- Run 1: `reports/final_run_fixed`
- Run 2: `reports/final_run_adaptive`

Outputs:

- `results/final_run_fixed_v_final_run_adaptive/solution_quality.csv`
- `results/final_run_fixed_v_final_run_adaptive/statistical_significance.csv`
- `results/final_run_fixed_v_final_run_adaptive/convergence_F*.png`

## Interpreting reports

- `best_error`: best fitness minus known optimum (lower is better).
- `evaluations` / `evaluation_budget`: should be equal when a run completed (10,000 × chromosome length).
- `generations[].best_so_far_error`: used for convergence plots (mean across seeds at checkpoints).
- Matched pairs require the same seed, `initial_population`, `optimum_fitness`, `evaluation_budget` and `target_error` in both fixed and adaptive JSON files.

## Documentation

Full design and benchmarking evaluation are under `documentation/`.