from datetime import date

import pytest

import app.models  # noqa: F401
from app.models.guarantee_status import GuaranteeStatusEnum as S
from app.models.performance_guarantee import PerformanceGuarantee as PG
from app.utils.guarantee_status import compute_status

TODAY = date(2026, 12, 7)
PAST, SOON, FUTURE = date(2026, 12, 6), date(2026, 12, 20), date(2027, 6, 1)


@pytest.mark.parametrize("fields, manual, expected", [
    ({}, False, S.NOT_ISSUED),
    ({"pg_no": "A", "pg_expiry_date": SOON}, False, S.ISSUED),
    ({"pg_no": "A", "pg_expiry_date": TODAY}, False, S.ISSUED),
    ({"pg_no": "A", "pg_expiry_date": PAST}, False, S.TO_BE_RELEASED),
    ({"pg_no": "A", "pg_expiry_date": PAST}, True, S.EXTENSION_REQUIRED),
    ({"pg_no": "A", "pg_expiry_date": PAST, "pg_extension_dates": [FUTURE]}, False, S.EXTENDED),
    ({"pg_no": "A", "pg_expiry_date": PAST, "pg_extension_dates": [PAST]}, False, S.TO_BE_RELEASED),
    ({"pg_no": "A", "pg_release_date_dewa": PAST}, True, S.RELEASED_BY_DEWA),
    ({"pg_no": "A", "pg_release_date_bank": PAST}, False, S.RELEASED),
    ({"pg_no": "A", "pg_release_date_bank": PAST, "pg_release_date_dewa": TODAY}, False, S.RELEASED),
])
def test_status(fields, manual, expected):
    assert compute_status(PG(**fields), manual, TODAY) == expected
