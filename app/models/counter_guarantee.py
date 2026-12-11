import enum
from sqlalchemy import (
    Column, Integer, Enum, Date, String, Text
)
from ..database import Base
from .guarantee_status import GuaranteeStatusEnum

class GuaranteeTypeEnum(str, enum.Enum):
    TBG = "TBG"
    PBG = "PBG"
    MPG = "MPG"

class CounterGuarantee(Base):
    __tablename__ = "counter_guarantees"

    cg_id                = Column(Integer, primary_key=True, index=True, autoincrement=True)
    guarantee_type       = Column(Enum(GuaranteeTypeEnum, name="guarantee_type_enum"), nullable=False)
    guarantee_ref_number = Column(String(100), nullable=False, index=True)  # number of the TBG / PBG / MPG it backs
    cg_no                = Column(String(100), nullable=True, index=True)
    cg_date              = Column(Date, nullable=True)
    issuing_bank         = Column(String(100), nullable=True)
    expiry_date          = Column(Date, nullable=True)
    # release_date_bank    = Column(Date, nullable=True) # Not there
    remarks              = Column(Text, nullable=True)
    pending_status       = Column(Enum(GuaranteeStatusEnum, name="guarantee_status_enum"),
                                  nullable=False, default=GuaranteeStatusEnum.NOT_ISSUED)

    def __repr__(self) -> str:
        return (
            f"<CounterGuarantee(cg_id={self.cg_id!r}, "
            f"type={self.guarantee_type!r}, "
            f"ref_number={self.guarantee_ref_number!r})>"
        )