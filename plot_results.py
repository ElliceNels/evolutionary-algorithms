"""Compare two different GA run folders."""

import json
from collections import defaultdict
from pathlib import Path
from statistics import fmean, stdev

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
                rows.append(row)
        columns = pd.MultiIndex.from_tuples([
            ("Function", ""),
            ("Variables", ""),
            *((name, metric) for name in (self.run_name1, self.run_name2) for metric in metrics),
        ])

        table = pd.DataFrame(rows, columns=columns)
        table.to_csv("solution_quality.csv", index=False, na_rep="")
        return table

if __name__ == "__main__":
    run_1 = "reports/run_fbab"
    run_2 = "reports/run_cabf"

    rc = RunComparator(run_1, run_2)
    print(rc.make_solution_quality_table())
