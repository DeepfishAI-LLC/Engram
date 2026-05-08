CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS intelligence_shards (
    id SERIAL PRIMARY KEY,
    agent_id VARCHAR(50) NOT NULL,
    shard_type VARCHAR(50) NOT NULL,
    content TEXT NOT NULL,
    importance INTEGER NOT NULL CHECK (importance >= 1 AND importance <= 10),
    embedding vector(384) NOT NULL, -- size matches all-MiniLM-L6-v2
    source_context TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_accessed TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    access_count INTEGER DEFAULT 0
);

-- Index for fast cosine similarity search
CREATE INDEX IF NOT EXISTS intelligence_shards_embedding_idx ON intelligence_shards USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);

-- Index for agent segregation
CREATE INDEX IF NOT EXISTS intelligence_shards_agent_idx ON intelligence_shards (agent_id);
