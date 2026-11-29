from typing import Literal

from pydantic import BaseModel, Field, model_validator


class Config(BaseModel):
    """Configuration for the genetic algorithm.

    Args:
        BaseModel (Pydantic BaseModel): The base class for the configuration model.
    """
    crossover_rate: float = Field(ge=0.0, le=1.0)
    mutation_rate: float = Field(ge=0.0, le=1.0)
    adaptive_mutation: bool = False
    mutation_step: float = Field(ge=0.0, allow_inf_nan=False)
    population_size: int = Field(ge=2)
    number_of_offspring: int = Field(gt=0)
    benchmark: Literal["F1", "F2", "F3", "F4", "F5", "F6", "F7", "F8", "F9", "F10", "F11", "F12", "F13", "F14", "F15", "F16", "F17", "F18", "F19", "F20", "F21", "F22", "F23", "F24", "F25"]
    chromosome_length: int = Field(gt=0)
    crossover_signal: int = Field(gt=0)
    seed: int
    optimum_fitness: float = Field(default=0.0, allow_inf_nan=False)
    target_error: float = Field(ge=0.0, allow_inf_nan=False)
    evaluation_budget: int = Field(
        default_factory=lambda data: 10_000 * data["chromosome_length"],
        gt=0,
    )

    @model_validator(mode="after")
    def validate_ga_settings(self) -> "Config":
        if self.number_of_offspring > self.population_size:
            raise ValueError("number_of_offspring must not exceed population_size")
        if self.crossover_signal >= self.chromosome_length:
            raise ValueError("crossover_signal must be less than chromosome_length")
        if self.benchmark == "F1" and not 2 <= self.chromosome_length <= 100:
            raise ValueError("CEC 2005 F1 requires between 2 and 100 dimensions")
        if self.evaluation_budget < self.population_size:
            raise ValueError("evaluation_budget must cover the initial population")
        return self
