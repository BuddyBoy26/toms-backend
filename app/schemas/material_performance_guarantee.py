# schemas/material_performance_guarantee.py
from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date
from app.models.guarantee_status import GuaranteeStatusEnum
from app.models.order_detail import CurrencyEnum

class MaterialPerformanceGuaranteeBase(BaseModel):
    order_id: int
    mpg_no: Optional[str] = None
    participated: int = Field(default=0)
    mpg_date: Optional[date] = None
    mpg_bank_or_deposit: int = Field(default=0) # 0: Bank, 1: Deposit
    mpg_issuing_bank: Optional[str] = None
    mpg_deposit_receipt_no: Optional[str] = None
    mpg_value: Optional[float] = None
    mpg_currency: Optional[CurrencyEnum] = None
    mpg_expiry_date: Optional[date] = None
    mpg_submitted_date: Optional[date] = None
    mpg_release_date_dewa: Optional[date] = None
    mpg_release_date_bank: Optional[date] = None
    mpg_extension_dates: Optional[List[date]] = None
    remarks: Optional[str] = None
    pending_status: GuaranteeStatusEnum = Field(default=GuaranteeStatusEnum.NOT_ISSUED)

class MaterialPerformanceGuaranteeCreate(MaterialPerformanceGuaranteeBase):
    pass

class MaterialPerformanceGuaranteeUpdate(BaseModel):
    # All fields optional for partial updates
    order_id: Optional[int] = None
    mpg_no: Optional[str] = None
    participated: Optional[int] = None
    mpg_bank_or_deposit: Optional[int] = None
    mpg_issuing_bank: Optional[str] = None
    mpg_deposit_receipt_no: Optional[str] = None
    mpg_value: Optional[float] = None
    mpg_currency: Optional[CurrencyEnum] = None
    mpg_date: Optional[date] = None
    mpg_expiry_date: Optional[date] = None
    mpg_submitted_date: Optional[date] = None
    mpg_release_date_dewa: Optional[date] = None
    mpg_release_date_bank: Optional[date] = None
    mpg_extension_dates: Optional[List[date]] = None
    remarks: Optional[str] = None
    pending_status: Optional[GuaranteeStatusEnum] = None

class MaterialPerformanceGuaranteeRead(MaterialPerformanceGuaranteeBase):
    mpg_id: int

    class Config:
        from_attributes = True