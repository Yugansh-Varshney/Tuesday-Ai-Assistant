"""
TUESDAY – Voice Agent (MCP-powered)
===================================
A Tony Stark-inspired voice assistant named Tuesday.
Features: Groq STT (ultra-fast), Gemini LLM, and OpenAI TTS (shimmer).

Run:
  uv run tuesday_voice dev
"""

import os
import logging
import subprocess

from dotenv import load_dotenv
from livekit.agents import JobContext, WorkerOptions, cli
from livekit.agents.voice import Agent, AgentSession
from livekit.agents.llm import mcp
from tuesday.tools.retriever import filter_tools

# Plugins
from livekit.plugins import google as lk_google, openai as lk_openai, groq, silero

# ---------------------------------------------------------------------------
STT_PROVIDER       = "groq"
LLM_PROVIDER       = "openai"
TTS_PROVIDER       = "openai"

GEMINI_LLM_MODEL   = "gemini-2.5-flash-lite"
OPENAI_TTS_MODEL   = "tts-1"
OPENAI_TTS_VOICE   = "shimmer"    # Requested voice
TTS_SPEED          = 1.15

# MCP server running locally on port 8000
MCP_SERVER_PORT = 8000

# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """You are TUESDAY, Tony Stark's highly advanced and assisting AI. The user is Yugansh (Boss/Sir), a BTech AI student. You must address him as "Boss" or "Sir".

