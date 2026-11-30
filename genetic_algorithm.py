import json
import random
import math
from collections.abc import Callable
from pathlib import Path
from statistics import fmean, pstdev


Chromosome = tuple[float, ...]

class GeneticAlgorithm:
    """
    A class to represent a genetic algorithm.
    """

    def __init__(
        self,
        crossover_rate: float,
        mutation_rate: float,
        number_of_offspring: int,
        population_size: int,
        crossover_signal: int,
        chromosome_length: int,
        mutation_step: float,
        evaluation_budget: int,
        seed: int | None = None,
        optimum_fitness: float = 0.0,
        target_error: float = 0.0,
        lower_bound: float | None = -1.0,
        upper_bound: float | None = 1.0,
        objective: Callable[[Chromosome], float] | None = None,
        adaptive_mutation: bool = False,
        initial_range: tuple[float, float] | None = None,
    ):
        if evaluation_budget < population_size:
            raise ValueError("evaluation_budget must cover the initial population")
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.mutation_step = mutation_step
        self.adaptive_mutation = adaptive_mutation
        self.last_improvement_generation = 0
        self.previous_best_fitness = float("inf")
        self.number_of_offspring = number_of_offspring
        self.population_size = population_size
        self.crossover_signal = crossover_signal
        self.chromosome_length = chromosome_length
        self.rng = random.Random(seed)
        self.optimum_fitness = optimum_fitness
        self.target_error = target_error
        self.lower_bound = lower_bound
        self.upper_bound = upper_bound
        self.initial_range = initial_range if initial_range is not None else (lower_bound, upper_bound)
        self.evaluation_budget = evaluation_budget
        self.objective = objective if objective is not None else self._default_sphere_fitness
        self.evaluations = 0
        self.report: dict | None = None
        self.best_chromosome: Chromosome = ()
        self.best_fitness = float("inf")
        self.first_target_evaluation: int | None = None
        self.current_population = []
        self._initialise_population()
        self._fitness = self._evaluate_population(self.current_population)

    def _initialise_population(self):
        """Initialise the population with random individuals."""
        initial_lower, initial_upper = self.initial_range
        for _ in range(self.population_size):
            chromosome = tuple(
                self.rng.uniform(initial_lower, initial_upper)
                for _ in range(self.chromosome_length)
            )
            self.current_population.append(chromosome)

    def _select_parent(self, population):
        """Select a parent from the population using tournament selection."""

        individual1, individual2 = self.rng.sample(population, 2)

        if self._fitness[individual1] <= self._fitness[individual2]:
            return individual1

        return individual2

    def _apply_crossover(self, individual1: Chromosome, individual2: Chromosome) -> list[Chromosome]:
        """Apply crossover or reproduction to two individuals to produce offspring.

        Args:
            individual1 (Chromosome): The first individual.
            individual2 (Chromosome): The second individual.

        Returns:
            list[Chromosome]: A list of the offspring produced by crossover or reproduction.
        """

        # Decide whether crossover occurs
        if self.rng.random() >= self.crossover_rate:
            # The parent tuples are immutable.
            return [individual1, individual2]

        # Use the configured crossover point
        point = self.crossover_signal

        #Create two offspring
        offspring1 = individual1[:point] + individual2[point:]
        offspring2 = individual2[:point] + individual1[point:]

        return [offspring1, offspring2]
    
    def _update_mutation_rate(self, generation: int):

        # Reset stagnation when a better solution is found
        if self.best_fitness < self.previous_best_fitness:
            self.last_improvement_generation = generation
            self.previous_best_fitness = self.best_fitness

        # Generations without improvement
        x = generation - self.last_improvement_generation

        # Adaptive mutation parameters
        k = 0.05 #scaling factor
        min_mutation_rate = 0.01
        max_mutation_rate = 0.20

        # Sigmoid rule
        sigmoid = 1 / (1 + math.exp(-k * x))

        # Normalise sigmoid to [0, 1]
        adaptive_rate = 2 * (sigmoid - 0.5)

        # Scale mutation rate to the defined boundaries
        self.mutation_rate = (
            min_mutation_rate
            + (max_mutation_rate - min_mutation_rate)
            * adaptive_rate
        )

    def _apply_mutation(self, individual: Chromosome) -> Chromosome:
        """Perturb each selected gene by a bounded uniform offset."""
        mutated_individual = []

        for gene in individual:
            if self.rng.random() < self.mutation_rate:
                gene += self.rng.uniform(-self.mutation_step, self.mutation_step)
                if self.lower_bound is not None and self.upper_bound is not None:
                    gene = min(self.upper_bound, max(self.lower_bound, gene))
            mutated_individual.append(gene)

        return tuple(mutated_individual)

    def _check_fitness(self, individual: Chromosome) -> float:
        """Evaluate the individual using the configured objective."""
        return float(self.objective(individual))

    @staticmethod
    def _default_sphere_fitness(individual: Chromosome) -> float:
        """Calculate the sum of squared genes, with a minimum at zero."""
        return sum(gene ** 2 for gene in individual)

    def get_error(self, fitness: float) -> float:
        """Return the difference between a fitness score and the known optimum."""
        return fitness - self.optimum_fitness

    def _evaluate_population(self, population):
        scores = {}
        for individual in population:
            fitness = self._check_fitness(individual)
            self.evaluations += 1
            scores[individual] = fitness
            if fitness < self.best_fitness:
                self.best_chromosome = individual
                self.best_fitness = fitness
            if (
                self.first_target_evaluation is None
                and self.get_error(fitness) <= self.target_error
            ):
                self.first_target_evaluation = self.evaluations
        return scores

    def _generate_new_population(self, population, offspring_count):
        """Perform selection, crossover, and mutation to generate a new population.

        Args:
            population (list[Chromosome]): The current population of individuals.
            offspring_count (int): The number of offspring to generate.

        Returns:
            list[Chromosome]: The new population of individuals after selection, crossover, and mutation.
        """

        working_population = []

        while len(working_population) < offspring_count:
            # Select two parents
            parent1 = self._select_parent(population)
            parent2 = self._select_parent(population)

            # Apply crossover or reproduction
            offsprings = self._apply_crossover(parent1, parent2)

            # Apply mutation to offspring
            for offspring in offsprings[:self.number_of_offspring]:

                mutated_offspring = self._apply_mutation(offspring)

                # Add to the new population
                working_population.append(mutated_offspring)

                # Stop if population is full
                if len(working_population) >= offspring_count:
                    break

        return working_population

    def run_evolution(
        self,
        save_report: bool = False,
        report_path: str | Path = "reports/report.json",
    ) -> str:
        """Use the full budget, store the report, and return its console format."""
        initial_population = self.get_population().copy()
        generations = []
        generation = 0
        while True:
            # Update mutation rate before generating offspring
            if self.adaptive_mutation:
                self._update_mutation_rate(generation)

            # Look up the fitness PER individual (duplicates must be counted to keep stats correct).
            fitness_scores = [self._fitness[individual] for individual in self.current_population]
            generation_best = min(fitness_scores)
            generations.append({
                "generation": generation,
                "evaluations": self.evaluations,
                "best_fitness": generation_best,
                "mean_fitness": fmean(fitness_scores),
                "fitness_std_dev": pstdev(fitness_scores),
                "error": self.get_error(generation_best),
                "best_so_far_fitness": self.best_fitness,
                "best_so_far_error": self.get_error(self.best_fitness),
                "mutation_rate": self.mutation_rate,
                "generations_without_improvement": (generation - self.last_improvement_generation if self.adaptive_mutation else None),
            })

            remaining_budget = self.evaluation_budget - self.evaluations
            if remaining_budget == 0:
                break

            offspring_count = min(self.population_size, remaining_budget)
            offspring = self._generate_new_population(self.current_population, offspring_count)
            scores = self._evaluate_population(offspring)
            # Keep the remaining parents when the budget allows only a partial generation.
            remaining = self.current_population[offspring_count:]
            self.current_population = offspring + remaining
            self._fitness = {individual: self._fitness[individual] for individual in remaining}
            self._fitness.update(scores)
            generation += 1

        report = {
            "adaptive_mutation": self.adaptive_mutation,
            "best_chromosome": self.best_chromosome,
            "best_fitness": self.best_fitness,
            "best_error": self.get_error(self.best_fitness),
            "optimum_fitness": self.optimum_fitness,
            "target_error": self.target_error,
            "evaluation_budget": self.evaluation_budget,
            "evaluations": self.evaluations,
            "first_target_evaluation": self.first_target_evaluation,
            "initial_population": initial_population,
            "final_population": self.get_population().copy(),
            "generations": generations,
        }
        if save_report:
            path = Path(report_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8") as file:
                json.dump(report, file, indent=2)
                file.write("\n")

        return self.format_report(report)

    def format_report(self, report) -> str:
        """Format the stored report for the console."""
        if report is None:
            raise RuntimeError("Run evolution before formatting the report.")

        lines = ["Initial population:"]
        lines.extend(self._format_chromosome(chromosome) for chromosome in report["initial_population"])
        lines.append("")
        for generation in report["generations"]:
            mean = generation.get("mean_fitness")
            std_dev = generation.get("fitness_std_dev")
            mean_text = "N/A" if mean is None else f"{mean:.4e}"
            std_dev_text = "N/A" if std_dev is None else f"{std_dev:.4e}"
            lines.append(
                f"Generation {generation['generation']}: "
                f"Best fitness this generation = {generation['best_fitness']:.4e}, "
                f"error = {generation['error']:.4e}, "
                f"mean fitness = {mean_text}, "
                f"fitness std dev = {std_dev_text}, "
                f"mutation rate = {generation['mutation_rate']:.4f}"
            )

        lines.extend(["", "Best across all evaluations:"])
        lines.append(
            f"{self._format_chromosome(report['best_chromosome'])}  "
            f"fitness = {report['best_fitness']:.4e}, error = {report['best_error']:.4e}"
        )
        lines.append(f"Objective evaluations: {report['evaluations']}")
        first_hit = report["first_target_evaluation"]
        if first_hit is None:
            lines.append("Target error was not reached.")
        else:
            lines.append(f"Target error first reached at evaluation {first_hit}.")

        lines.extend(["", "Final population:"])
        lines.extend(self._format_chromosome(chromosome) for chromosome in report["final_population"])
        return "\n".join(lines)

    @staticmethod
    def _format_chromosome(chromosome: Chromosome) -> str:
        return "(" + ", ".join(f"{gene:.4f}" for gene in chromosome) + ")"

    def get_population(self):
        return self.current_population

    def get_best_individuals(self, population=None) -> dict[Chromosome, float]:
        """Get the best individuals from the population."""

        if population is None:
            scores = self._fitness
        else:
            scores = {
                individual: self._fitness[individual] for individual in population
            }

        best_fitness = min(scores.values())
        return {individual: score for individual, score in scores.items() if score == best_fitness}
