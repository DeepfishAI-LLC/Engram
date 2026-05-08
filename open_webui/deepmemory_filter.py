"""
title: Sovereign DeepMemory — Oracle-Style Intelligence Sharding
author: Jeffrey Woodson (DeepfishAI LLC)
author_url: https://deepfishai.com
author_email: director@deepfishAI.com
version: 0.2.0
description: >
    Agent-agnostic persistent memory engine. Uses the local LLM as a distillation
    oracle to extract discrete intelligence shards from conversations. Stores only
    high-value units in pgvector. Retrieves semantically relevant shards before
    every response, making ANY agent truly persistent and growing.

    AGENT-AGNOSTIC: Automatically detects the active model and uses it as the
    agent_id for memory segregation. Plug this into Vesper, Anna, Mei, or any
    future agent — each gets their own memory silo, same filter, same database.

    Pipeline flow:
    INLET  → Detect agent → Search pgvector → Re-rank via LLM relevance gate → Inject
    OUTLET → Distill conversation → Store intelligence shards → Segregated by agent_id

    OVERHEAD: See vesper_overhead_sources.md for latency budget.
"""

import json
import re
import psycopg2
from sentence_transformers import SentenceTransformer
from datetime import datetime
from typing import Optional
import requests

# ═══════════════════════════════════════════════════════════════
#  CONFIGURATION
# ═══════════════════════════════════════════════════════════════

import os

DB_CONFIG = {
    "host": os.environ.get("SOVEREIGN_DB_HOST", "host.docker.internal"),
    "port": int(os.environ.get("SOVEREIGN_DB_PORT", 5432)),
    "dbname": os.environ.get("SOVEREIGN_DB_NAME", "sovereign_memory"),
    "user": os.environ.get("SOVEREIGN_DB_USER", "postgres"),
    "password": os.environ.get("SOVEREIGN_DB_PASS", "password"),
}

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
DISTILL_MODEL = "gemma4:latest"  # Use the same model for distillation

# Minimum importance score (1-10) for a shard to be stored
IMPORTANCE_THRESHOLD = 5

# Maximum shards to retrieve per query
MAX_RECALL_SHARDS = 7

# Minimum cosine similarity for retrieval (0.0 - 1.0)
SIMILARITY_THRESHOLD = 0.40

# Re-ranker: Use Gemma4 to verify shard relevance before injection
RE_RANK_ENABLED = True


# ═══════════════════════════════════════════════════════════════
#  THE DISTILLATION PROMPT (Oracle Protocol)
# ═══════════════════════════════════════════════════════════════

DISTILL_PROMPT = """You are an intelligence distillation engine. Analyze the following conversation and extract discrete units of intelligence ("shards").

Rules:
1. Each shard must be a SINGLE, atomic fact, preference, decision, or piece of actionable intelligence.
2. Strip ALL filler, pleasantries, meta-conversation, and noise.
3. Rate each shard's importance from 1-10:
   - 1-4: Trivial (greetings, acknowledgments, small talk) — DO NOT include these
   - 5-6: Noteworthy (general facts, casual preferences)
   - 7-8: Important (strong preferences, decisions, plans, recurring patterns)
   - 9-10: Critical (financial decisions, travel plans, security info, life events)
4. Classify each shard by type: preference, fact, decision, task, intel, memory
5. Only output shards with importance >= 5.
6. If the conversation contains NO valuable intelligence (just small talk), return an empty array.

Output ONLY valid JSON — no markdown, no explanation:
[
  {"type": "preference", "content": "Director prefers window seats on flights", "importance": 8},
  {"type": "decision", "content": "Director plans to visit Tokyo in June 2026", "importance": 9}
]

If nothing valuable, output: []

CONVERSATION TO ANALYZE:
{conversation}"""


