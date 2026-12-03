from math import isfinite

import opfunu.cec_based.cec2005 as cec
from numpy import asarray
from config import Config
from genetic_algorithm import GeneticAlgorithm

class GABuilder:
    BENCHMARK_SET = {
        "F1": cec.F12005,
        "F2": cec.F22005,
        "F3": cec.F32005,
        "F4": cec.F42005,
        "F5": cec.F52005,
        "F6": cec.F62005,
        "F7": cec.F72005,
        "F8": cec.F82005,
        "F9": cec.F92005,
        "F10": cec.F102005,
        "F11": cec.F112005,
        "F12": cec.F122005,
        "F13": cec.F132005,
        "F14": cec.F142005,
        "F15": cec.F152005,
        "F16": cec.F162005,
        "F17": cec.F172005,
        "F18": cec.F182005,
        "F19": cec.F192005,
        "F20": cec.F202005,
        "F21": cec.F212005,
        "F22": cec.F222005,
        "F23": cec.F232005,
        "F24": cec.F242005,
        "F25": cec.F252005
    }

    @staticmethod
    def configure_ga(config: Config, benchmark_name: str, chromosome_length: int, seed: int) -> GeneticAlgorithm:
        if benchmark_name not in GABuilder.BENCHMARK_SET:
            raise ValueError(f"Unknown benchmark: {benchmark_name}")
        if config.crossover_signal >= chromosome_length:
            raise ValueError("crossover_signal must be less than chromosome_length")

        benchmark: cec.CecBenchmark = GABuilder.BENCHMARK_SET[benchmark_name](ndim=chromosome_length)
        initial_lower, initial_upper = float(benchmark.lb[0]), float(benchmark.ub[0])
        if not (isfinite(initial_lower) and isfinite(initial_upper) and initial_lower < initial_upper):
            raise ValueError(f"{benchmark_name} must provide a finite, ordered initial range")

        initial_range = (initial_lower, initial_upper)
        # CEC 2005 specifies initialisation ranges but no search bounds for F7 and F25.
        lower_bound, upper_bound = (None, None) if benchmark_name in ["F7", "F25"] else initial_range

        def objective(chromosome):
            return benchmark.evaluate(asarray(chromosome))

        return GeneticAlgorithm(
            config.crossover_rate,
            config.mutation_rate,
            config.number_of_offspring,
            config.population_size,
            config.crossover_signal,
            chromosome_length,
            mutation_step=config.mutation_step,
            seed=seed,
            optimum_fitness=float(benchmark.f_global),
            target_error=config.target_error,
            lower_bound=lower_bound,
            upper_bound=upper_bound,
            initial_range=initial_range,
            objective=objective,
            evaluation_budget=config.evaluations_per_variable * chromosome_length,
            adaptive_mutation=config.adaptive_mutation,
        )
