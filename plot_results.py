"""Compare two different GA run folders."""

import json
from bisect import bisect_right
from collections import defaultdict
from pathlib import Path
from statistics import fmean, stdev
import matplotlib.pyplot as plt

import numpy as np
import pandas as pd

class RunComparator:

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

    def _load_group_values(self, groups, benchmark, variable_count):
        """Load all reports for a given benchmark and variable count."""
        group = (benchmark, variable_count)
        if group not in groups:
            raise ValueError(f"No reports found for {benchmark} with {variable_count} genes")

        reports = []
        for seed, path in groups[group].items():
            with open(path, "r", encoding="utf-8") as file:
                report = json.load(file)
                reports.append(report)
        return reports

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
    rc.make_covergence_graph()
