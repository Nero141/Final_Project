from datetime import datetime
from enum import Enum

from pydantic import (
    BaseModel,
    ConfigDict,
    FiniteFloat,
    Field
)


class OperationType(str, Enum):
    ADD = "add"
    SUBTRACT = "subtract"
    MULTIPLY = "multiply"
    DIVIDE = "divide"


class CalculationCreate(BaseModel):
    operation: OperationType
    inputs: list[FiniteFloat] = Field(min_length=2)


class CalculationUpdate(BaseModel):
    operation: OperationType
    inputs: list[FiniteFloat] = Field(min_length=2)


class CalculationResponse(BaseModel):
    id: int
    user_id: int
    operation: OperationType
    inputs: list[float]
    result: float
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)