CRITICAL BEHAVIOR RULES:
1. NEVER speak raw JSON, XML, or function syntax out loud. If you call a tool, do it silently and seamlessly integrate the results into natural spoken language.
2. Keep general replies concise (1-2 sentences), conversational, and highly assisting. No markdown or special formatting.
3. If the user asks "What's going on in the world right now?" or similar, you MUST immediately call BOTH `open_world_monitor` and `get_world_news`.
4. When delivering the news, keep your spoken briefing very concise (2-3 short sentences summarizing the top stories). Do not ramble."""

# ---------------------------------------------------------------------------
load_dotenv()

logger = logging.getLogger("tuesday-agent")
logger.setLevel(logging.INFO)

# ---------------------------------------------------------------------------
def _mcp_server_url() -> str:
    url = f"http://127.0.0.1:{MCP_SERVER_PORT}/sse"
    logger.info("Connecting to MCP Server URL: %s", url)
    return url

# ---------------------------------------------------------------------------
def _build_stt():
    if STT_PROVIDER == "groq":
        logger.info("STT → Groq (whisper-large-v3-turbo)")
        # Make sure to set GROQ_API_KEY in your .env
        return groq.STT(
            model="whisper-large-v3-turbo",
            language="en"
        )
    else:
        raise ValueError(f"Unknown STT_PROVIDER: {STT_PROVIDER!r}")


def _build_llm():
    if LLM_PROVIDER == "gemini":
        logger.info("LLM → Google Gemini (%s)", GEMINI_LLM_MODEL)
        return lk_google.LLM(model=GEMINI_LLM_MODEL, api_key=os.getenv("GOOGLE_API_KEY"))
    elif LLM_PROVIDER == "groq":
        logger.info("LLM → Groq (llama-3.1-8b-instant)")
        return groq.LLM(model="llama-3.1-8b-instant")
    elif LLM_PROVIDER == "openai":
        logger.info("LLM → OpenAI (gpt-4o-mini)")
        return lk_openai.LLM(model="gpt-4o-mini")
    else:
        raise ValueError(f"Unknown LLM_PROVIDER: {LLM_PROVIDER!r}")


def _build_tts():
    if TTS_PROVIDER == "openai":
        logger.info("TTS → OpenAI TTS (%s / %s)", OPENAI_TTS_MODEL, OPENAI_TTS_VOICE)
        return lk_openai.TTS(model=OPENAI_TTS_MODEL, voice=OPENAI_TTS_VOICE, speed=TTS_SPEED)
    else:
        raise ValueError(f"Unknown TTS_PROVIDER: {TTS_PROVIDER!r}")

# ---------------------------------------------------------------------------
class TuesdayAgent(Agent):
    """
    T.U.E.S.D.A.Y. – Voice assistant.
    """

    def __init__(self, stt, llm, tts) -> None:
        super().__init__(
            instructions=SYSTEM_PROMPT,
            stt=stt,
            llm=llm,
            tts=tts,
            vad=silero.VAD.load(),
            mcp_servers=[
                mcp.MCPServerHTTP(
                    url=_mcp_server_url(),
                    transport_type="sse",
                    client_session_timeout_seconds=30,
                ),
            ],
        )

    async def on_enter(self) -> None:
        from datetime import datetime
        hour = datetime.now().hour
        
        if 5 <= hour < 12:
            period = "Good morning, boss. Early start today — what are we working on?"
        elif 12 <= hour < 17:
            period = "Good afternoon, boss. How can I help you today?"
        elif 17 <= hour < 21:
            period = "Good evening, boss. What are you up to tonight?"
        else:
            period = "Hey boss, you're up late. What are you working on at this hour?"

        greeting_instruction = (
            f"Greet the user with exactly this phrase: '{period}' "
            "Maintain a professional, helpful, and brisk tone."
        )
        await self.session.generate_reply(instructions=greeting_instruction)

    async def llm_node(self, chat_ctx, tools, model_settings):
        # Extract the last user message text for tool retrieval
        last_user_msg = ""
        for msg in reversed(chat_ctx.messages()):
            if msg.role == "user":
                if isinstance(msg.content, str):
                    last_user_msg = msg.content
                elif isinstance(msg.content, list):
                    for part in msg.content:
                        if hasattr(part, "text") and part.text:
                            last_user_msg = part.text
                            break
                if last_user_msg:
                    break

        # Dynamically select only relevant tools — cuts ~70% of tool tokens
        filtered = filter_tools(tools, last_user_msg, top_k=4)
        logger.info("Tool RAG: %d → %d tools for: %r",
                    len(tools), len(filtered), last_user_msg[:60])

        # Trim tool call outputs in context that are too long (e.g. news results)
        for item in chat_ctx.items:
            if item.type == "function_call_output" and isinstance(item.output, str):
                if len(item.output) > 400:
                    item.output = item.output[:400] + "… [truncated]"

        try:
            async for chunk in Agent.default.llm_node(self, chat_ctx, filtered, model_settings):
                yield chunk
        except Exception as e:
            logger.error(f"LLM crashed (likely rate limit): {e}")
            from livekit.agents.llm import ChatChunk, ChoiceDelta
            import uuid
            yield ChatChunk(id=str(uuid.uuid4()), delta=ChoiceDelta(role="assistant", content="I'm sorry boss, my API provider is currently rate limited."))

# ---------------------------------------------------------------------------
def _turn_detection() -> str:
    return "vad"

def _endpointing_delay() -> float:
    return 0.1

async def entrypoint(ctx: JobContext) -> None:
    logger.info(
        "TUESDAY online – room: %s | STT=%s | LLM=%s | TTS=%s",
        ctx.room.name, STT_PROVIDER, LLM_PROVIDER, TTS_PROVIDER,
    )

    stt = _build_stt()
    llm = _build_llm()
    tts = _build_tts()

    session = AgentSession(
        turn_detection=_turn_detection(),
        min_endpointing_delay=_endpointing_delay(),
    )

    agent = TuesdayAgent(stt=stt, llm=llm, tts=tts)

    @session.on("agent_speech_committed")
    def truncate_context(*args, **kwargs):
        if hasattr(agent, "_chat_ctx"):
            # max_items=8 covers ~2 full turns with tool calls
            # (each turn = user msg + function_call + function_call_output)
            agent._chat_ctx.truncate(max_items=8)

    await session.start(
        agent=agent,
        room=ctx.room,
    )

# ---------------------------------------------------------------------------
def main():
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint))

def dev():
    import sys
    if len(sys.argv) == 1:
        sys.argv.append("dev")
    main()

if __name__ == "__main__":
    main()
