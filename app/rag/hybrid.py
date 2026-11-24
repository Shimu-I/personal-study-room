"""
hybrid.py
---------
Keyword help for the vector search. Pure Python, no database, easy to test.

Why: embeddings find passages with a similar MEANING, but they can miss exact
names, numbers and rare terms ("BERT-base", "Table 3", "p < 0.05"). A word match
finds those. Using both and merging the two rankings gives the model better
excerpts to read. This costs almost nothing, so it runs on every question.

How the merge works (Reciprocal Rank Fusion):
    every candidate gets a score  1/(60 + rank_in_vector_list) + 1/(60 + rank_in_keyword_list)
    and the best scores win. A passage that is good in BOTH lists rises to the top.
"""

import re

STOPWORDS = frozenset("""
a about above after again all also am an and any are as at be because been before being below between both
but by can could did do does doing down during each few for from further had has have having he her here hers
him his how i if in into is it its just me more most my no nor not of off on once only or other our out over
own same she should so some such than that the their them then there these they this those through to too
under until up very was we were what when where which while who whom why will with would you your
explain describe tell give show list summarize summarise compare define please
""".split())

RRF_K = 60


def tokens(text: str) -> list:
    """Lower-case word pieces. Keeps things like bert-base, 0.05 and p53 together."""
    return re.findall(r"[a-z0-9][a-z0-9.\-_']*[a-z0-9]|[a-z0-9]", text.lower())


def query_terms(query: str, limit: int = 6) -> list:
    """
    The words of the question worth searching for exactly: not stop words,
    at least 3 characters (or a number), longest / rarest-looking first.
    """
    seen, terms = set(), []
    for tok in tokens(query):
        if tok in STOPWORDS or tok in seen:
            continue
        if len(tok) < 3 and not any(ch.isdigit() for ch in tok):
            continue
        seen.add(tok)
        terms.append(tok)
    # numbers and long words are the most specific, so they go first
    terms.sort(key=lambda t: (not any(ch.isdigit() for ch in t), -len(t)))
    return terms[:limit]


def term_variants(term: str) -> list:
    """The database text search is case-sensitive, so try a few common spellings."""
    out = [term, term.capitalize(), term.upper()]
    return list(dict.fromkeys(out))


def coverage(text: str, terms: list) -> float:
    """Share of the question's terms that appear in a passage (0 to 1)."""
    if not terms:
        return 0.0
    words = set(tokens(text))
    lowered = text.lower()
    hit = sum(1 for t in terms if t in words or t in lowered)
    return hit / len(terms)


def _key(chunk: dict):
    return (chunk["book"], chunk["page_start"], chunk["page_end"], chunk["text"][:80])


def fuse(vector_hits: list, keyword_hits: list, terms: list, n_results: int) -> list:
    """
    Merges the vector ranking and the keyword ranking.

    vector_hits   best first, from the embedding search
    keyword_hits  passages that contain some of the terms (any order)
    terms         the question's terms (see query_terms)
    """
    candidates = {}
    for chunk in vector_hits + keyword_hits:
        candidates.setdefault(_key(chunk), dict(chunk))
    if not candidates:
        return []

    worst = max([c.get("distance", 1.0) for c in vector_hits] or [1.0])
    vector_rank = {_key(c): i for i, c in enumerate(vector_hits)}
    keys = list(candidates)

    # keyword ranking: more of the question's terms found = better; ties keep vector order
    cov = {k: coverage(candidates[k]["text"], terms) for k in keys}
    by_keyword = sorted(keys, key=lambda k: (-cov[k], vector_rank.get(k, len(vector_hits))))
    keyword_rank = {k: i for i, k in enumerate(by_keyword)}

    scores = {}
    for k in keys:
        score = 1.0 / (RRF_K + vector_rank.get(k, len(vector_hits) + len(keyword_hits)))
        if cov[k] > 0:                       # a passage with no matching word gets no keyword credit
            score += 1.0 / (RRF_K + keyword_rank[k])
        scores[k] = score

    best = sorted(keys, key=lambda k: -scores[k])[:n_results]
    result = []
    for k in best:
        chunk = candidates[k]
        chunk.setdefault("distance", worst)
        result.append(chunk)
    return result
