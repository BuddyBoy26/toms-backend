# schemas/counter_guarantee.py
from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date
from enum import Enum
from app.models.guarantee_status import GuaranteeStatusEnum

class GuaranteeTypeEnum(str, Enum):
    TBG = "TBG"
    PBG = "PBG"
    MPG = "MPG"

class CounterGuaranteeBase(BaseModel):
    guarantee_type: GuaranteeTypeEnum
    guarantee_ref_number: str
    cg_no: Optional[str] = None
    cg_date: Optional[date] = None
    issuing_bank: Optional[str] = None
    expiry_date: Optional[date] = None
    remarks: Optional[str] = None
    pending_status: GuaranteeStatusEnum = Field(default=GuaranteeStatusEnum.NOT_ISSUED)

class CounterGuaranteeCreate(CounterGuaranteeBase):
    pass

class CounterGuaranteeUpdate(BaseModel):
    # All fields optional for partial updates
    guarantee_type: Optional[GuaranteeTypeEnum] = None
    guarantee_ref_number: Optional[str] = None
    cg_no: Optional[str] = None
    cg_date: Optional[date] = None
    issuing_bank: Optional[str] = None
    expiry_date: Optional[date] = None
    remarks: Optional[str] = None
    pending_status: Optional[GuaranteeStatusEnum] = None

class CounterGuaranteeRead(CounterGuaranteeBase):
    cg_id: int

    class Config:
        from_attributes = True