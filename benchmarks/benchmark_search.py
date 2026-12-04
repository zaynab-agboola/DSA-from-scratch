"""Benchmark naive search vs Rabin-Karp on full novels from Project Gutenberg.

Usage:
    python benchmarks/benchmark_search.py

Downloads Moby-Dick (#2701) and Sense and Sensibility (#161) once into data/,
then reports counts and run times and saves figures/benchmark.png.
"""
import sys
import time
import urllib.request
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from string_search import (multi_pattern_rabin_karp, naive_search,  # noqa: E402
                           normalize_text, rabin_karp)

BOOKS = {
    "moby_dick": "https://www.gutenberg.org/cache/epub/2701/pg2701.txt",
    "sense_and_sensibility": "https://www.gutenberg.org/cache/epub/161/pg161.txt",
}


def load_book(name: str) -> str:
    path = ROOT / "data" / f"{name}.txt"
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        print(f"Downloading {name} ...")
        urllib.request.urlretrieve(BOOKS[name], path)
    return normalize_text(path.read_text(encoding="utf-8"))


def timed(func, *args, repeats=3):
    best = float("inf")
    for _ in range(repeats):
        t0 = time.perf_counter()
        result = func(*args)
        best = min(best, time.perf_counter() - t0)
    return result, best


def main():
    moby = load_book("moby_dick")
    print(f"Moby-Dick: {len(moby):,} characters after cleaning")

    rows = []
    for pattern in ["whale", "white whale", "call me ishmael"]:
        c_naive, t_naive = timed(naive_search, moby, pattern)
        c_rk, t_rk = timed(rabin_karp, moby, pattern)
        assert c_naive == c_rk, "both algorithms must agree"
        rows.append((pattern, c_rk, t_naive, t_rk))
        print(f"{pattern!r:18} count={c_rk:5d}  naive={t_naive:.3f}s  rabin-karp={t_rk:.3f}s")

    sense = load_book("sense_and_sensibility")
    words = ["sense", "sensibility", "sensible"]
    counts = multi_pattern_rabin_karp(sense, words, whole_words=True)
    print("\nSense and Sensibility (whole words):", counts)
    others = counts["sensibility"] + counts["sensible"]
    winner = "'sense'" if counts["sense"] > others else "'sensibility' + 'sensible'"
    print(f"'sense' = {counts['sense']}, 'sensibility' + 'sensible' = {others} -> {winner} occurs more often")

    labels = [r[0] for r in rows]
    x = range(len(rows))
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.bar([i - 0.2 for i in x], [r[2] for r in rows], width=0.4, label="Naive", color="#9aa3a0")
    ax.bar([i + 0.2 for i in x], [r[3] for r in rows], width=0.4, label="Rabin-Karp", color="#0d7680")
    ax.set_xticks(list(x), labels)
    ax.set_ylabel("Run time (s), best of 3")
    ax.set_title("String search on Moby-Dick")
    ax.legend(frameon=False)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    out = ROOT / "figures" / "benchmark.png"
    fig.savefig(out, dpi=150)
    print(f"\nSaved {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
