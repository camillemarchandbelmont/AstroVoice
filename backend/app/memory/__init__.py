"""Memory module — 3-level session memory.

Provides Strands tools for reading/writing user memory:
- Semantic: persistent user facts (birth data, preferences)
- Summary: session summaries
- Episodic: tool call events within a session

The concrete backend is selected via the MEMORY_BACKEND env var (default: sqlite).
"""

from app.memory.memory_store import MemoryStore, get_store
from app.memory.memory_tools import memory_read, memory_write
from app.memory.sqlite_store import SQLiteMemoryStore

__all__ = [
    "MemoryStore",
    "SQLiteMemoryStore",
    "get_store",
    "memory_read",
    "memory_write",
]
