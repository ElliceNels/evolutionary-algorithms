import argparse
import json
from pathlib import Path

from config import Config
from ga_builder import benchmark_set, configure_ga


def load_config(file_path: str | Path) -> Config:
    with open(file_path, "r", encoding="utf-8") as file:
        config_data = json.load(file)

    return Config(**config_data)


def main():
    config: Config = load_config("config.json")
    ga = configure_ga(config, benchmark_name="F1", chromosome_length=10, seed=42)
    print(ga.run_evolution(save_report=True))

if __name__ == "__main__":
    main()
