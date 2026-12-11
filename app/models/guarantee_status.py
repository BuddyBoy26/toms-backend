import enum


class GuaranteeStatusEnum(str, enum.Enum):
    NOT_ISSUED         = "NOT Issued"
    ISSUED             = "Issued"
    EXTENDED           = "Extended"
    EXTENSION_REQUIRED = "Extension Required"
    TO_BE_RELEASED     = "To be released"
    RELEASED_BY_DEWA   = "Released by DEWA"
    RELEASED           = "Released"
