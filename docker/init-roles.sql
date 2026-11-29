-- Run by the official entrypoint on first initialization only.
-- psql reads passwords from the environment; quoted literals are generated locally.
\getenv import_password DATABASE_IMPORT_PASSWORD
\getenv read_password DATABASE_READ_PASSWORD
SELECT format('CREATE ROLE rag_importer LOGIN PASSWORD %L', :'import_password') \gexec
SELECT format('CREATE ROLE rag_reader LOGIN PASSWORD %L', :'read_password') \gexec
REVOKE ALL ON DATABASE rag FROM PUBLIC;
GRANT CONNECT ON DATABASE rag TO rag_importer, rag_reader;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
