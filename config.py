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
    crossover_signal: int = Field(gt=0)
    optimum_fitness: float = Field(default=0.0, allow_inf_nan=False)
    target_error: float = Field(ge=0.0, allow_inf_nan=False)
    evaluations_per_variable: int = Field(gt=0)
