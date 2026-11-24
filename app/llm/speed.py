"""
speed.py
--------
A small speed test for the local model, so you can see how it performs on YOUR computer.

It asks the model to write about 80 words and measures
  * time to the first word  (includes loading the model if it was asleep)
  * words per second while it writes
Run it twice: the first run often includes the time to load the model into memory.
"""

import time

from app.llm.ollama_client import stream_chat_response

TEST_PROMPT = "Explain in about 80 words what a hash table is and why it is fast."
SYSTEM = "You are a clear and concise teacher."


def measure_speed(model: str) -> dict:
    """Returns {"ok", "first_word_s", "total_s", "words", "words_per_s", "error"}."""
    started = time.time()
    first = None
    text = ""
    for piece in stream_chat_response([{"role": "user", "content": TEST_PROMPT}], SYSTEM,
                                      model=model, max_tokens=140, temperature=0.2):
        if first is None:
            first = time.time() - started
        text += piece
    total = time.time() - started
    if first is None or text.startswith("⚠️"):
        return {"ok": False, "error": text.lstrip("⚠️ ").strip() or "No answer from Ollama."}
    words = len(text.split())
    writing = max(total - first, 0.001)
    return {"ok": True, "first_word_s": first, "total_s": total, "words": words,
            "words_per_s": words / writing if words > 1 else 0.0, "error": ""}


def verdict(result: dict) -> tuple:
    """(symbol+word, advice). A rough rule of thumb: people read about 4 words per second."""
    if not result.get("ok"):
        return "✕ Failed", result.get("error", "")
    wps, first = result["words_per_s"], result["first_word_s"]
    if wps >= 5:
        return "✓ Fast", "Answers will appear faster than you can read them."
    if wps >= 2:
        return "✓ Usable", "A little slower than reading speed. Fine for studying."
    return ("⚠ Slow",
            "Try a smaller model (for example `ollama pull qwen2.5:1.5b`, then choose it above), "
            "close other heavy programs, and run the test again. The first run also includes loading time"
            + (f" (this one took {first:.0f} s to the first word)." if first > 15 else "."))
