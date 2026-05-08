# Changelog

All notable changes to Engram will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.2.0] - 2026-05-08

### Added
- **Engram — DeepMemory Filter** (URAM): Oracle-style intelligence sharding with pgvector.
- **Engram — ARAM Scratchpad** (ARAM): Volatile Redis/Valkey working memory with auto-expiration.
- **Re-Ranker Gate**: LLM-verified relevance check before memory injection.
- **Duplicate detection**: Near-duplicate shards (cosine similarity ≥ 0.92) are merged, not duplicated.
- **Agent segregation**: Automatic memory isolation by `agent_id`.
- Docker Compose stack (PostgreSQL + pgvector, Valkey/Redis).
- Academic whitepaper documenting the ROM/URAM/ARAM cognitive framework.

### Security
- All database ports bound to `127.0.0.1` (localhost only).
- Credentials pulled from environment variables with safe defaults.
- ARAM write size capped at 50KB per topic to prevent runaway memory growth.
- Database connections wrapped in `try/finally` to prevent connection pool exhaustion.