class Filter:
    """Sovereign DeepMemory — Agent-Agnostic Intelligence Sharding Engine"""

    def __init__(self):
        self.embedder = None  # Lazy load
        self.name = "DeepMemory"

    def _get_agent_id(self, body: dict) -> str:
        """Extract agent identity from the active model name.
        Open WebUI passes the model name in body['model'].
        Normalizes to lowercase for consistent DB keys."""
        model = body.get("model", "unknown").lower()
        # Strip version/tag suffixes: 'vesper:latest' → 'vesper'
        return model.split(":")[0].strip()

    def _get_embedder(self):
        if self.embedder is None:
            self.embedder = SentenceTransformer("all-MiniLM-L6-v2")
        return self.embedder

    def _get_db(self):
        return psycopg2.connect(**DB_CONFIG)

    def _embed(self, text: str) -> list:
        return self._get_embedder().encode(text).tolist()

    def _rerank_shard(self, query: str, shard_content: str) -> bool:
        """Ask Gemma4 if a shard is truly relevant to the current query.
        This prevents false positives from entity overlap (e.g. 'Haunted Mansion
        closure date' leaking into 'when was the Haunted Mansion built?').
        OVERHEAD: ~200-400ms per shard (see vesper_overhead_sources.md)"""
        prompt = (
            f'Is the following memory directly relevant and useful for answering '
            f'this specific question? Answer ONLY "yes" or "no".\n\n'
            f'Question: "{query}"\n'
            f'Memory: "{shard_content}"'
        )
        try:
            resp = requests.post(OLLAMA_URL, json={
                "model": DISTILL_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.0, "num_predict": 5}
            }, timeout=10)
            if resp.status_code == 200:
                answer = resp.json().get("response", "").strip().lower()
                return answer.startswith("yes")
        except Exception as e:
            print(f"[DeepMemory:RERANK] Error: {e}")
        return True  # Fail-open: if re-ranker fails, allow the shard

    # ═══════════════════════════════════════════════════════════
    #  INLET: Recall relevant shards BEFORE Gemma4 responds
    # ═══════════════════════════════════════════════════════════

    def inlet(self, body: dict, __user__: Optional[dict] = None) -> dict:
        """Before response: search pgvector for relevant intelligence shards
        and inject them into the system context."""

        try:
            agent_id = self._get_agent_id(body)
            messages = body.get("messages", [])
            if not messages:
                return body

            # Get the user's current message
            last_msg = messages[-1].get("content", "")
            if not last_msg or len(last_msg) < 5:
                return body

            # Embed the query
            query_vec = self._embed(last_msg)

            # Search for relevant shards above similarity threshold
            conn = self._get_db()
            try:
                cur = conn.cursor()
                cur.execute("""
                    SELECT id, shard_type, content, importance, created_at,
                           1 - (embedding <=> %s::vector) as similarity
                    FROM intelligence_shards
                    WHERE agent_id = %s
                      AND 1 - (embedding <=> %s::vector) >= %s
                    ORDER BY similarity DESC
                    LIMIT %s
                """, (query_vec, agent_id, query_vec, SIMILARITY_THRESHOLD, MAX_RECALL_SHARDS))

                shards = cur.fetchall()

                # ─── RE-RANKER GATE ───
                # Ask Gemma4 to verify each candidate shard is truly relevant
                if shards and RE_RANK_ENABLED:
                    verified = []
                    for shard in shards:
                        sid, stype, content, imp, ts, sim = shard
                        if self._rerank_shard(last_msg, content):
                            verified.append(shard)
                        else:
                            print(f"[DeepMemory:RERANK] ✂️ Rejected: '{content[:60]}...' (sim={sim:.2f})")
                    shards = verified

                # Update access tracking for retrieved shards
                if shards:
                    shard_ids = [s[0] for s in shards]
                    cur.execute("""
                        UPDATE intelligence_shards
                        SET last_accessed = NOW(), access_count = access_count + 1
                        WHERE id = ANY(%s)
                    """, (shard_ids,))
                    conn.commit()
            finally:
                conn.close()

            # Inject shards into context
            if shards:
                memory_block = "\n[PERSISTENT MEMORY — Intelligence Shards]\n"
                for _, stype, content, importance, ts, similarity in shards:
                    date_str = ts.strftime('%Y-%m-%d')
                    memory_block += f"  [{date_str}|{stype}|imp:{importance}] {content}\n"
                memory_block += "[END PERSISTENT MEMORY]\n"

                # Inject as a system message before the conversation
                system_msgs = [m for m in messages if m.get("role") == "system"]
                if system_msgs:
                    # Append to existing system message
                    system_msgs[0]["content"] += "\n" + memory_block
                else:
                    # Insert new system message
                    messages.insert(0, {
                        "role": "system",
                        "content": memory_block
                    })

                body["messages"] = messages

        except Exception as e:
            print(f"[DeepMemory:INLET] Error during recall: {e}")

        return body

    # ═══════════════════════════════════════════════════════════
    #  OUTLET: Distill & store intelligence AFTER response
    # ═══════════════════════════════════════════════════════════

    def outlet(self, body: dict, __user__: Optional[dict] = None) -> dict:
        """After response: distill the conversation into intelligence shards
        and store high-value units in pgvector."""

        try:
            agent_id = self._get_agent_id(body)
            messages = body.get("messages", [])
            if len(messages) < 2:
                return body

            # Build conversation text from recent exchange
            # Only process the last few turns to avoid re-processing old messages
            recent = messages[-4:] if len(messages) >= 4 else messages
            conversation_text = ""
            for msg in recent:
                role = msg.get("role", "unknown")
                content = msg.get("content", "")
                if role == "system":
                    continue  # Skip system messages
                conversation_text += f"{role.upper()}: {content}\n"

            if len(conversation_text) < 20:
                return body

            # ─── ORACLE DISTILLATION ───
            # Ask Gemma4 to extract intelligence shards
            distill_payload = {
                "model": DISTILL_MODEL,
                "prompt": DISTILL_PROMPT.format(conversation=conversation_text),
                "stream": False,
                "options": {
                    "temperature": 0.1,  # Low temp for precise extraction
                    "num_predict": 500,
                }
            }

            resp = requests.post(OLLAMA_URL, json=distill_payload, timeout=30)

            if resp.status_code != 200:
                print(f"[DeepMemory:OUTLET] Ollama distillation failed: {resp.status_code}")
                return body

            raw_output = resp.json().get("response", "").strip()

            # Parse JSON from response (handle markdown wrapping)
            json_match = re.search(r'\[.*\]', raw_output, re.DOTALL)
            if not json_match:
                return body

            shards = json.loads(json_match.group())

            if not shards or not isinstance(shards, list):
                return body

            # ─── STORE SHARDS ───
            conn = self._get_db()
            try:
                cur = conn.cursor()
                stored = 0

                for shard in shards:
                    importance = shard.get("importance", 0)
                    if importance < IMPORTANCE_THRESHOLD:
                        continue

                    content = shard.get("content", "").strip()
                    shard_type = shard.get("type", "intel").strip()

                    if not content or len(content) < 5:
                        continue

                    # Check for duplicate/near-duplicate shards
                    shard_vec = self._embed(content)
                    cur.execute("""
                        SELECT id, content, 1 - (embedding <=> %s::vector) as sim
                        FROM intelligence_shards
                        WHERE agent_id = %s
                          AND 1 - (embedding <=> %s::vector) >= 0.92
                        LIMIT 1
                    """, (shard_vec, agent_id, shard_vec))

                    duplicate = cur.fetchone()
                    if duplicate:
                        # Update importance if new shard is more important
                        cur.execute("""
                            UPDATE intelligence_shards
                            SET importance = GREATEST(importance, %s),
                                created_at = NOW()
                            WHERE id = %s
                        """, (importance, duplicate[0]))
                        continue

                    # Store new shard
                    cur.execute("""
                        INSERT INTO intelligence_shards
                        (agent_id, shard_type, content, importance, embedding, source_context)
                        VALUES (%s, %s, %s, %s, %s::vector, %s)
                    """, (agent_id, shard_type, content, importance,
                          shard_vec, conversation_text[:200]))

                    stored += 1

                conn.commit()
            finally:
                conn.close()

            if stored > 0:
                print(f"[DeepMemory:OUTLET] 🧠 Stored {stored} new intelligence shard(s)")

        except json.JSONDecodeError:
            print("[DeepMemory:OUTLET] Failed to parse distillation output as JSON")
        except Exception as e:
            print(f"[DeepMemory:OUTLET] Error during distillation: {e}")

        return body
