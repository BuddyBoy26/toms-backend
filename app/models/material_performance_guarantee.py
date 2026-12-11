from sqlalchemy import (
    Column, Integer, String, Date, Numeric, Text,
    ForeignKey, ARRAY, Enum
)
from sqlalchemy.orm import relationship
from ..database import Base
from .guarantee_status import GuaranteeStatusEnum
from .order_detail import CurrencyEnum

class MaterialPerformanceGuarantee(Base):
    __tablename__ = "material_performance_guarantees"

    mpg_id                   = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_id                 = Column(
        Integer,
        ForeignKey("order_details.order_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    mpg_no                   = Column(String(100), nullable=True, index=True)
    participated             = Column(Integer, nullable=False, default=0)
    mpg_bank_or_deposit      = Column(Integer, nullable=False, default=0)  # 0/1 boolean
    mpg_issuing_bank         = Column(String(100), nullable=True) #Either bank or deposit    Add issue date, if bank // change tt date to one of this.
    mpg_deposit_receipt_no   = Column(String(100), nullable=True)
    mpg_date = Column(Date, nullable=True)
    # cheque_no                = Column(String(50),  nullable=True) # Not there
    # tt_date                  = Column(Date, nullable=True) # Not there // Rename
    # document_date            = Column(Date, nullable=True) # Not there 
    mpg_value                = Column(Numeric(14, 4), nullable=True)
    mpg_currency = Column(Enum(CurrencyEnum), nullable=True)
    mpg_expiry_date          = Column(Date, nullable=True) 
    mpg_submitted_date       = Column(Date, nullable=True)
    # mpg_return_date          = Column(Date, nullable=True) # Not there
    mpg_release_date_dewa    = Column(Date, nullable=True)
    mpg_release_date_bank    = Column(Date, nullable=True)
    mpg_extension_dates      = Column(ARRAY(Date), nullable=True)
    remarks                  = Column(Text, nullable=True)
    pending_status           = Column(
                                 Enum(GuaranteeStatusEnum, name="guarantee_status_enum"),
                                 nullable=False,
                                 default=GuaranteeStatusEnum.NOT_ISSUED
                               )

    order                    = relationship("OrderDetail", back_populates="material_performance_guarantees")

    def __repr__(self) -> str:
        return (
            f"<MaterialPerformanceGuarantee(mpg_id={self.mpg_id!r}, "
            f"order_id={self.order_id!r}, mpg_no={self.mpg_no!r}, "
            f"pending_status={self.pending_status!r})>"
        )
