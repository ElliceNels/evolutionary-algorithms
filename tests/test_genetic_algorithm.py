"""Unit tests for GeneticAlgorithm operators and run loop."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from genetic_algorithm import GeneticAlgorithm

DEFAULT_CROSSOVER_RATE = 0.8
DEFAULT_MUTATION_RATE = 0.2
DEFAULT_POPULATION_SIZE = 4
DEFAULT_CROSSOVER_POINT = 2
DEFAULT_CHROMOSOME_LENGTH = 4
DEFAULT_MUTATION_STEP = 0.1
DEFAULT_EVALUATION_BUDGET = 12
DEFAULT_SEED = 7
DEFAULT_LOWER_BOUND = -1.0
DEFAULT_UPPER_BOUND = 1.0


def make_ga(**overrides) -> GeneticAlgorithm:
    defaults = {
        "crossover_rate": DEFAULT_CROSSOVER_RATE,
        "mutation_rate": DEFAULT_MUTATION_RATE,
        "population_size": DEFAULT_POPULATION_SIZE,
        "crossover_signal": DEFAULT_CROSSOVER_POINT,
        "chromosome_length": DEFAULT_CHROMOSOME_LENGTH,
        "mutation_step": DEFAULT_MUTATION_STEP,
        "evaluation_budget": DEFAULT_EVALUATION_BUDGET,
        "seed": DEFAULT_SEED,
        "lower_bound": DEFAULT_LOWER_BOUND,
        "upper_bound": DEFAULT_UPPER_BOUND,
    }
    defaults.update(overrides)
    return GeneticAlgorithm(**defaults)


def build_uniform_chromosome(value: float, count: int = DEFAULT_CHROMOSOME_LENGTH) -> tuple[float, ...]:
    return tuple(value for _ in range(count))


def test_evaluation_budget_must_cover_initial_population():
    population_size = 10
    evaluation_budget = population_size - 1
    with pytest.raises(ValueError, match="evaluation_budget must cover"):
        make_ga(population_size=population_size, evaluation_budget=evaluation_budget)


def test_default_sphere_fitness_and_error():
    gene_x = 3.0
    gene_y = 4.0
    optimum = 10.0
    candidate_fitness = 12.5
    assert GeneticAlgorithm._default_sphere_fitness((gene_x, gene_y)) == gene_x**2 + gene_y**2
    ga = make_ga(optimum_fitness=optimum)
    assert ga.get_error(candidate_fitness) == pytest.approx(candidate_fitness - optimum)


def test_same_seed_gives_same_initial_population():
    kwargs = dict(population_size=6, chromosome_length=3, evaluation_budget=20, seed=99)
    first = make_ga(**kwargs).get_population()
    second = make_ga(**kwargs).get_population()
    assert first == second


def test_tournament_selection_picks_fitter_parent():
    fitness_better = 1.0
    fitness_worse = 100.0
    better = (0.0, 0.0)
    worse = (5.0, 5.0)

    ga = make_ga(evaluation_budget=20)
    ga.current_population = [better, worse]
    ga._fitness = {better: fitness_better, worse: fitness_worse}
    ga.rng.sample = lambda population, count: (worse, better)
    assert ga._select_parent(ga.current_population) == better


def test_crossover_splits_at_configured_point():
    crossover_point = DEFAULT_CROSSOVER_POINT
    parent_low = 1.0
    parent_high = 2.0

    ga = make_ga(crossover_signal=crossover_point, crossover_rate=1.0)
    ga.rng.random = lambda: 0.0
    parent_a = build_uniform_chromosome(parent_low)
    parent_b = build_uniform_chromosome(parent_high)
    offspring = ga._apply_crossover(parent_a, parent_b)
    assert offspring[0] == (parent_low, parent_low, parent_high, parent_high)
    assert offspring[1] == (parent_high, parent_high, parent_low, parent_low)


def test_crossover_skipped_when_random_draw_above_rate():
    parent_low = 1.0
    parent_high = 2.0

    ga = make_ga(crossover_rate=0.0)
    ga.rng.random = lambda: 1.0
    parent_a = build_uniform_chromosome(parent_low)
    parent_b = build_uniform_chromosome(parent_high)
    assert ga._apply_crossover(parent_a, parent_b) == [parent_a, parent_b]


def test_mutation_clips_genes_to_bounds():
    mutation_step = 5.0
    clipped_bound = DEFAULT_UPPER_BOUND

    ga = make_ga(mutation_rate=1.0, mutation_step=mutation_step)
    ga.rng.random = lambda: 0.0
    ga.rng.uniform = lambda low, high: high
    assert ga._apply_mutation((0.0, 0.0)) == (clipped_bound, clipped_bound)


def test_mutation_without_bounds_does_not_clip():
    mutation_delta = 0.5
    init_lower = 0.0
    init_upper = 1.0

    ga = make_ga(
        mutation_rate=1.0,
        mutation_step=mutation_delta,
        lower_bound=None,
        upper_bound=None,
        initial_range=(init_lower, init_upper),
    )
    ga.rng.random = lambda: 0.0
    ga.rng.uniform = lambda low, high: mutation_delta
    assert ga._apply_mutation((0.0,)) == (mutation_delta,)


def test_adaptive_mutation_starts_at_initial_rate():
    initial_rate = DEFAULT_MUTATION_RATE

    ga = make_ga(adaptive_mutation=True, mutation_rate=initial_rate, evaluation_budget=20)
    ga.best_fitness = 5.0
    ga.previous_best_fitness = float("inf")
    ga._update_mutation_rate(generation=0)
    assert ga.mutation_rate == pytest.approx(initial_rate)


def test_adaptive_mutation_rises_after_stagnation():
    stagnant_fitness = 3.0
    stagnation_generation = 400
    elevated_rate_floor = 0.5

    ga = make_ga(adaptive_mutation=True, mutation_rate=DEFAULT_MUTATION_RATE, evaluation_budget=20)
    ga.best_fitness = stagnant_fitness
    ga.previous_best_fitness = stagnant_fitness
    ga.last_improvement_generation = 0
    ga._update_mutation_rate(generation=stagnation_generation)
    assert ga.mutation_rate > elevated_rate_floor


def test_adaptive_mutation_resets_stagnation_on_improvement():
    previous_best = 10.0
    improved_best = 5.0
    improvement_generation = 50
    initial_rate = DEFAULT_MUTATION_RATE

    ga = make_ga(adaptive_mutation=True, mutation_rate=initial_rate, evaluation_budget=20)
    ga.last_improvement_generation = 0
    ga.previous_best_fitness = previous_best
    ga.best_fitness = improved_best
    ga._update_mutation_rate(generation=improvement_generation)
    assert ga.last_improvement_generation == improvement_generation
    assert ga.mutation_rate == pytest.approx(initial_rate)


def test_run_evolution_spends_full_evaluation_budget():
    population_size = 5
    evaluation_budget = 15
    seed = 0

    ga = make_ga(population_size=population_size, evaluation_budget=evaluation_budget, seed=seed)
    ga.run_evolution()
    assert ga.evaluations == ga.evaluation_budget == evaluation_budget


def test_first_successful_target_error_recorded():
    degenerate_bound = 0.0
    first_evaluation = 1

    ga = make_ga(
        population_size=2,
        chromosome_length=1,
        evaluation_budget=10,
        seed=1,
        target_error=100.0,
        initial_range=(degenerate_bound, degenerate_bound),
        lower_bound=degenerate_bound,
        upper_bound=degenerate_bound,
    )
    ga.run_evolution()
    assert ga.first_target_evaluation == first_evaluation


def test_save_report_writes_expected_fields(tmp_path: Path):
    evaluation_budget = 9

    report_path = tmp_path / "report.json"
    ga = make_ga(population_size=3, evaluation_budget=evaluation_budget, seed=2)
    ga.run_evolution(save_report=True, report_path=report_path)
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["evaluations"] == report["evaluation_budget"] == evaluation_budget
    assert "generations" in report and report["generations"]


def test_format_report_requires_report_dict():
    ga = make_ga(evaluation_budget=10)
    with pytest.raises(RuntimeError):
        ga.format_report(None)