-- Run once, just before deploying the matching backend. Take a backup first.
-- psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f migrations/2026_12_client_changes.sql

-- New reminder types
ALTER TYPE reminder_type_enum ADD VALUE IF NOT EXISTS 'TBG_EXPIRING';
ALTER TYPE reminder_type_enum ADD VALUE IF NOT EXISTS 'PBG_EXPIRING';
ALTER TYPE reminder_type_enum ADD VALUE IF NOT EXISTS 'MPG_EXPIRING';
ALTER TYPE reminder_type_enum ADD VALUE IF NOT EXISTS 'PAYMENT_TO_BE_RECEIVED';

BEGIN;

CREATE TYPE guarantee_status_enum AS ENUM (
  'NOT_ISSUED', 'ISSUED', 'EXTENDED', 'EXTENSION_REQUIRED', 'TO_BE_RELEASED', 'RELEASED_BY_DEWA', 'RELEASED'
);

-- One status list for every guarantee
ALTER TABLE performance_guarantees ALTER COLUMN pending_status DROP DEFAULT;
ALTER TABLE performance_guarantees ALTER COLUMN pending_status TYPE guarantee_status_enum USING (
  CASE pending_status::text
    WHEN 'ISSUED_EXTENDED' THEN CASE WHEN cardinality(pg_extension_dates) > 0 THEN 'EXTENDED' ELSE 'ISSUED' END
    WHEN 'NOT_RELEASED' THEN 'TO_BE_RELEASED' ELSE pending_status::text END)::guarantee_status_enum;

ALTER TABLE material_performance_guarantees ALTER COLUMN pending_status DROP DEFAULT;
ALTER TABLE material_performance_guarantees ALTER COLUMN pending_status TYPE guarantee_status_enum USING (
  CASE pending_status::text
    WHEN 'ISSUED_EXTENDED' THEN CASE WHEN cardinality(mpg_extension_dates) > 0 THEN 'EXTENDED' ELSE 'ISSUED' END
    WHEN 'NOT_RELEASED' THEN 'TO_BE_RELEASED' ELSE pending_status::text END)::guarantee_status_enum;

ALTER TABLE counter_guarantees ALTER COLUMN pending_status DROP DEFAULT;
ALTER TABLE counter_guarantees ALTER COLUMN pending_status TYPE guarantee_status_enum USING (
  CASE pending_status::text
    WHEN 'ISSUED_EXTENDED' THEN 'ISSUED'
    WHEN 'NOT_RELEASED' THEN 'TO_BE_RELEASED' ELSE pending_status::text END)::guarantee_status_enum;

ALTER TABLE tendering_companies ADD COLUMN tbg_status guarantee_status_enum NOT NULL DEFAULT 'NOT_ISSUED';

DROP TYPE IF EXISTS pbg_status_enum, mpg_status_enum, cg_pending_status_enum;

-- A guarantee can exist before its number, value and expiry are known
ALTER TABLE performance_guarantees
  ALTER COLUMN pg_no DROP NOT NULL, ALTER COLUMN pg_value DROP NOT NULL, ALTER COLUMN pg_expiry_date DROP NOT NULL,
  ADD COLUMN pg_currency currencyenum;
ALTER TABLE material_performance_guarantees
  ALTER COLUMN mpg_no DROP NOT NULL, ALTER COLUMN mpg_value DROP NOT NULL, ALTER COLUMN mpg_expiry_date DROP NOT NULL,
  ADD COLUMN mpg_currency currencyenum;

-- Existing PBG / MPG take the tendering currency
UPDATE performance_guarantees g SET pg_currency = COALESCE(
  (SELECT tc.tendering_currency FROM tendering_companies tc
    WHERE tc.tender_id = o.tender_id AND tc.company_id = o.company_id ORDER BY 1 LIMIT 1), o.currency)
FROM order_details o WHERE o.order_id = g.order_id;
UPDATE material_performance_guarantees g SET mpg_currency = COALESCE(
  (SELECT tc.tendering_currency FROM tendering_companies tc
    WHERE tc.tender_id = o.tender_id AND tc.company_id = o.company_id ORDER BY 1 LIMIT 1), o.currency)
FROM order_details o WHERE o.order_id = g.order_id;

-- Counter guarantee gets its own number; guarantee_ref_number stays as the link to the TBG / PBG / MPG
ALTER TABLE counter_guarantees
  ADD COLUMN cg_no varchar(100),
  ALTER COLUMN cg_date DROP NOT NULL, ALTER COLUMN expiry_date DROP NOT NULL;
CREATE INDEX ix_counter_guarantees_cg_no ON counter_guarantees (cg_no);

-- Payment dates saved as delivery - 75 days become delivery + 90. Dates typed in by hand are not touched.
UPDATE lot_monitoring SET
  contractual_payment_date = actual_delivery_date + 90,
  delay_in_payment_days = CASE WHEN payment_received_date IS NULL THEN delay_in_payment_days
                               ELSE GREATEST(payment_received_date - (actual_delivery_date + 90), 0) END
WHERE contractual_payment_date = actual_delivery_date - 75;

COMMIT;
