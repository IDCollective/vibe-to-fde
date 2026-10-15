from score import score

_CACHE = {}
HITS = 0


def cached_score(text: str) -> int:
    global HITS
    if text in _CACHE:
        HITS += 1
        return _CACHE[text]
    _CACHE[text] = score(text)
    return _CACHE[text]
