from collections import Counter
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.calculation import Calculation
from app.schemas.calculation import (
    CalculationCreate,
    CalculationUpdate,
    CalculationRead,
    CalculationSummary,
)
from app.security import get_current_user

router = APIRouter(prefix="/calculations", tags=["Calculations"])


@router.get("/summary", response_model=CalculationSummary)
def get_calculation_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    calcs = (
        db.query(Calculation)
        .filter(Calculation.user_id == current_user.id)
        .all()
    )
    total = len(calcs)
    if total == 0:
        return CalculationSummary(
            total_calculations=0,
            average_operand=0.0,
            average_result=0.0,
            highest_result=None,
            most_used_operation=None,
            operation_counts={},
        )

    all_operands = [num for c in calcs for num in c.inputs]
    avg_operand = round(sum(all_operands) / len(all_operands), 4) if all_operands else 0.0
    results = [c.result for c in calcs]
    avg_result = round(sum(results) / total, 4)
    highest_res = max(results)
    counts = dict(Counter(c.type for c in calcs))
    most_used = max(counts.items(), key=lambda item: item[1])[0]

    return CalculationSummary(
        total_calculations=total,
        average_operand=avg_operand,
        average_result=avg_result,
        highest_result=highest_res,
        most_used_operation=most_used,
        operation_counts=counts,
    )


@router.get("", response_model=list[CalculationRead])
def browse_calculations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return (
        db.query(Calculation)
        .filter(Calculation.user_id == current_user.id)
        .order_by(Calculation.created_at.desc())
        .all()
    )


@router.post("", response_model=CalculationRead, status_code=status.HTTP_201_CREATED)
def add_calculation(
    calc_in: CalculationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        calc = Calculation.create(calc_in.type.value, calc_in.inputs, current_user.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    db.add(calc)
    db.commit()
    db.refresh(calc)
    return calc


@router.get("/{calc_id}", response_model=CalculationRead)
def read_calculation(
    calc_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    calc = (
        db.query(Calculation)
        .filter(Calculation.id == calc_id, Calculation.user_id == current_user.id)
        .first()
    )
    if not calc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Calculation not found")
    return calc


@router.put("/{calc_id}", response_model=CalculationRead)
def edit_calculation(
    calc_id: str,
    calc_in: CalculationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing = (
        db.query(Calculation)
        .filter(Calculation.id == calc_id, Calculation.user_id == current_user.id)
        .first()
    )
    if not existing:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Calculation not found")

    try:
        rebuilt = Calculation.create(calc_in.type.value, calc_in.inputs, current_user.id)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))

    created_ts = existing.created_at
    db.delete(existing)
    db.flush()

    rebuilt.id = calc_id
    rebuilt.created_at = created_ts
    db.add(rebuilt)
    db.commit()
    db.expire_all()

    updated = db.query(Calculation).filter(Calculation.id == calc_id).first()
    return updated


@router.delete("/{calc_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_calculation(
    calc_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    calc = (
        db.query(Calculation)
        .filter(Calculation.id == calc_id, Calculation.user_id == current_user.id)
        .first()
    )
    if not calc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Calculation not found")
    db.delete(calc)
    db.commit()
    return None
