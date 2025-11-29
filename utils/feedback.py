import re

def compute_metrics(answer):
    filler_words = ["um", "uh", "like", "you know", "actually", "basically"]
    filler_count = sum(answer.lower().count(w) for w in filler_words)

    word_count = len(answer.split())
    unique_words = len(set(answer.split()))
    vocab_diversity = round(unique_words / word_count, 2) if word_count else 0

    return {
        "word_count": word_count,
        "unique_words": unique_words,
        "vocab_diversity": vocab_diversity,
        "filler_count": filler_count
    }

def extract_llm_scores(text):
    scores = {}

    clarity = re.search(r"Clarity score:\s*(\d+)", text, re.I)
    coherence = re.search(r"Coherence score:\s*(\d+)", text, re.I)
    vocab = re.search(r"Vocabulary diversity:\s*(\d+)", text, re.I)
    filler = re.search(r"Filler word frequency:\s*(\w+)", text, re.I)

    if clarity:
        scores["clarity"] = int(clarity.group(1))
    if coherence:
        scores["coherence"] = int(coherence.group(1))
    if vocab:
        scores["vocab"] = int(vocab.group(1))

    if filler:
        level = filler.group(1).lower()
        mapping = {"low": 10, "medium": 5, "high": 1}
        scores["filler"] = mapping.get(level, 5)

    return scores