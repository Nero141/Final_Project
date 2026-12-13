import math
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.calculation import Calculation
from app.schemas.calculation import (
    OperationType,
    CalculationCreate,
    CalculationUpdate
)



def calculate(operation: OperationType, inputs: list[float]) -> float:

    if len(inputs) < 2:
        raise ValueError("At least two numbers are required")

    if not all(math.isfinite(number) for number in inputs):
        raise ValueError("All inputs must be finite numbers")

    if operation == OperationType.ADD:

        result = sum(inputs)

    elif operation == OperationType.SUBTRACT:

        result = inputs[0]

        for number in inputs[1:]:
            result -= number

    elif operation == OperationType.MULTIPLY:

        result = math.prod(inputs)

    elif operation == OperationType.DIVIDE:

        result = inputs[0]

        for number in inputs[1:]:

            if number == 0:
                raise ValueError("Cannot divide by zero")

            result /= number

    else:
        raise ValueError("Unsupported operation")

    if not math.isfinite(result):
        raise ValueError("Calculation result must be finite")

    return result

def get_calculations(db: Session, user_id: int):

    statement = (
        select(Calculation)
        .where(Calculation.user_id == user_id)
        .order_by(Calculation.created_at.desc())
    )

    return db.scalars(statement).all()

def get_calculation(
    db: Session,
    calculation_id: int,
    user_id: int
):

    statement = select(Calculation).where(
        Calculation.id == calculation_id,
        Calculation.user_id == user_id
    )

    return db.scalar(statement)

def create_calculation(
    db: Session,
    calculation_data: CalculationCreate,
    user_id: int
):

    result = calculate(
        calculation_data.operation,
        calculation_data.inputs
    )

    calculation = Calculation(
        user_id=user_id,
        operation=calculation_data.operation.value,
        inputs=calculation_data.inputs,
        result=result
    )

    db.add(calculation)
    db.commit()
    db.refresh(calculation)

    return calculation

def update_calculation(
    db: Session,
    calculation: Calculation,
    calculation_data: CalculationUpdate
):

    result = calculate(
        calculation_data.operation,
        calculation_data.inputs
    )

    calculation.operation = calculation_data.operation.value
    calculation.inputs = calculation_data.inputs
    calculation.result = result

    db.commit()
    db.refresh(calculation)

    return calculation

def delete_calculation(
    db: Session,
    calculation: Calculation
):

    db.delete(calculation)
    db.commit()