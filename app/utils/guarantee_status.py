"""Automatic status for TBG / PBG / MPG. Only "Extension Required" is set by hand."""
from datetime import date
from typing import Iterable, Optional

from sqlalchemy.orm import Session

from app.models.counter_guarantee import CounterGuarantee
from app.models.guarantee_status import GuaranteeStatusEnum as S
from app.models.material_performance_guarantee import MaterialPerformanceGuarantee
from app.models.order_detail import OrderDetail
from app.models.performance_guarantee import PerformanceGuarantee
from app.models.tendering_companies import TenderingCompanies

FIELDS = {
    TenderingCompanies: dict(
        type="TBG", status="tbg_status", expiry="tbg_expiry_date", ext="tender_extension_dates",
        dewa="tbg_release_date_dewa", bank="tbg_release_date_bank",
    ),
    PerformanceGuarantee: dict(
        type="PBG", status="pending_status", expiry="pg_expiry_date", ext="pg_extension_dates",
        dewa="pg_release_date_dewa", bank="pg_release_date_bank",
    ),
    MaterialPerformanceGuarantee: dict(
        type="MPG", status="pending_status", expiry="mpg_expiry_date", ext="mpg_extension_dates",
        dewa="mpg_release_date_dewa", bank="mpg_release_date_bank",
    ),
}


def guarantee_no(obj) -> Optional[str]:
    if isinstance(obj, TenderingCompanies):
        return obj.credit_card_payment_ref if obj.tbg_credit_card_option == 1 else obj.tbg_no
    return obj.pg_no if isinstance(obj, PerformanceGuarantee) else obj.mpg_no


def last_extension(obj) -> Optional[date]:
    return max(getattr(obj, FIELDS[type(obj)]["ext"]) or [], default=None)


def effective_expiry(obj) -> Optional[date]:
    dates = [getattr(obj, FIELDS[type(obj)]["expiry"]), last_extension(obj)]
    return max((d for d in dates if d), default=None)


def released_by_hand(obj) -> bool:
    """Old records marked Released without any release date: leave them as they are."""
    f = FIELDS[type(obj)]
    return getattr(obj, f["status"]) == S.RELEASED and not getattr(obj, f["bank"]) and not getattr(obj, f["dewa"])


def compute_status(obj, extension_required: bool, today: Optional[date] = None) -> S:
    f = FIELDS[type(obj)]
    if getattr(obj, f["bank"]):
        return S.RELEASED
    if getattr(obj, f["dewa"]):
        return S.RELEASED_BY_DEWA
    if not (guarantee_no(obj) or "").strip():
        return S.NOT_ISSUED
    if extension_required:
        return S.EXTENSION_REQUIRED
    expiry = effective_expiry(obj)
    if expiry and expiry < (today or date.today()):
        return S.TO_BE_RELEASED
    return S.EXTENDED if last_extension(obj) else S.ISSUED


def save_guarantee(db: Session, obj, changes: dict):
    """Apply changes, recompute the status, and keep the linked CG pointing at this guarantee."""
    f = FIELDS[type(obj)]
    old_no, old_ext, legacy = guarantee_no(obj), last_extension(obj), released_by_hand(obj)
    for k, v in changes.items():
        setattr(obj, k, v)

    new_ext = last_extension(obj)
    just_extended = bool(new_ext and (not old_ext or new_ext > old_ext))
    wants_extension = getattr(obj, f["status"]) == S.EXTENSION_REQUIRED
    status = compute_status(obj, wants_extension and not just_extended)
    if legacy and status not in (S.RELEASED, S.RELEASED_BY_DEWA, S.EXTENSION_REQUIRED):
        status = S.RELEASED
    setattr(obj, f["status"], status)

    new_no = guarantee_no(obj)
    if old_no and new_no and old_no != new_no:
        db.query(CounterGuarantee).filter(
            CounterGuarantee.guarantee_type == f["type"],
            CounterGuarantee.guarantee_ref_number == old_no,
        ).update({"guarantee_ref_number": new_no}, synchronize_session=False)

    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def refresh_statuses(db: Session, objs: Iterable) -> None:
    """Expiry passes without anyone saving, so bring stored statuses up to date on read."""
    changed = False
    for obj in objs:
        if released_by_hand(obj):
            continue
        key = FIELDS[type(obj)]["status"]
        current = getattr(obj, key)
        status = compute_status(obj, current == S.EXTENSION_REQUIRED)
        if status != current:
            setattr(obj, key, status)
            changed = True
    if changed:
        db.commit()


def default_currency(db: Session, order_id: int):
    """Tendering currency of the company that won this PO, else the PO currency."""
    order = db.get(OrderDetail, order_id)
    if not order:
        return None
    tc = db.query(TenderingCompanies).filter(
        TenderingCompanies.tender_id == order.tender_id,
        TenderingCompanies.company_id == order.company_id,
    ).first()
    return (tc.tendering_currency if tc else order.currency).value
