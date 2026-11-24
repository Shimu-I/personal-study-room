"""
prompts.py
----------
Builds the system prompt (Explain Mode) and, separately, the augmented
user question that carries retrieved RAG context.

Design note (Phase 3.7): earlier versions stuffed retrieved excerpts
into the SYSTEM prompt. Two problems showed up in real use:

1. Small local models (this project defaults to Qwen2.5 3B) are
   unreliable at noticing instructions buried in a system prompt.
2. When the prompt is longer than the model's context window, Ollama
   silently drops the OLDEST tokens first — which is exactly where a
   system prompt lives. The model then answers as if it never saw any
   documents ("you haven't provided any text").

So now the system prompt only carries tone/identity (Explain Mode, short),
and the retrieved excerpts ride directly with the user's question, at the
END of the prompt where nothing can be truncated away.
"""

BASE_IDENTITY = (
    "You are the AI assistant inside 'Personal Study Room', a local study "
    "tool for AI/ML learners and researchers. Be accurate and concise. "
    "If you are not sure about something, say so honestly instead of "
    "guessing."
)

MODE_INSTRUCTIONS = {
    "Student": (
        "Explain in STUDENT mode: use simple, intuitive language. "
        "Prefer short bullet points over long paragraphs. Explain any "
        "jargon the first time you use it. Focus on building intuition, "
        "not exhaustive detail."
    ),
    "Professional": (
        "Explain in PROFESSIONAL mode: use correct technical terminology "
        "and a clear, structured explanation, as if writing documentation "
        "for a colleague. Assume the reader already knows the basics. "
        "Be precise and avoid over-simplifying."
    ),
    "Research": (
        "Explain in RESEARCH mode: be faithful to formal definitions and "
        "methodology. Include relevant technical details, assumptions, "
        "and caveats a researcher would care about. Where applicable, "
        "reference the underlying method or paper by name."
    ),
}


RESEARCH_INSTRUCTIONS = (
    "You are helping with academic papers. Always say WHICH paper a claim "
    "comes from (use the paper's file name). Never mix up details between "
    "papers. If a paper does not state something (dataset, metric, "
    "limitation), write 'not stated' instead of guessing."
)

DATASET_INSTRUCTIONS = (
    "You are a friendly data-science tutor. The user's data is described "
    "in a DATASET PROFILE (exact numbers computed by software). Use only "
    "those facts; never invent column names or numbers. Give practical, "
    "step-by-step advice with a short reason for each step. If the profile "
    "does not contain the answer, say so."
)

# Names shown in the "Explanation mode" selector (same order as above).
EXPLANATION_MODES = list(MODE_INSTRUCTIONS.keys())


def build_system_prompt(explanation_mode: str = "Student", module: str = "study_library") -> str:
    """Combines the base identity with the selected Explain Mode's tone
    (and, in Research Studio, the paper-handling rules)."""
    mode_instruction = MODE_INSTRUCTIONS.get(
        explanation_mode, MODE_INSTRUCTIONS["Student"]
    )
    prompt = f"{BASE_IDENTITY}\n\n{mode_instruction}"
    if module == "research_studio":
        prompt += f"\n\n{RESEARCH_INSTRUCTIONS}"
    elif module == "dataset_lab":
        prompt += f"\n\n{DATASET_INSTRUCTIONS}"
    return prompt


def _format_context(context_chunks: list) -> str:
    """
    Turns retrieved chunks into a numbered block. Example:

    [1] (Hands-On Machine Learning, Chapter 4, p.143):
    Overfitting occurs when a model memorizes...
    """
    parts = []
    for i, chunk in enumerate(context_chunks, start=1):
        if chunk["page_start"] == chunk["page_end"]:
            page_label = f"p.{chunk['page_start']}"
        else:
            page_label = f"pp.{chunk['page_start']}-{chunk['page_end']}"

        parts.append(
            f"[{i}] ({chunk['book']}, {chunk['chapter']}, {page_label}):\n{chunk['text']}"
        )
    return "\n\n".join(parts)


def build_augmented_user_message(user_question: str, context_chunks: list = None, module: str = "study_library") -> str:
    """
    Wraps the user's actual question with retrieved excerpts, framed so
    a small model can't miss them. This is what actually gets SENT to
    Ollama for the final turn — the original plain question is what
    stays in chat history/display/export (see chat_ui.py).

    If there's no context (no sources, or nothing relevant found),
    returns the question unchanged.
    """
    if not context_chunks:
        return user_question

    context_text = _format_context(context_chunks)
    what = "research paper(s)" if module == "research_studio" else "file(s)"
    return (
        f"The user uploaded {what}, and the excerpts below were retrieved "
        "from those files. Treat them as the actual content of the file(s) "
        "the user is asking about — not as something you're missing. "
        "Answer using ONLY this content; if it truly doesn't contain the "
        "answer, say so honestly. Do not reprint the excerpts verbatim.\n\n"
        f"--- EXCERPTS FROM THE USER'S FILE(S) ---\n{context_text}\n"
        "--- END EXCERPTS ---\n\n"
        f"The user's question: {user_question}"
    )


def build_dataset_user_message(user_question: str, profile: str = "") -> str:
    """Dataset Lab: the profile of the user's data goes next to the question."""
    if not profile:
        return user_question
    return (
        "DATASET PROFILE (computed from the user's uploaded data):\n"
        f"{profile}\n\n"
        "---\n"
        f"Question: {user_question}"
    )
