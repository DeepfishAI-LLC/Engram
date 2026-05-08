<div align="center">
  <h1>🧠 Engram</h1>
  <p><strong>Persistent Cognitive Memory for AI Agents</strong></p>
  <p><em>by <strong>Jeffrey Woodson</strong> | <a href="https://deepfishai.com">DeepfishAI LLC</a></em></p>
  <p><code>Give your AI an Engram. It will never forget again.</code></p>

  [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
  [![Open WebUI](https://img.shields.io/badge/Open%20WebUI-v0.3%2B-green.svg)](https://github.com/open-webui/open-webui)
  [![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16%2B-blue.svg)](https://www.postgresql.org/)
  [![Redis](https://img.shields.io/badge/Redis%2FValkey-Latest-red.svg)](https://valkey.io/)
</div>

<br/>

**Engram** is an open-source, agent-agnostic memory engine that eliminates **AI Amnesia** and **Context Bloat**. Instead of dumping raw conversations into a vector database (standard RAG), Engram uses a biological cognitive framework: an LLM Oracle distills conversations into atomic intelligence units, scores them, and stores only what matters. Your agent grows a real subconscious — not a junk drawer.

> **en·gram** */ˈenˌɡram/* — *n.* A hypothetical permanent change in the brain accounting for the existence of memory; a memory trace.

Read the full theory in our [Whitepaper (WHITEPAPER.md)](WHITEPAPER.md).

<div align="center">
  <img src="docs/engram_architecture.png" alt="Engram Architecture — ROM, URAM, ARAM" width="600"/>
</div>

## 🧠 The Architecture: ROM → URAM → ARAM

Engram models biological cognition by separating memory into three distinct tiers:

| Tier | Name | Persistence | Powered By | Purpose |
|------|------|-------------|------------|---------|
| **ROM** | Read-Only Memory | Permanent | System Prompt | The immutable soul — base personality, protocols, behavioral rules |
| **URAM** | User RAM | Long-term | PostgreSQL + pgvector | The subconscious — distilled facts, preferences, decisions |
| **ARAM** | Active RAM | Volatile (4h TTL) | Valkey/Redis | The scratchpad — working memory for active tasks |

### How It Works

```
USER MESSAGE
     │
     ▼
┌─────────────────────────────────────────────┐
│  INLET: Before the agent responds            │
│  1. Embed the user's question                │
│  2. Search pgvector for relevant shards      │
│  3. Re-Ranker Gate: LLM verifies relevance   │
│  4. Inject verified memories into context     │
└─────────────────────────────────────────────┘
     │
     ▼
  AGENT RESPONDS (with memory-augmented context)
     │
     ▼
┌─────────────────────────────────────────────┐
│  OUTLET: After the agent responds            │
│  1. Oracle distills conversation into shards  │
│  2. Scores each shard (1-10 importance)       │
│  3. Stores only high-value shards (≥ 5)       │
│  4. Deduplicates against existing memories    │
└─────────────────────────────────────────────┘
```

---

## 🚀 Features

* **Zero Cloud Dependency** — Runs 100% locally. Your data never leaves your machine.
* **Agent Agnostic** — Automatically segments memories by `agent_id`. Spawn infinite agents on one database without cross-contamination.
* **Oracle Distillation** — An LLM strips noise and small-talk before embedding. Only intelligence gets stored.
* **The Re-Ranker Gate** — Prevents false-positive memory injection by verifying relevance *before* generation. Solves entity-overlap hallucinations.
* **Auto-Expiring Scratchpad** — Gives your agent volatile working memory (ARAM) via Redis. Notes self-destruct after 4 hours.
* **Duplicate Detection** — Near-duplicate shards are automatically merged, not duplicated.

---

## ⚙️ Quick Start

Engram is currently designed as a drop-in module for **[Open WebUI](https://github.com/open-webui/open-webui)** + **[Ollama](https://ollama.com)**, but can be adapted for any LLM orchestrator.

### 1. Spin Up the Memory Vaults
```bash
docker-compose up -d
```
This boots PostgreSQL (with pgvector) and Valkey (Redis) locally, bound to `127.0.0.1`.

### 2. Install Dependencies
Inside your Open WebUI container (or Python environment):
```bash
pip install psycopg2-binary sentence-transformers redis requests
```

### 3. Load Engram into Open WebUI
1. **The Subconscious (URAM):** Workspace → Functions → Create Filter → Paste `open_webui/deepmemory_filter.py`
2. **The Scratchpad (ARAM):** Workspace → Tools → Create Tool → Paste `open_webui/aram_scratchpad.py`
3. **Bind:** Enable both for your desired model/agent.

That's it. Your agent now has persistent, self-curating memory.

---

## 🏗️ Repository Structure

```
engram/
├── docker-compose.yml              # One-click database deployment
├── init.sql                        # Vector table + index initialization
├── open_webui/
│   ├── deepmemory_filter.py        # URAM — The Subconscious (Filter)
│   └── aram_scratchpad.py          # ARAM — The Scratchpad (Tool)
├── WHITEPAPER.md                   # Academic breakdown of the cognitive framework
├── LICENSE                         # MIT
└── README.md
```

---

## ⚠️ Security Notes
* The default PostgreSQL password in `docker-compose.yml` is a **placeholder**. If you modify port bindings to expose services beyond localhost, **you must change the default password** via environment variables.
* All ports are bound to `127.0.0.1` by default, completely blocking external network access.
* Never commit `.env` files containing real credentials to version control.
* After accumulating ~500+ shards, run `REINDEX INDEX intelligence_shards_embedding_idx;` in PostgreSQL for optimal vector search performance.

---

## 🤝 Contributing
Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

## 🏢 About DeepfishAI
**Engram** was designed and developed by **Jeffrey Woodson** at **[DeepfishAI LLC](https://deepfishai.com)**.  
For inquiries, architectural consulting, or enterprise deployments, contact: **director@deepfishAI.com**

## 📄 License
[MIT](https://choosealicense.com/licenses/mit/)
