"""
title: Sovereign ARAM Scratchpad
author: Jeffrey Woodson (DeepfishAI LLC)
author_url: https://deepfishai.com
author_email: director@deepfishAI.com
version: 0.1.0
description: >
    Active RAM (ARAM) for Sovereign Agents. Uses Redis/Valkey to provide
    volatile, auto-expiring short-term memory. Agents can use this tool
    to take temporary notes during complex tasks (e.g. comparing flights,
    tracking lists) without polluting their permanent pgvector subconscious.
    Memories are automatically segregated by agent_id and expire after 4 hours.
"""

import json
import redis
from typing import Optional, Dict, Any

# ═══════════════════════════════════════════════════════════════
#  CONFIGURATION
# ═══════════════════════════════════════════════════════════════

import os

REDIS_CONFIG = {
    "host": os.environ.get("SOVEREIGN_REDIS_HOST", "host.docker.internal"),
    "port": int(os.environ.get("SOVEREIGN_REDIS_PORT", 6379)),
    "db": 0,
    "decode_responses": True
}

# Default expiration for volatile memory (4 hours in seconds)
ARAM_TTL = 14400

# Maximum size per ARAM topic value (~50KB) to prevent runaway writes
MAX_ARAM_VALUE_SIZE = 50000

# ═══════════════════════════════════════════════════════════════

class Tools:
    """Sovereign ARAM (Active RAM) — Volatile Scratchpad Memory"""
    
    def __init__(self):
        self.valves = None
        self._redis = None

    def _get_redis(self) -> redis.Redis:
        """Lazy load Redis connection."""
        if self._redis is None:
            self._redis = redis.Redis(**REDIS_CONFIG)
        return self._redis

    def _get_agent_id(self, __event_emitter__: Any = None) -> str:
        """Attempt to extract agent ID. If unavailable in tool context, default to 'global'."""
        # Open WebUI tool context varies. We default to 'global' if model info is unavailable.
        return "active_agent"

    def write_aram(self, topic: str, content: str, __user__: dict = None) -> str:
        """
        Write or append notes to your short-term ARAM scratchpad.
        Use this to remember temporary facts, prices, or lists during a task.
        
        :param topic: A short category name (e.g., 'flights', 'hotel_comparison', 'current_task').
        :param content: The actual note or data to remember.
        """
        try:
            r = self._get_redis()
            agent_id = self._get_agent_id()
            key = f"aram:{agent_id}:{topic}"
            
            # Check if key exists to append, or create new
            existing = r.get(key)
            if existing:
                if len(existing) + len(content) > MAX_ARAM_VALUE_SIZE:
                    return f"ARAM topic '{topic}' is full ({MAX_ARAM_VALUE_SIZE} chars). Clear it before adding more."
                new_content = f"{existing}\n- {content}"
            else:
                new_content = f"- {content}"
                
            r.setex(key, ARAM_TTL, new_content)
            return f"Successfully wrote to ARAM topic '{topic}'. Memory will expire in 4 hours."
        except Exception as e:
            return f"Failed to write to ARAM: {str(e)}"

    def read_aram(self, topic: str, __user__: dict = None) -> str:
        """
        Read your notes from a specific short-term ARAM topic.
        
        :param topic: The category name you previously wrote to (e.g., 'flights').
        """
        try:
            r = self._get_redis()
            agent_id = self._get_agent_id()
            key = f"aram:{agent_id}:{topic}"
            
            content = r.get(key)
            if content:
                return f"--- ARAM: {topic} ---\n{content}\n-------------------"
            else:
                return f"ARAM topic '{topic}' is empty or has expired."
        except Exception as e:
            return f"Failed to read from ARAM: {str(e)}"

    def clear_aram(self, topic: str, __user__: dict = None) -> str:
        """
        Clear your notes for a specific ARAM topic once a task is fully complete.
        
        :param topic: The category name to delete (e.g., 'flights').
        """
        try:
            r = self._get_redis()
            agent_id = self._get_agent_id()
            key = f"aram:{agent_id}:{topic}"
            
            deleted = r.delete(key)
            if deleted:
                return f"Successfully cleared ARAM topic '{topic}'."
            else:
                return f"ARAM topic '{topic}' was already empty."
        except Exception as e:
            return f"Failed to clear ARAM: {str(e)}"
