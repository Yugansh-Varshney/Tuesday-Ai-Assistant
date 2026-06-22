# Tuesday AI Assistant

**T.U.E.S.D.A.Y.** is a highly responsive, intelligent digital voice assistant inspired by Tony Stark's AI assistants (like J.A.R.V.I.S. and F.R.I.D.A.Y.). 

Demo Video - https://www.instagram.com/reel/DX112kPMSuo/?igsh=MTN5YnBvdmtzMDdtNQ==

**Why the name "Tuesday"?**  
I named it Tuesday because I was born on a Tuesday, and it's also the day dedicated to Lord Hanuman Ji!

## 🚀 Features

Tuesday is built to be lightning-fast and capable, utilizing a modern AI stack:
- **FastMCP & LiveKit Agents:** Real-time streaming WebRTC communication with tool usage capabilities.
- **Speech-To-Text (STT):** Powered by **Groq** (`whisper-large-v3-turbo`) for near-instant audio transcription.
- **Large Language Model (LLM):** Powered by **Google Gemini** (`gemini-2.5-flash-lite`), **Groq**, or **OpenAI** for highly capable and fast reasoning.
- **Text-To-Speech (TTS):** Powered by **OpenAI** (`shimmer` voice) for clean, realistic speech generation.
- **Dynamic Tool Execution:** Uses an MCP (Model Context Protocol) server to execute local tools seamlessly.

## 🔑 Required API Keys

To run Tuesday, you will need the following API keys configured in a `.env` file at the root of the project:

- `LIVEKIT_URL` (For real-time voice WebRTC infrastructure via LiveKit Cloud)
- `LIVEKIT_API_KEY` (LiveKit Project API Key)
- `LIVEKIT_API_SECRET` (LiveKit Project API Secret)
- `GROQ_API_KEY` (For ultra-fast Whisper STT and optional Llama LLM)
- `GOOGLE_API_KEY` (For Gemini LLM)
- `OPENAI_API_KEY` (For realistic TTS and optional LLM)

## 🛠️ Quick Start & Setup

1. **Install `uv` (Python Package Manager):**
   ```bash
   pip install uv
   # or
   curl -Lsf https://astral.sh/uv/install.sh | sh
   ```

2. **Sync Dependencies:**
   ```bash
   uv sync
   ```

3. **Configure Environment Variables:**
   Copy the `.env.example` file to `.env` and fill in your API credentials:
   ```bash
   cp .env.example .env
   ```

4. **Run the Assistant:**
   Tuesday requires two separate processes to run simultaneously. Open two terminals:

   **Terminal 1 (MCP Server):**
   ```bash
   uv run tuesday
   ```
   *This starts the FastMCP server locally on port 8000, which hosts and exposes all of Tuesday's tools.*

   **Terminal 2 (Voice Agent):**
   ```bash
   uv run tuesday_voice
   ```
   *This initializes the LiveKit voice agent and connects it to your LiveKit cloud project.*

5. **Talk to Tuesday:**
   Go to the [LiveKit Agents Playground](https://agents-playground.livekit.io/), connect to your LiveKit project/room, and start speaking to Tuesday!
