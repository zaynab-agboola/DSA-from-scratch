"""String search from scratch: naive search, Rabin-Karp and multi-pattern Rabin-Karp.

All functions count (possibly overlapping) occurrences of a pattern in a text.
Rabin-Karp uses a rolling hash, so moving the window one character to the
right costs O(1) instead of re-hashing all m characters.
"""
from __future__ import annotations

import re
from typing import Dict, List

BASE = 256              # alphabet size used by the hash (byte values)
PRIME = 1_000_000_007   # large prime keeps hash collisions (spurious hits) rare


def normalize_text(raw: str) -> str:
    """Lowercase the text and replace everything that is not a letter by a space.

    Replacing punctuation by spaces keeps word boundaries intact, so that
    "sense," and "sense." are both found as the word "sense".
    """
    return re.sub(r"[^a-z]+", " ", raw.lower()).strip()


def naive_search(text: str, pattern: str) -> int:
    """Count occurrences by comparing the pattern at every shift. O(n * m) worst case."""
    n, m = len(text), len(pattern)
    if m == 0 or m > n:
        return 0
    count = 0
    for i in range(n - m + 1):          # n - m + 1 shifts, including the last window
        j = 0
        while j < m and text[i + j] == pattern[j]:
            j += 1
        if j == m:
            count += 1
    return count


def _hash(s: str, base: int = BASE, prime: int = PRIME) -> int:
    h = 0
    for ch in s:
        h = (h * base + ord(ch)) % prime
    return h


def rabin_karp(text: str, pattern: str, base: int = BASE, prime: int = PRIME) -> int:
    """Count occurrences with a rolling hash. Expected O(n + m)."""
    n, m = len(text), len(pattern)
    if m == 0 or m > n:
        return 0
    high = pow(base, m - 1, prime)      # weight of the character leaving the window
    p_hash = _hash(pattern, base, prime)
    w_hash = _hash(text[:m], base, prime)
    count = 0
    for i in range(n - m + 1):
        # A hash match is only a candidate: verify to rule out collisions.
        if w_hash == p_hash and text[i:i + m] == pattern:
            count += 1
        if i < n - m:
            w_hash = ((w_hash - ord(text[i]) * high) * base + ord(text[i + m])) % prime
    return count


def multi_pattern_rabin_karp(text: str, words: List[str], whole_words: bool = True,
                             base: int = BASE, prime: int = PRIME) -> Dict[str, int]:
    """Count several patterns in a single pass over the text.

    All patterns are cut to the length M of the shortest one. Their prefix
    hashes are stored in a dictionary, so each window is checked against every
    pattern at once. A hash hit is then verified against the full pattern.

    With whole_words=True a match only counts if it is not part of a longer
    word, e.g. "sense" is not counted inside "nonsense" or "senseless".
    """
    counts = {w: 0 for w in words}
    if not text or not words:
        return counts
    M = min(len(w) for w in words)
    n = len(text)
    if M == 0 or M > n:
        return counts

    high = pow(base, M - 1, prime)
    prefix_groups: Dict[int, List[str]] = {}
    for w in words:
        prefix_groups.setdefault(_hash(w[:M], base, prime), []).append(w)

    w_hash = _hash(text[:M], base, prime)
    for i in range(n - M + 1):
        if w_hash in prefix_groups:
            for w in prefix_groups[w_hash]:
                end = i + len(w)
                if end > n or text[i:end] != w:
                    continue
                if whole_words:
                    left_ok = i == 0 or not text[i - 1].isalpha()
                    right_ok = end == n or not text[end].isalpha()
                    if not (left_ok and right_ok):
                        continue
                counts[w] += 1
        if i < n - M:
            w_hash = ((w_hash - ord(text[i]) * high) * base + ord(text[i + M])) % prime
    return counts
