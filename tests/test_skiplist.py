import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from skiplist import Skiplist  # noqa: E402


def test_empty_list():
    s = Skiplist()
    assert s.min() is None and s.max() is None
    assert s.get(1) is None
    assert s.remove(1) is False


def test_against_python_dict():
    rng = random.Random(42)
    s, ref = Skiplist(), {}
    for _ in range(3000):
        k = rng.randint(0, 300)
        op = rng.random()
        if op < 0.6:
            s.put(k, f"v{k}")
            ref[k] = f"v{k}"
        else:
            assert s.remove(k) == (k in ref)
            ref.pop(k, None)
        assert s.get(k) == ref.get(k)
    keys = sorted(ref)
    assert s.min() == ref[keys[0]]
    assert s.max() == ref[keys[-1]]


def test_put_updates_existing_key():
    s = Skiplist()
    s.put(5, "a")
    s.put(5, "b")
    assert s.get(5) == "b"


def test_pred_and_succ():
    s = Skiplist()
    for k in [10, 20, 30]:
        s.put(k, k)
    assert s.pred(20) == 10
    assert s.succ(20) == 30
    assert s.pred(10) is None
    assert s.succ(30) is None
    assert s.pred(25) == 20 and s.succ(25) == 30
