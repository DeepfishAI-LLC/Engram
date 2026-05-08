<div align="center">
  <h1>SovereignMemory</h1>
  <p><strong>A Tripartite Cognitive Memory Engine for Local Autonomous Agents</strong></p>
  <p><em>Authored by <strong>Jeffrey Woodson</strong> | <a href="https://deepfishai.com">DeepfishAI LLC</a></em></p>

  [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
  [![Open WebUI](https://img.shields.io/badge/Open%20WebUI-v0.3%2B-green.svg)](https://github.com/open-webui/open-webui)
  [![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16%2B-blue.svg)](https://www.postgresql.org/)
  [![Redis](https://img.shields.io/badge/Redis%2FValkey-Latest-red.svg)](https://valkey.io/)
</div>

<br/>

SovereignMemory is a complete, agent-agnostic, drop-in memory infrastructure designed to eliminate **AI Amnesia** and **Context Bloat**. It replaces standard RAG text-dumping with a biological cognitive framework: strict segregation between base identity, long-term subconscious learning, and short-term working memory.

Read the full theory in our [Whitepaper (WHITEPAPER.md)](WHITEPAPER.md).

---

## 🧠 The Architecture: ROM, URAM, and ARAM

SovereignMemory models biological cognition by separating memory into three distinct tiers:

1. **ROM (Read-Only Memory) - The Soul**
   The immutable base personality, system prompts, and protocols of the agent. This is never overwritten by user interactions, ensuring the agent retains its core identity.

2. **URAM (User RAM) - The Subconscious Vault**
   Powered by PostgreSQL + `pgvector`. Instead of storing raw conversation logs, an LLM *Oracle* distills interactions into atomic "Intelligence Shards", scores them by importance, and stores only high-value facts. Before generation, a **Re-Ranker Gate** ensures only highly relevant shards are injected into the context window, eliminating entity-overlap hallucinations.

3. **ARAM (Active RAM) - The Volatile Scratchpad**
   Powered by Valkey/Redis. Agents use ARAM to take temporary notes during complex, multi-step workflows (e.g., flight comparisons). Keys auto-expire via TTL, ensuring short-term tasks don't permanently pollute the agent's Subconscious.

---

## 🚀 Features

* **Zero Cloud Dependency:** Runs 100% locally.
* **Agent Agnostic:** Automatically segments memories by `agent_id`. You can spawn infinite agents that share this single infrastructure without cross-contaminating memories.
* **Oracle Distillation:** Actively strips noise and small-talk from logs before embedding.
* **The Re-Ranker Gate:** Prevents irrelevant context injection by verifying memory applicability *before* generation.
* **Auto-Expiring Scratchpad:** Gives your agent volatile working memory via Redis tools.

---

## ⚙️ Installation & Usage

This stack is currently designed as a plug-and-play module for **Open WebUI** but can be adapted for any orchestrator.

### 1. Spin up the Vaults
Boot the PostgreSQL (pgvector) and Valkey databases:
```bash
docker-compose up -d
```

### 2. Install Dependencies
Ensure your LLM orchestrator environment (e.g., Open WebUI container) has the required python packages:
```bash
pip install psycopg2-binary sentence-transformers redis requests
```

### 3. Load the Engine into Open WebUI
1. **The Subconscious (Filter):** Create a new Filter in Open WebUI and paste the code from `open_webui/deepmemory_filter.py`. 
2. **The Scratchpad (Tool):** Create a new Tool in Open WebUI and paste the code from `open_webui/aram_scratchpad.py`.
3. **Bind:** Enable both for your desired models/agents.

---

## 🏗️ Repository Structure

* `docker-compose.yml` - One-click deployment for the data layer.
* `init.sql` - Automatic vector table initialization and IVFFlat indexing.
* `open_webui/`
  * `deepmemory_filter.py` - The URAM Subconscious pipeline filter.
  * `aram_scratchpad.py` - The ARAM Redis Tool.
* `WHITEPAPER.md` - Technical and academic breakdown of the cognitive framework.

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
SovereignMemory was designed and developed by **Jeffrey Woodson** at **[DeepfishAI LLC](https://deepfishai.com)**.  
For inquiries, architectural consulting, or enterprise deployments, please contact: **director@deepfishAI.com**

## 📄 License
[MIT](https://choosealicense.com/licenses/mit/)
