from sqlalchemy.orm import Session
from app.models.material_performance_guarantee import MaterialPerformanceGuarantee
from app.schemas.material_performance_guarantee import (
    MaterialPerformanceGuaranteeCreate,
    MaterialPerformanceGuaranteeUpdate,
)
from app.cruds.order_detail import get_order
from app.utils.guarantee_status import default_currency, refresh_statuses, save_guarantee

def get_material_performance_guarantees(db: Session, skip: int = 0, limit: int | None = None):
    rows = db.query(MaterialPerformanceGuarantee).order_by(MaterialPerformanceGuarantee.mpg_id).offset(skip).limit(limit).all()
    refresh_statuses(db, rows)
    return rows

def get_material_performance_guarantee(db: Session, mpg_id: int):
    return (
        db.query(MaterialPerformanceGuarantee)
        .filter(MaterialPerformanceGuarantee.mpg_id == mpg_id)
        .first()
    )

def create_material_performance_guarantee(db: Session, in_mpg: MaterialPerformanceGuaranteeCreate):
    if not get_order(db, in_mpg.order_id):
        return None, "order_not_found"
    data = in_mpg.dict()
    data["mpg_currency"] = data["mpg_currency"] or default_currency(db, in_mpg.order_id)
    return save_guarantee(db, MaterialPerformanceGuarantee(), data), None

def update_material_performance_guarantee(db: Session, mpg_id: int, in_mpg: MaterialPerformanceGuaranteeUpdate):
    obj = get_material_performance_guarantee(db, mpg_id)
    if not obj:
        return None
    return save_guarantee(db, obj, in_mpg.dict(exclude_unset=True))

def delete_material_performance_guarantee(db: Session, mpg_id: int):
    obj = get_material_performance_guarantee(db, mpg_id)
    if not obj:
        return None
    db.delete(obj)
    db.commit()
    return obj
