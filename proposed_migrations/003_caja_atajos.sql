-- Propuesta para revisión. Requiere cliente de servidor con service_role.
BEGIN;
CREATE TABLE public.caja_atajos (
    id smallint PRIMARY KEY CHECK (id = 1),
    revision bigint NOT NULL CHECK (revision > 0),
    atajos jsonb NOT NULL CHECK (jsonb_typeof(atajos) = 'array')
);
ALTER TABLE public.caja_atajos ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.caja_atajos FROM PUBLIC, anon, authenticated, service_role;
GRANT SELECT, INSERT ON public.caja_atajos TO service_role;
GRANT UPDATE (revision, atajos) ON public.caja_atajos TO service_role;
COMMIT;
