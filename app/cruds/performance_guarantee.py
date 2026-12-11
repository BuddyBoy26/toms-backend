from sqlalchemy.orm import Session
from app.models.performance_guarantee import PerformanceGuarantee
from app.schemas.performance_guarantee import (
    PerformanceGuaranteeCreate,
    PerformanceGuaranteeUpdate,
)
from app.cruds.order_detail import get_order
from app.utils.guarantee_status import default_currency, refresh_statuses, save_guarantee

def get_performance_guarantees(db: Session, skip: int = 0, limit: int | None = None):
    rows = db.query(PerformanceGuarantee).order_by(PerformanceGuarantee.pg_id).offset(skip).limit(limit).all()
    refresh_statuses(db, rows)
    return rows

def get_performance_guarantee(db: Session, pg_id: int):
    return (
        db.query(PerformanceGuarantee)
        .filter(PerformanceGuarantee.pg_id == pg_id)
        .first()
    )

def create_performance_guarantee(
    db: Session,
    in_pg: PerformanceGuaranteeCreate
):
    if not get_order(db, in_pg.order_id):
        return None, "order_not_found"
    data = in_pg.dict()
    data["pg_currency"] = data["pg_currency"] or default_currency(db, in_pg.order_id)
    return save_guarantee(db, PerformanceGuarantee(), data), None

def update_performance_guarantee(
    db: Session,
    pg_id: int,
    in_pg: PerformanceGuaranteeUpdate
):
    obj = get_performance_guarantee(db, pg_id)
    if not obj:
        return None
    return save_guarantee(db, obj, in_pg.dict(exclude_unset=True))

def delete_performance_guarantee(db: Session, pg_id: int):
    obj = get_performance_guarantee(db, pg_id)
    if not obj:
        return None
    db.delete(obj)
    db.commit()
    return obj
