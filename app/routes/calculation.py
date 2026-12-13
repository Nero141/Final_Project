from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.core.dependencies import get_current_user

from app.schemas.calculation import (
    CalculationCreate,
    CalculationUpdate,
    CalculationResponse
)

from app.services.calculation import (
    get_calculations,
    get_calculation,
    create_calculation,
    update_calculation,
    delete_calculation
)


router = APIRouter(
    prefix="/calculations",
    tags=["Calculations"]
)


# =========================
# Browse Calculations
# =========================

@router.get("/", response_model=list[CalculationResponse])
def browse(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return get_calculations(db, current_user.id)


# =========================
# Read Calculation
# =========================

@router.get("/{calculation_id}", response_model=CalculationResponse)
def read(
    calculation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    calculation = get_calculation(
        db,
        calculation_id,
        current_user.id
    )

    if calculation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Calculation not found"
        )

    return calculation


# =========================
# Add Calculation
# =========================

@router.post(
    "/",
    response_model=CalculationResponse,
    status_code=status.HTTP_201_CREATED
)
def add(
    calculation_data: CalculationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    try:
        return create_calculation(
            db,
            calculation_data,
            current_user.id
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc)
        ) from exc


# =========================
# Edit Calculation
# =========================

@router.put(
    "/{calculation_id}",
    response_model=CalculationResponse
)
def edit(
    calculation_id: int,
    calculation_data: CalculationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    calculation = get_calculation(
        db,
        calculation_id,
        current_user.id
    )

    if calculation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Calculation not found"
        )

    try:
        return update_calculation(
            db,
            calculation,
            calculation_data
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc)
        ) from exc


# =========================
# Delete Calculation
# =========================

@router.delete(
    "/{calculation_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete(
    calculation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    calculation = get_calculation(
        db,
        calculation_id,
        current_user.id
    )

    if calculation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Calculation not found"
        )

    delete_calculation(db, calculation)