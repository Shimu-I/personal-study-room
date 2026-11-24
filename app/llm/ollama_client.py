"""
ollama_client.py
-----------------
A thin, dependency-light wrapper around Ollama's local REST API
(http://localhost:11434). We use plain `requests` calls instead of the
official `ollama` Python package so it's easy to read and debug for
anyone new to the project.

Ollama's two relevant endpoints:
  GET  /api/tags   -> lists models already pulled onto this machine
  POST /api/chat    -> sends a conversation, returns (or streams) a reply

None of these functions raise raw exceptions up to the UI — they return
structured results so chat_ui.py can show a friendly message instead of
crashing the app.
"""

import json
import requests

from app.config import (
    OLLAMA_HOST,
    DEFAULT_MODEL,
    REQUEST_TIMEOUT,
    NUM_CTX,
    MAX_ANSWER_TOKENS,
    KEEP_ALIVE,
)


def check_ollama_status() -> dict:
    """
    Checks whether the Ollama server is reachable at all.

    Returns:
        {"running": True}  if Ollama responded
        {"running": False, "error": "..."} if it did not
    """
    try:
        response = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=5)
        response.raise_for_status()
        return {"running": True}
    except requests.exceptions.ConnectionError:
        return {
            "running": False,
            "error": (
                "Can't reach Ollama at localhost:11434. "
                "Is Ollama installed and running? Try: `ollama serve`"
            ),
        }
    except requests.exceptions.Timeout:
        return {"running": False, "error": "Ollama took too long to respond."}
    except Exception as e:
        return {"running": False, "error": f"Unexpected error: {e}"}


def get_installed_models() -> list:
    """Returns a list of model names currently pulled on this machine."""
    try:
        response = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=5)
        response.raise_for_status()
        data = response.json()
        return [m["name"] for m in data.get("models", [])]
    except Exception:
        return []


def is_model_available(model_name: str = DEFAULT_MODEL) -> bool:
    """
    Checks if the given model (or a matching tag) has been pulled.
    Ollama sometimes reports tags like 'qwen2.5:3b' vs 'qwen2.5:3b-q4_0',
    so we match on the model name being a prefix, not an exact string.
    """
    installed = get_installed_models()
    return any(name.startswith(model_name) for name in installed)


def stream_chat_response(messages: list, system_prompt: str, model: str = DEFAULT_MODEL,
                         max_tokens: int = None, temperature: float = 0.3):
    """
    Streams a chat response from Ollama, one small text chunk at a time.
    This is a generator — use it with `st.write_stream()` in Streamlit,
    or a plain `for chunk in stream_chat_response(...)` loop.

    Parameters:
        messages (list): prior conversation, e.g.
            [{"role": "user", "content": "hi"},
             {"role": "assistant", "content": "hello!"}]
        system_prompt (str): instructions prepended as the "system" role
        model (str): which Ollama model tag to use

    Yields:
        str chunks of the assistant's reply as they arrive.

    On failure, yields a single friendly error string instead of raising,
    so a broken connection never crashes the Streamlit app.
    """
    payload = {
        "model": model,
        "messages": [{"role": "system", "content": system_prompt}] + messages,
        "stream": True,
        # Keep the model in RAM between questions (avoids cold-start lag)
        "keep_alive": KEEP_ALIVE,
        "options": {
            # Explicit context window so long prompts are not silently
            # truncated from the front (see config.py for the story)
            "num_ctx": NUM_CTX,
            # Cap answer length — each token costs real time on a CPU
            "num_predict": max_tokens or MAX_ANSWER_TOKENS,
            # Lower temperature = more faithful to the retrieved text
            "temperature": temperature,
        },
    }

    try:
        with requests.post(
            f"{OLLAMA_HOST}/api/chat",
            json=payload,
            stream=True,
            timeout=REQUEST_TIMEOUT,
        ) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if not line:
                    continue
                chunk = json.loads(line.decode("utf-8"))
                # Ollama sends {"message": {"content": "..."}, "done": false}
                # per line, and a final line with "done": true.
                content_piece = chunk.get("message", {}).get("content", "")
                if content_piece:
                    yield content_piece
                if chunk.get("done"):
                    break

    except requests.exceptions.ConnectionError:
        yield (
            "⚠️ Couldn't reach Ollama. Make sure it's installed and running "
            "(`ollama serve`), then try again."
        )
    except requests.exceptions.Timeout:
        yield "⚠️ Ollama took too long to respond. Try a shorter question or check your CPU load."
    except requests.exceptions.HTTPError as e:
        if e.response is not None and e.response.status_code == 404:
            yield (
                f"⚠️ Model `{model}` isn't pulled yet. Run: `ollama pull {model}`"
            )
        else:
            yield f"⚠️ Ollama returned an error: {e}"
    except Exception as e:
        yield f"⚠️ Unexpected error talking to Ollama: {e}"


def complete_text(prompt: str, system_prompt: str = "You are a helpful study assistant.",
                  model: str = DEFAULT_MODEL, max_tokens: int = 200, temperature: float = 0.3) -> str:
    """
    One question in, one finished answer out (no streaming to the screen).
    Used for short jobs such as writing a flashcard. Returns "" if Ollama failed.
    """
    text = ""
    for piece in stream_chat_response([{"role": "user", "content": prompt}], system_prompt,
                                      model=model, max_tokens=max_tokens, temperature=temperature):
        text += piece
    return "" if text.startswith("⚠️") else text.strip()
