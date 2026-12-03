from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import get_current_user
from app.calculation_factory import CalculationFactory
from app.database import get_db
from app.models import Calculation, User
from app.schemas import CalculationCreate, CalculationRead, CalculationStats
from app.statistics import summarize

router = APIRouter(prefix="/calculations", tags=["calculations"])


def get_owned_calculation(calc_id: int, db: Session, user: User) -> Calculation:
    """Return the calculation only if the logged-in user owns it. Otherwise raise 404, so other users' records stay hidden."""
    calc = (
        db.query(Calculation)
        .filter(Calculation.id == calc_id, Calculation.user_id == user.id)
        .first()
    )
    if calc is None:
        raise HTTPException(status_code=404, detail="Calculation not found")
    return calc


@router.get("", response_model=list[CalculationRead])
def browse_calculations(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    return (
        db.query(Calculation)
        .filter(Calculation.user_id == user.id)
        .order_by(Calculation.id)
        .all()
    )


@router.get("/stats", response_model=CalculationStats)
def calculation_stats(
    db: Session = Depends(get_db), user: User = Depends(get_current_user)
):
    """Totals and averages for the signed-in user. Declared before /{calc_id} so "stats" is not read as an ID."""
    calcs = db.query(Calculation).filter(Calculation.user_id == user.id).all()
    return summarize(calcs)


@router.get("/{calc_id}", response_model=CalculationRead)
def read_calculation(
    calc_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return get_owned_calculation(calc_id, db, user)


@router.post("", response_model=CalculationRead, status_code=status.HTTP_201_CREATED)
def add_calculation(
    payload: CalculationCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = CalculationFactory.compute(payload.type, payload.a, payload.b)
    calc = Calculation(
        a=payload.a, b=payload.b, type=payload.type, result=result, user_id=user.id
    )
    db.add(calc)
    db.commit()
    db.refresh(calc)
    return calc


@router.put("/{calc_id}", response_model=CalculationRead)
def edit_calculation(
    calc_id: int,
    payload: CalculationCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    calc = get_owned_calculation(calc_id, db, user)
    calc.a = payload.a
    calc.b = payload.b
    calc.type = payload.type
    calc.result = CalculationFactory.compute(payload.type, payload.a, payload.b)
    db.commit()
    db.refresh(calc)
    return calc


@router.delete("/{calc_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_calculation(
    calc_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    calc = get_owned_calculation(calc_id, db, user)
    db.delete(calc)
    db.commit()
    return None
