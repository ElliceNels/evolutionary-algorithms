"""Compare two different GA run folders."""

import json
from bisect import bisect_right
from collections import defaultdict
from math import comb, isfinite
from pathlib import Path
from statistics import fmean, median, stdev
import matplotlib.pyplot as plt

import numpy as np
import pandas as pd

class RunComparator:

    SIGNIFICANCE_LEVEL = 0.05

    def __init__(self, run_folder_1, run_folder_2):
        self.run_folder_1 = run_folder_1
        self.run_folder_2 = run_folder_2
        self.run_name1 = Path(run_folder_1).name
        self.run_name2 = Path(run_folder_2).name
        self.groups_keys_1 = RunComparator._load_groups_keys(run_folder_1)
        self.groups_keys_2 = RunComparator._load_groups_keys(run_folder_2)
        group_keys = self.groups_keys_1.keys() | self.groups_keys_2.keys()
        self.all_benchmarks = sorted({benchmark for benchmark, _ in group_keys}, key=lambda name: int(name[1:]))
        self.all_variable_counts = sorted({variables for _, variables in group_keys})
        self.output_parent_folder = Path("results") / f"{self.run_name1}_v_{self.run_name2}"
        self.output_parent_folder.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _load_groups_keys(run_folder):
        """Load the group keys from a run folder, returning a dictionary mapping (benchmark, variable_count) to a dictionary of seed to report path."""

        groups = defaultdict(dict)
        for path in Path(run_folder).glob("*/*_genes/seed_*.json"):
            group = (path.parent.parent.name, int(path.parent.name.split("_")[0]))
            groups[group][int(path.stem.removeprefix("seed_"))] = path
        if not groups:
            raise ValueError(f"No run reports found in {run_folder}")
        return groups

    @staticmethod
    def _read_report(path):
        try:
            with path.open(encoding="utf-8") as file:
                report = json.load(file)
        except OSError as exc:
            raise OSError(f"Could not read report {path}: {exc}") from exc
        except ValueError as exc:
            raise ValueError(f"Invalid report {path}: {exc}") from exc
        if not isinstance(report, dict):
            raise ValueError(f"Report {path} must contain a JSON object")
        return report

    def _load_group_values(self, groups, benchmark, variable_count):
        """Load all reports for a given benchmark and variable count."""
        group = (benchmark, variable_count)
        if group not in groups:
            raise ValueError(f"No reports found for {benchmark} with {variable_count} genes")

        return [self._read_report(path) for path in groups[group].values()]

    def get_group_stats(self, benchmark, variable_count):
        """Return summary statistics for a given benchmark and variable count from both run folders."""
        group = (benchmark, variable_count)
        reports = [
            self._load_group_values(groups, benchmark, variable_count) if group in groups else []
            for groups in (self.groups_keys_1, self.groups_keys_2)
        ]

        def summarize(group_reports):
            errors = [report["best_error"] for report in group_reports]
            return {
                "best_error": min(errors, default=None),
                "average_error": fmean(errors) if errors else None,
                "std_dev_error": stdev(errors) if len(errors) > 1 else None,
            }

        return summarize(reports[0]), summarize(reports[1])

    def _get_group_convergence(self, groups, benchmark, variable_count) -> dict[int, float]:
        """Return mean best-so-far error at up to 100 evenly spaced evaluation checkpoints."""
        reports = self._load_group_values(groups, benchmark, variable_count)
        budget = reports[0]["evaluation_budget"]
        if any(report["evaluation_budget"] != budget for report in reports):
            raise ValueError(f"{benchmark}/{variable_count}: seed reports have different evaluation budgets")

        seed_traces = [
            (
                [row["evaluations"] for row in report["generations"]],
                [row["best_so_far_error"] for row in report["generations"]],
            )
            for report in reports
        ]
        first_shared_evaluation = max(evaluations[0] for evaluations, _ in seed_traces)
        checkpoint_count = min(100, budget)
        convergence = {}
        for index in range(1, checkpoint_count + 1):
            checkpoint = index * budget // checkpoint_count
            if checkpoint < first_shared_evaluation:
                continue
            convergence[checkpoint] = fmean(
                errors[bisect_right(evaluations, checkpoint) - 1]
                for evaluations, errors in seed_traces
            )
        return convergence

    def compare_best_errors(self, best_error_1, best_error_2):
        """Compare two best errors and return the winner and the absolute difference."""
        if best_error_1 is None or best_error_2 is None:
            return None, np.nan
        if best_error_1 < best_error_2:
            return self.run_name1, abs(best_error_1 - best_error_2)
        elif best_error_2 < best_error_1:
            return self.run_name2, abs(best_error_1 - best_error_2)
        else:
            return "Tie", 0.0

    def make_solution_quality_table(self) -> pd.DataFrame:
        """Create a table comparing solution quality metrics for each benchmark and variable count."""
        metrics = ()
        rows = []
        for benchmark in self.all_benchmarks:
            for variables in self.all_variable_counts:
                stats_1, stats_2 = self.get_group_stats(benchmark, variables)
                metrics = tuple(stats_1)
                row = [benchmark, variables]
                for stats in (stats_1, stats_2):
                    row.extend(float(value) if value is not None else np.nan for value in stats.values())
                best_1, best_2 = stats_1["best_error"], stats_2["best_error"]
                winner, diff = self.compare_best_errors(best_1, best_2)
                row.extend([winner, diff])
                rows.append(row)
        columns = pd.MultiIndex.from_tuples([
            ("Function", ""),
            ("Variables", ""),
            *((name, metric) for name in (self.run_name1, self.run_name2) for metric in metrics),
            ("Best fitness winner", ""),
            ("Best error difference", ""),
        ])

        table = pd.DataFrame(rows, columns=columns)
        table.to_csv(self.output_parent_folder / "solution_quality.csv", index=False, na_rep="")
        return table

    @staticmethod
    def holm_adjust(p_values: list[float]) -> list[float]:
        """Return Holm-adjusted p-values in the same order as the input."""
        adjusted = [0.0] * len(p_values)
        running_max = 0.0
        # Adjust the smallest p-values first, then store them in their original positions.
        indices = sorted(range(len(p_values)), key=p_values.__getitem__)
        for rank, index in enumerate(indices):
            correction = (len(p_values) - rank) * p_values[index]
            # A later test cannot have a smaller adjusted p-value than an earlier one.
            running_max = max(running_max, min(1.0, correction))
            adjusted[index] = running_max
        return adjusted

    def make_significance_table(self, seed_count=25, *, exclude_groups=()) -> pd.DataFrame:
        """Save paired sign tests with Holm correction across the included groups."""
        columns = [
            "Function", "Variables", "Run 1 wins", "Run 2 wins",
            "Ties", "Median paired difference", "Raw p-value", "Holm-adjusted p-value",
            "Significant winner",
        ]
        rows = []
        excluded = set(exclude_groups)
        shared_groups = (self.groups_keys_1.keys() & self.groups_keys_2.keys()) - excluded
        for benchmark, variables in sorted(shared_groups, key=lambda group: (int(group[0][1:]), group[1])):
            paths_1 = self.groups_keys_1[benchmark, variables]
            paths_2 = self.groups_keys_2[benchmark, variables]
            # Include only complete groups with the same seeds in both folders.
            if len(paths_1) != seed_count or paths_1.keys() != paths_2.keys():
                continue

            differences = []
            for seed in sorted(paths_1):
                first = self._read_report(paths_1[seed])
                second = self._read_report(paths_2[seed])
                for field in ("initial_population", "evaluation_budget", "evaluations", "optimum_fitness", "target_error"):
                    if first[field] != second[field]:
                        raise ValueError(f"{benchmark}/{variables}/seed {seed}: mismatched {field}")
                difference = second["best_error"] - first["best_error"]
                if first["evaluations"] != first["evaluation_budget"] or not isfinite(difference):
                    raise ValueError(f"{benchmark}/{variables}/seed {seed}: incomplete or invalid final error")
                differences.append(difference)

            # Differences are run 2 minus run 1, so a positive value favours run 1.
            wins_1 = sum(value > 0 for value in differences)
            wins_2 = sum(value < 0 for value in differences)
            non_ties = wins_1 + wins_2
            raw_p = 1.0
            if non_ties:
                # Double the smaller binomial tail to count equally extreme wins in either direction.
                tail = sum(comb(non_ties, wins) for wins in range(min(wins_1, wins_2) + 1))
                raw_p = min(1.0, 2 * tail / 2**non_ties)
            rows.append({
                "Function": benchmark,
                "Variables": variables,
                "Run 1 wins": wins_1,
                "Run 2 wins": wins_2,
                "Ties": seed_count - non_ties,
                "Median paired difference": median(differences),
                "Raw p-value": raw_p,
            })

        adjusted_values = self.holm_adjust([row["Raw p-value"] for row in rows])
        for row, adjusted_p in zip(rows, adjusted_values):
            row["Holm-adjusted p-value"] = adjusted_p
            row["Significant winner"] = None
            if adjusted_p <= self.SIGNIFICANCE_LEVEL:
                first_won = row["Run 1 wins"] > row["Run 2 wins"]
                row["Significant winner"] = self.run_name1 if first_won else self.run_name2

        table = pd.DataFrame(rows, columns=columns).rename(columns={
            "Run 1 wins": f"{self.run_name1} wins",
            "Run 2 wins": f"{self.run_name2} wins",
        })
        table.to_csv(self.output_parent_folder / "statistical_significance.csv", index=False, na_rep="")
        return table

    def make_covergence_graph(self):
        """Create one convergence image per benchmark."""
        runs = ((self.run_name1, self.groups_keys_1), (self.run_name2, self.groups_keys_2))
        for benchmark in self.all_benchmarks:
            variable_counts = [
                variables for variables in self.all_variable_counts
                if any((benchmark, variables) in groups for _, groups in runs)
            ]
            figure, axes = plt.subplots(
                1, len(variable_counts), figsize=(5 * len(variable_counts), 5),
                squeeze=False, layout="constrained",
            )
            figure.suptitle(f"Convergence for {benchmark}")

            for axis, variables in zip(axes[0], variable_counts):
                for name, groups in runs:
                    if (benchmark, variables) in groups:
                        convergence = self._get_group_convergence(groups, benchmark, variables)
                        axis.plot(
                            list(convergence), list(convergence.values()),
                            label=name, marker="o", markersize=3,
                        )
                axis.set(
                    title=f"{variables} variables",
                    xlabel="Function evaluations",
                    ylabel="Mean best-so-far error",
                )
                axis.legend()
                axis.grid(True)

            figure.savefig(self.output_parent_folder / f"convergence_{benchmark}.png")
            plt.close(figure)

if __name__ == "__main__":
    run_1 = "reports/final_run_fixed"
    run_2 = "reports/final_run_adaptive"

    rc = RunComparator(run_1, run_2)
    rc.make_solution_quality_table()
    rc.make_significance_table()
    rc.make_covergence_graph()
