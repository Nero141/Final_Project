from datetime import datetime
from enum import Enum

from pydantic import BaseModel, ConfigDict, FiniteFloat


class OperationType(str, Enum):
    ADD = "add"
    SUBTRACT = "subtract"
    MULTIPLY = "multiply"
    DIVIDE = "divide"


class CalculationCreate(BaseModel):
    operation: OperationType
    operand_a: FiniteFloat
    operand_b: FiniteFloat


class CalculationUpdate(BaseModel):
    operation: OperationType
    operand_a: FiniteFloat
    operand_b: FiniteFloat


class CalculationResponse(BaseModel):
    id: int
    user_id: int
    operation: OperationType
    operand_a: float
    operand_b: float
    result: float
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)