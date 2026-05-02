"""
Tool RAG – Dynamically selects the most relevant tools per user query.
Uses keyword/phrase overlap scoring. Zero extra dependencies.
"""

import logging

logger = logging.getLogger("tuesday-tool-rag")

# ── Tool corpus ──────────────────────────────────────────────────────────────
# Maps tool_name → trigger keywords/phrases (lowercase).
# Longer / more specific phrases score higher (weight × 3).
TOOL_CORPUS: dict[str, list[str]] = {
    # ── Mac tools ────────────────────────────────────────────────────────────
    "open_youtube": [
        "youtube", "yt", "video", "watch", "search youtube",
    ],
    "search_chrome": [
        "search", "google", "browse", "look up", "find", "web",
        "internet", "online", "look", "check online",
    ],
    "play_music": [
        "music", "playlist", "song", "songs", "play", "listen",
        "yt music", "youtube music", "track",
    ],
    "send_whatsapp_message": [
        "whatsapp", "message", "text", "send", "chat", "wa",
        "send message", "whatsapp message",
    ],
    "open_app": [
        "open", "launch", "start", "app", "application",
    ],
    "control_media": [
        "pause", "resume", "next track", "skip", "volume", "mute",
        "unmute", "previous", "louder", "quieter", "volume up",
        "volume down", "next song",
    ],
    "lock_system": [
        "lock", "sleep", "lock screen", "secure", "lock the mac",
    ],
    "read_unread_emails": [
        "email", "mail", "inbox", "unread", "emails",
        "check mail", "any emails", "new email",
    ],
    "take_screenshot": [
        "screenshot", "capture", "screen", "snap", "capture screen",
    ],
    "focus_mode": [
        "focus", "do not disturb", "dnd", "work mode", "stop notifications",
    ],
    # ── Web tools ────────────────────────────────────────────────────────────
    "get_world_news": [
        "news", "world", "happening", "latest", "headlines",
        "current events", "what's going on", "whats new",
    ],
    "open_world_monitor": [
        "world monitor", "monitor", "news dashboard", "live monitor",
    ],
    "get_weather": [
        "weather", "temperature", "rain", "sunny", "forecast",
        "cold", "hot", "outside", "climate", "humidity",
    ],
    "open_instagram_reels": [
        "instagram", "reels", "ig", "insta", "instagram reels",
        "reel", "shorts",
    ],
    "send_instagram_dm": [
        "instagram dm", "ig dm", "insta message", "direct message",
        "dm on instagram", "message on instagram",
    ],
}

# Always injected — ultra-cheap and needed constantly
ALWAYS_INCLUDE: set[str] = {"get_current_time", "get_system_info"}

# ── Scoring logic ────────────────────────────────────────────────────────────

def _score(keywords: list[str], query: str) -> float:
    # Pad query with spaces for safe whole-word matching
    padded = f" {query} "
    score = 0.0
    for kw in keywords:
        kw_padded = f" {kw} "
        if kw_padded in padded:                # exact phrase / whole-word match
            score += 3.0 * len(kw.split())
        else:
            for word in kw.split():
                if len(word) > 3 and f" {word} " in padded:  # whole-word, min length 4
                    score += 1.0
    return score


def select_tool_names(query: str, top_k: int = 4) -> set[str]:
    """Return names of the top_k most relevant tools for the given query."""
    q = query.lower().strip()
    if not q:
        # No query — return a sensible default set
        return ALWAYS_INCLUDE | {"search_chrome", "get_weather", "get_world_news", "open_youtube"}

    scores = {name: _score(kws, q) for name, kws in TOOL_CORPUS.items()}
    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    # Prefer tools that scored >0; fall back to top_k regardless
    selected = {name for name, sc in ranked[:top_k] if sc > 0}
    if not selected:
        selected = {name for name, _ in ranked[:top_k]}

    result = selected | ALWAYS_INCLUDE
    logger.info("Tool RAG | query=%r → selected=%s", q[:60], sorted(result))
    return result


def filter_tools(tools: list, query: str, top_k: int = 4) -> list:
    """
    Given the full list of livekit Tool objects and a user query string,
    return only the most relevant ones (plus the always-included tools).
    Falls back to the full list if filtering produces nothing.
    """
    if not tools or not query:
        return tools

    relevant_names = select_tool_names(query, top_k=top_k)

    # Tools expose their name via .id (FunctionTool / RawFunctionTool)
    # or via ._info.name / .name — check all paths gracefully.
    def _tool_name(t) -> str:
        if hasattr(t, "id"):
            return t.id
        if hasattr(t, "name"):
            return t.name
        return ""

    filtered = [t for t in tools if _tool_name(t) in relevant_names]
    return filtered if filtered else tools
