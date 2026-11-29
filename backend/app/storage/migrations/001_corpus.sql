CREATE EXTENSION IF NOT EXISTS vector;
CREATE SCHEMA knowledge;
REVOKE ALL ON SCHEMA knowledge FROM PUBLIC;

CREATE TABLE knowledge.corpora (
    corpus_id text PRIMARY KEY CHECK (corpus_id ~ '^[0-9a-f]{64}$'),
    configuration jsonb NOT NULL CHECK (jsonb_typeof(configuration) = 'object'),
    configuration_fingerprint text NOT NULL CHECK (configuration_fingerprint ~ '^[0-9a-f]{64}$'),
    snapshots jsonb NOT NULL CHECK (jsonb_typeof(snapshots) = 'array'),
    document_count integer NOT NULL CHECK (document_count > 0),
    chunk_count integer NOT NULL CHECK (chunk_count BETWEEN 1 AND 10000),
    association_sha256 text NOT NULL CHECK (association_sha256 ~ '^[0-9a-f]{64}$'),
    active boolean NOT NULL DEFAULT false,
    created_at timestamptz NOT NULL DEFAULT now(),
    UNIQUE (corpus_id, configuration_fingerprint)
);
CREATE UNIQUE INDEX one_active_corpus ON knowledge.corpora (active) WHERE active;

CREATE TABLE knowledge.documents (
    corpus_id text NOT NULL REFERENCES knowledge.corpora (corpus_id),
    source_id text NOT NULL,
    version text NOT NULL,
    document_sha256 text NOT NULL CHECK (document_sha256 ~ '^[0-9a-f]{64}$'),
    chunks_sha256 text NOT NULL CHECK (chunks_sha256 ~ '^[0-9a-f]{64}$'),
    extraction_sha256 text NOT NULL CHECK (extraction_sha256 ~ '^[0-9a-f]{64}$'),
    source jsonb NOT NULL CHECK (jsonb_typeof(source) = 'object'),
    PRIMARY KEY (corpus_id, source_id),
    CHECK (source->>'source_id' IS NOT DISTINCT FROM source_id),
    CHECK (source->>'version' IS NOT DISTINCT FROM version),
    CHECK (source->>'sha256' IS NOT DISTINCT FROM document_sha256)
);

CREATE TABLE knowledge.chunks (
    corpus_id text NOT NULL,
    chunk_id text NOT NULL CHECK (chunk_id ~ '^[0-9a-f]{64}$'),
    source_id text NOT NULL,
    ordinal integer NOT NULL CHECK (ordinal >= 0),
    text text NOT NULL CHECK (length(text) > 0),
    body text NOT NULL CHECK (length(body) > 0),
    record jsonb NOT NULL CHECK (jsonb_typeof(record) = 'object'),
    PRIMARY KEY (corpus_id, chunk_id),
    UNIQUE (corpus_id, ordinal),
    FOREIGN KEY (corpus_id, source_id) REFERENCES knowledge.documents (corpus_id, source_id),
    CHECK (record->>'chunk_id' IS NOT DISTINCT FROM chunk_id),
    CHECK (record->>'text' IS NOT DISTINCT FROM text),
    CHECK (record->>'body' IS NOT DISTINCT FROM body),
    CHECK (record->'source'->>'source_id' IS NOT DISTINCT FROM source_id)
);

CREATE TABLE knowledge.embeddings (
    corpus_id text NOT NULL,
    chunk_id text NOT NULL,
    configuration_fingerprint text NOT NULL,
    embedding vector(384) NOT NULL CHECK (vector_norm(embedding) BETWEEN 0.99999 AND 1.00001),
    original_text_sha256 text NOT NULL CHECK (original_text_sha256 ~ '^[0-9a-f]{64}$'),
    embedding_text_sha256 text NOT NULL CHECK (embedding_text_sha256 ~ '^[0-9a-f]{64}$'),
    prepared_input_sha256 text NOT NULL CHECK (prepared_input_sha256 ~ '^[0-9a-f]{64}$'),
    tokens integer NOT NULL CHECK (tokens BETWEEN 1 AND 512),
    vector_sha256 text NOT NULL CHECK (vector_sha256 ~ '^[0-9a-f]{64}$'),
    PRIMARY KEY (corpus_id, chunk_id),
    FOREIGN KEY (corpus_id, chunk_id) REFERENCES knowledge.chunks (corpus_id, chunk_id),
    FOREIGN KEY (corpus_id, configuration_fingerprint)
        REFERENCES knowledge.corpora (corpus_id, configuration_fingerprint)
);

GRANT USAGE ON SCHEMA knowledge TO rag_importer, rag_reader;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA knowledge TO rag_importer;
GRANT SELECT ON ALL TABLES IN SCHEMA knowledge TO rag_reader;
