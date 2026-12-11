from sqlalchemy.orm import Session
from typing import List
from app.models.counter_guarantee import CounterGuarantee, GuaranteeTypeEnum
from app.models.guarantee_status import GuaranteeStatusEnum
from app.schemas.counter_guarantee import (
    CounterGuaranteeCreate,
    CounterGuaranteeUpdate,
)

def save_counter_guarantee(db: Session, obj: CounterGuarantee, changes: dict):
    for k, v in changes.items():
        setattr(obj, k, v)
    obj.cg_no = (obj.cg_no or "").strip() or None
    if obj.cg_no and obj.cg_no == obj.guarantee_ref_number:
        db.rollback()
        raise ValueError("CG number must be different from the TBG / PBG / MPG number")
    if obj.cg_no and obj.pending_status in (None, GuaranteeStatusEnum.NOT_ISSUED):
        obj.pending_status = GuaranteeStatusEnum.ISSUED
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

def get_counter_guarantees(db: Session, skip: int = 0, limit: int | None = None):
    return db.query(CounterGuarantee).offset(skip).limit(limit).all()

def get_counter_guarantee(db: Session, cg_id: int):
    return (
        db.query(CounterGuarantee)
        .filter(CounterGuarantee.cg_id == cg_id)
        .first()
    )

def create_counter_guarantee(db: Session, in_cg: CounterGuaranteeCreate):
    return save_counter_guarantee(db, CounterGuarantee(), in_cg.dict())

def update_counter_guarantee(db: Session, cg_id: int, in_cg: CounterGuaranteeUpdate):
    obj = get_counter_guarantee(db, cg_id)
    if not obj:
        return None
    return save_counter_guarantee(db, obj, in_cg.dict(exclude_unset=True))

def delete_counter_guarantee(db: Session, cg_id: int):
    obj = get_counter_guarantee(db, cg_id)
    if not obj:
        return None
    db.delete(obj)
    db.commit()
    return obj

def list_ref_numbers_by_type(db: Session, guarantee_type: GuaranteeTypeEnum) -> List[str]:
    """
    Return all guarantee_ref_number values for a given type.
    """
    rows = (
        db.query(CounterGuarantee.guarantee_ref_number)
          .filter(CounterGuarantee.guarantee_type == guarantee_type)
          .order_by(CounterGuarantee.guarantee_ref_number)
          .all()
    )
    # unpack list of 1-tuples to list of strings
    return [r[0] for r in rows]
