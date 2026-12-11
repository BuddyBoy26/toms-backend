from datetime import date
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models.reminder import Reminder, ReminderTypeEnum
from app.schemas.reminder import ReminderCreate, ReminderUpdate


# ─────────────────────────────────────────────
# Standard CRUD
# ─────────────────────────────────────────────

def get_reminders(db: Session, skip: int = 0, limit: int = 200) -> List[Reminder]:
    """Return all reminders ordered by activation_date ascending."""
    return (
        db.query(Reminder)
        .order_by(Reminder.activation_date.asc(), Reminder.reminder_id.asc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def get_active_reminders(db: Session) -> List[Reminder]:
    """
    Return reminders where:
      • activation_date <= today
      • is_dismissed = False
    Ordered oldest-first.
    """
    today = date.today()
    return (
        db.query(Reminder)
        .filter(
            Reminder.activation_date <= today,
            Reminder.is_dismissed == False,
        )
        .order_by(Reminder.activation_date.asc(), Reminder.reminder_id.asc())
        .all()
    )


def get_reminder(db: Session, reminder_id: int) -> Optional[Reminder]:
    return db.query(Reminder).filter(Reminder.reminder_id == reminder_id).first()


def create_reminder(db: Session, r: ReminderCreate) -> Reminder:
    db_obj = Reminder(**r.dict())
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    return db_obj


def update_reminder(db: Session, reminder_id: int, r: ReminderUpdate) -> Optional[Reminder]:
    obj = get_reminder(db, reminder_id)
    if not obj:
        return None
    for field, value in r.dict(exclude_unset=True).items():
        setattr(obj, field, value)
    db.commit()
    db.refresh(obj)
    return obj


def delete_reminder(db: Session, reminder_id: int) -> Optional[Reminder]:
    obj = get_reminder(db, reminder_id)
    if not obj:
        return None
    db.delete(obj)
    db.commit()
    return obj


# ─────────────────────────────────────────────
# Upsert helper (used by the reminder engine)
# ─────────────────────────────────────────────

def upsert_reminder(
    db: Session,
    reminder_type: ReminderTypeEnum,
    source_table: str,
    source_id: int,
    po_number: str,
    description: str,
    activation_date: Optional[date],
    order_id: Optional[int] = None,
    reopen: bool = False,
) -> Reminder:
    """
    activation_date=None keeps the date the reminder first appeared.
    reopen=True un-dismisses it when its date moves (e.g. a guarantee was extended).
    """
    existing = (
        db.query(Reminder)
        .filter(
            Reminder.reminder_type == reminder_type,
            Reminder.source_table == source_table,
            Reminder.source_id == source_id,
        )
        .first()
    )

    try:
        if existing:
            existing.po_number = po_number
            existing.description = description
            if activation_date:
                if reopen and existing.activation_date != activation_date:
                    existing.is_dismissed = False
                existing.activation_date = activation_date
            existing.order_id = order_id
            db.commit()
            db.refresh(existing)
            return existing

        new_obj = Reminder(
            reminder_type=reminder_type,
            order_id=order_id,
            po_number=po_number,
            description=description,
            activation_date=activation_date or date.today(),
            source_table=source_table,
            source_id=source_id,
        )
        db.add(new_obj)
        db.commit()
        db.refresh(new_obj)
        return new_obj
    except Exception:
        db.rollback()
        raise

def delete_reminders_by_source(
    db: Session,
    reminder_type: ReminderTypeEnum,
    source_table: str,
    source_id: int,
) -> int:
    """Delete a reminder when its condition no longer holds. Returns rows deleted."""
    count = (
        db.query(Reminder)
        .filter(
            Reminder.reminder_type == reminder_type,
            Reminder.source_table == source_table,
            Reminder.source_id == source_id,
        )
        .delete(synchronize_session="fetch")
    )
    db.commit()
    return count


def delete_all_auto_reminders(db: Session) -> int:
    """Wipe all engine-generated reminders so we can rebuild from scratch."""
    count = db.query(Reminder).delete(synchronize_session="fetch")
    db.commit()
    return count