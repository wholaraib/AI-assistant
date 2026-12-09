# AI Assistant

A simple command-line AI assistant that runs on a local Ollama model and can call Python tools.

## Setup

1. Install [Ollama](https://ollama.com) and download the model:
   ```bash
   ollama pull qwen3:4b
   ```
2. Create a virtual environment and install packages:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install openai python-dotenv
   ```
3. Create a `.env` file:
   ```
   BASE_URL=http://localhost:11434/v1
   API_KEY=ollama
   MODEL_NAME=qwen3:4b
   SYSTEM_PROMPT=You are a helpful assistant.
   ```

## Run

```bash
python simple_ai_assistant.py
```

Type `exit`, `quit` or `bye` to stop.

## Files

- `simple_ai_assistant.py`: the chat loop and tool handling
- `tools.py`: the tools the model can call
- `NOTES.md`: how it all works
