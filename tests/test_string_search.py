import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from string_search import (multi_pattern_rabin_karp, naive_search,  # noqa: E402
                           normalize_text, rabin_karp)


def reference_count(text, pattern):
    """Count overlapping occurrences with a regex lookahead."""
    return len(re.findall(f"(?={re.escape(pattern)})", text))


def test_match_at_very_end_is_found():
    assert naive_search("abcwhale", "whale") == 1
    assert rabin_karp("abcwhale", "whale") == 1


def test_overlapping_matches():
    assert naive_search("aaaa", "aa") == 3
    assert rabin_karp("aaaa", "aa") == 3


def test_edge_cases():
    assert rabin_karp("", "a") == 0
    assert rabin_karp("abc", "") == 0
    assert naive_search("ab", "abc") == 0


def test_random_texts_agree_with_reference():
    rng = random.Random(0)
    for _ in range(200):
        text = "".join(rng.choice("ab ") for _ in range(rng.randint(0, 60)))
        pattern = "".join(rng.choice("ab") for _ in range(rng.randint(1, 4)))
        expected = reference_count(text, pattern)
        assert naive_search(text, pattern) == expected
        assert rabin_karp(text, pattern) == expected


def test_multi_pattern_whole_words():
    text = normalize_text("Sense, nonsense and senseless sensibility; a sensible sense.")
    counts = multi_pattern_rabin_karp(text, ["sense", "sensibility", "sensible"])
    assert counts == {"sense": 2, "sensibility": 1, "sensible": 1}


def test_multi_pattern_substrings():
    text = normalize_text("nonsense sensed")
    counts = multi_pattern_rabin_karp(text, ["sense"], whole_words=False)
    assert counts == {"sense": 2}
