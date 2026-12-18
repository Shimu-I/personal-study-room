"""
config.py
---------
Central place for settings that other phases will also read from
(model name, host URL, etc). Keeping this in one file means changing
the model later is a one-line edit instead of hunting through the code.
"""

# The Ollama model tag we chat with by default.
# This matches the official tag from the Ollama model library:
#   ollama pull qwen2.5:3b
# (Ollama doesn't publish separate "base" models — qwen2.5:3b IS the
# instruct-tuned version, even without "-instruct" in the tag.)
# Shown in the sidebar footer so you always know which update you are running.
# (Matches the zip name: personal-study-room-v26-... -> "v26".)
APP_VERSION = "v26 · Phase 21"

DEFAULT_MODEL = "qwen2.5:3b"

# Where the local Ollama server listens. This is Ollama's default and
# almost never needs to change on a normal local install.
OLLAMA_HOST = "http://localhost:11434"

# How long (seconds) we wait for Ollama before giving up and showing
# a friendly error instead of freezing the UI.
REQUEST_TIMEOUT = 300

# --- Speed / quality tuning for a CPU-only laptop (Phase 3.7) ---

# Context window (in tokens) we ask Ollama to use. Ollama's own default
# is small (2048-4096) and SILENTLY drops the oldest text when a prompt
# is longer, which made the model "forget" the uploaded document. 4096
# fits 3 retrieved chunks + a short history + the question comfortably.
# Raising it costs RAM and speed; lowering it risks truncation.
NUM_CTX = 4096

# Hard cap on the length of one answer (tokens). On a CPU every token
# costs real time, so an unbounded answer is the other big source of
# "too slow". 600 tokens is roughly 400-450 words.
MAX_ANSWER_TOKENS = 600

# Keep the model loaded in RAM between questions. Without this, Ollama
# unloads it after 5 minutes and the next question pays a cold-start
# delay of several seconds.
KEEP_ALIVE = "30m"

# How many retrieved excerpts to send per question (each is ~450 words).
# Fewer = much faster on CPU. 3 is a good balance for a 3B model.
TOP_K_CHUNKS = 3

# Hybrid retrieval: meaning search (embeddings) + exact word search, merged.
# Helps with names, numbers and rare terms. Set to False to use meaning search only.
HYBRID_RETRIEVAL = True

# How many previous chat messages (not exchanges) to resend each turn.
# Old turns are mostly dead weight for a small model and slow it down.
MAX_HISTORY_MESSAGES = 4

# --- OCR for scanned PDFs (Phase 3.9) ---
# Needs the Tesseract program installed on Ubuntu:
#     sudo apt install tesseract-ocr
# (English is included. Other languages: sudo apt install tesseract-ocr-<code>,
#  e.g. tesseract-ocr-ben for Bangla, then set OCR_LANGUAGE = "eng+ben".)
OCR_LANGUAGE = "eng"

# Resolution used when a scanned page is turned into an image for OCR.
# 200 is a good speed/accuracy balance; 300 reads small print better but
# is roughly twice as slow on a CPU.
OCR_DPI = 200

# A page with fewer characters than this has no usable text layer, so it
# is sent to OCR.
OCR_MIN_CHARS = 20

# Safety cap: OCR costs ~1-3 seconds per page on a CPU. Pages beyond this
# in ONE file are skipped (the rest of the file is still indexed).
MAX_OCR_PAGES = 120

# --- Research Studio (Phase 5) ---
# Excerpts sent per question when asking across several papers. Each paper
# is guaranteed at least one excerpt (when there are this many papers or
# fewer), so a comparison question sees every paper. 4 excerpts is about
# the most a 3B model on a CPU can read inside NUM_CTX.
RESEARCH_TOP_K = 4


# --- About / footer (v18) ---
# Shown in the footer and on the About page only when you fill them in.
GITHUB_URL = "https://github.com/Shimu-I/personal-study-room"        # e.g. "https://github.com/<you>/personal-study-room"
AUTHOR_NAME = ""       # e.g. "Your Name"
