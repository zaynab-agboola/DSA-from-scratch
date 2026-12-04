# Data Structures & Algorithms from Scratch

Classic data structures and string-search algorithms implemented in plain Python, with tests and a benchmark on full-length novels.

## Contents

### Skip list ([`src/skiplist.py`](src/skiplist.py))

A probabilistic, ordered key–value structure. Each key is promoted to the next level with probability ½ (a coin toss), which gives:

| Operation | Expected time |
|---|---|
| `get`, `put`, `remove` | O(log n) |
| `min` | O(1) |
| `max`, `pred`, `succ` | O(log n) |
| Space | O(n): about 2n nodes in expectation |

The space bound follows from a geometric series: level *i* holds n·(½)ⁱ nodes in expectation, so the total is n·Σ(½)ⁱ = 2n. By the union bound, the probability of having at least *j* levels is at most n / 2ʲ⁻¹, which keeps the height at O(log n) with high probability.

### String search ([`src/string_search.py`](src/string_search.py))

| Function | Idea | Time |
|---|---|---|
| `naive_search` | Compare the pattern at every shift | O(n·m) worst case |
| `rabin_karp` | Rolling hash, so sliding the window costs O(1); verify on hash match | O(n + m) expected |
| `multi_pattern_rabin_karp` | Hash every pattern's prefix once, then find all patterns in a **single pass** over the text | O(n + total pattern length) expected |

Implementation details:

- A large prime modulus (10⁹ + 7) keeps hash collisions rare, and every hash match is verified, so collisions never produce wrong counts.
- `whole_words=True` counts *sense* as a word but not inside *nonsense* or *senseless*.
- `normalize_text` lowercases the text and turns punctuation into spaces, so "sense," and "sense." are both found.

## Tests

```bash
pip install -r requirements.txt
python -m pytest
```

The tests cover:
- the skip list against Python's `dict` over 3,000 random operations
- `pred` and `succ`
- string search against a regex reference on 200 random texts
- overlapping matches, a match at the very end of the text, and whole-word counting

## Benchmark

```bash
python benchmarks/benchmark_search.py
```

The benchmark:
- downloads *Moby-Dick* and *Sense and Sensibility* from Project Gutenberg
- times naive search against Rabin-Karp
- answers the classic exercise question: does "sense" occur more often than "sensibility" and "sensible" combined?
- saves the timing chart to `figures/benchmark.png`

## Repository structure

```
src/          skiplist.py, string_search.py
tests/        pytest test suites
benchmarks/   timing script on Project Gutenberg novels
figures/      benchmark output
```

## Tools

Python, pytest, Matplotlib

## Context

Exercises from *Data Structures and Algorithms*, MSc Computational Science, Freie Universität Berlin. I wrote the implementations, then refactored them into a tested package. The refactoring:
- fixed an off-by-one error that skipped the last window
- replaced full re-hashing with a true rolling hash
- added whole-word matching
