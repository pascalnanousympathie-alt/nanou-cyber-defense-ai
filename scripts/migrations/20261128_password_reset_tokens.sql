-- Single-use, expiring password-reset tokens. Only SHA-256 token hashes are stored.
-- Apply to the isolated Preview branch before deploying password-reset application code.
-- Production requires a separate reviewed migration and explicit release approval.
BEGIN;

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
    ON TABLE public.auth_password_reset_tokens TO nanou_preview_runtime;

COMMIT;
