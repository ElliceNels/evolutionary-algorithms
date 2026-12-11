import json
from csv import DictReader, Error as CSVError
from pathlib import Path
from secrets import token_hex
from config import Config

from genetic_algorithm_builder import GABuilder as gab

class SetRunner:

    SEEDS_FILE = Path(__file__).resolve().parent / "seeds" / "seeds.csv"
    CHROMOSOME_LENGTHS = [10, 30, 50]

    def __init__(self):
        self.config = SetRunner._load_config("config.json")

    def run_set(self, benchmark: str, save_report: bool = False, run_name: str = "") -> None:

        seeds = SetRunner._load_seeds(SetRunner.SEEDS_FILE)

        for chromosome_length in SetRunner.CHROMOSOME_LENGTHS:
            for index, seed in enumerate(seeds, start=1):

                print(f"{benchmark}, {chromosome_length} genes: run {index}/{len(seeds)} (seed {seed})", flush=True)
                ga = gab.configure_ga(self.config, benchmark, chromosome_length, seed)
                report_path = SetRunner._generate_report_name(run_name, benchmark, seed, chromosome_length)
                print(ga.run_evolution(save_report=save_report, report_path=report_path))

    def run_all_sets(self, save_report: bool = False) -> None:
        run_name = token_hex(2)

               
        for benchmark in gab.BENCHMARK_SET:
            self.run_set(benchmark, save_report, run_name=run_name)

    def _is_report_complete(
        self,
        report_path: str,
        chromosome_length: int,
    ) -> bool:

        path = Path(report_path)

        if not path.is_file():
            return False

        try:
            with path.open(encoding="utf-8") as file:
                report = json.load(file)

            expected_budget = (
                self.config.evaluations_per_variable
                * chromosome_length
            )

            return (
                report["evaluations"] == expected_budget
                and report["evaluation_budget"] == expected_budget
                and report["adaptive_mutation"]
                == self.config.adaptive_mutation
                and report["target_error"] == self.config.target_error
                and report["generations"][-1]["evaluations"]
                == expected_budget
                and len(report["best_chromosome"])
                == chromosome_length
                and "best_error" in report
            )

        except (
            OSError,
            ValueError,
            KeyError,
            TypeError,
            IndexError,
        ):
            return False

    @staticmethod
    def _load_seeds(path: Path) -> list[int]:

        try:
            with path.open(encoding="utf-8-sig", newline="") as file:
                rows = DictReader(file)
                if rows.fieldnames != ["seed"]:
                    raise ValueError("Expected a single 'seed' column")
                seeds = [int(row["seed"]) for row in rows]
        except OSError as exc:
            raise OSError(f"Could not read seed file {path}: {exc}") from exc
        except (CSVError, TypeError, ValueError) as exc:
            raise ValueError(f"Invalid seed file {path}: {exc}") from exc

        if not seeds or len(seeds) != len(set(seeds)):
            raise ValueError(f"{path} must contain a nonempty list of distinct seeds")
        return seeds   


    @staticmethod
    def _load_config(file_path: str) -> Config:

        try:
            with open(file_path, encoding="utf-8") as file:
                config_data = json.load(file)
        except OSError as exc:
            raise OSError(f"Could not read config file {file_path}: {exc}") from exc
        except ValueError as exc:
            raise ValueError(f"Invalid config file {file_path}: {exc}") from exc

        if not isinstance(config_data, dict):
            raise ValueError(f"Config file {file_path} must contain a JSON object")

        return Config(**config_data)

    @staticmethod
    def _generate_report_name(run_name: str, benchmark: str, seed: int, chromosome_length: int) -> str:
        return f"reports/run_{run_name}/{benchmark}/{chromosome_length}_genes/seed_{seed}.json"
