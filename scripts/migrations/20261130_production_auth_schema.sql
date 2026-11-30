-- Production-only auth schema migration for PR #18.
-- Review and apply only after a verified Production backup/restore point,
-- explicit release approval, and confirmation that the migration login can
-- SET LOCAL ROLE nanou_migration_owner. Never run as nanou_runtime.
-- This script is idempotent and does not create or promote any user accounts.

BEGIN;
SET LOCAL ROLE nanou_migration_owner;

CREATE TABLE IF NOT EXISTS public.google_identities (
    google_subject VARCHAR(255) PRIMARY KEY,
    user_id VARCHAR(32) NOT NULL UNIQUE
        REFERENCES public.users (id) ON DELETE CASCADE,
    email_at_link VARCHAR(320) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS public.auth_password_reset_tokens (
    id VARCHAR(32) PRIMARY KEY,
    user_id VARCHAR(32) NOT NULL
        REFERENCES public.users (id) ON DELETE CASCADE,
    token_hash VARCHAR(64) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMPTZ NOT NULL,
    used_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS ix_password_reset_user
    ON public.auth_password_reset_tokens (user_id);
CREATE INDEX IF NOT EXISTS ix_password_reset_expiry
    ON public.auth_password_reset_tokens (expires_at);

GRANT SELECT, INSERT, UPDATE, DELETE
    ON TABLE public.google_identities TO nanou_runtime;
GRANT SELECT, INSERT, UPDATE, DELETE
    ON TABLE public.auth_password_reset_tokens TO nanou_runtime;
GRANT SELECT
    ON TABLE public.google_identities TO nanou_backup;
GRANT SELECT
    ON TABLE public.auth_password_reset_tokens TO nanou_backup;

COMMIT;
