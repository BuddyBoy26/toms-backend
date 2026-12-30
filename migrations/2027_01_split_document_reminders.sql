-- Run once, before deploying the matching backend.
-- psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f migrations/2027_01_split_document_reminders.sql
-- Splits "Get Customs Exemption, B/L Stamped and Authorization Letter" into three reminders.
ALTER TYPE reminder_type_enum ADD VALUE IF NOT EXISTS 'GET_BL_STAMPED';
ALTER TYPE reminder_type_enum ADD VALUE IF NOT EXISTS 'GET_AUTHORIZATION_LETTER';
