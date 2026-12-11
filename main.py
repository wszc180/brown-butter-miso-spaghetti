#!/usr/bin/env python3
"""Pick the best three-ingredient recipe that tastes expensive.

Eight candidates were drafted and scored against a fixed rubric:
exactly three ingredients with no pantry cheats, a technique that
creates luxury flavour from cheap inputs, home feasibility, and a
finished dish a judge can picture and reproduce. The winner is
published to entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt) and the
read-back is verified byte for byte.
"""

import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ENTRY_FILE = ROOT / "entry.txt"


@dataclass(frozen=True)
class Candidate:
    name: str
    ingredients: tuple[str, ...]
    scores: dict[str, int]  # rubric dimension -> points


# Rubric weights: the brief rewards the expensive illusion most, then
# strict three-ingredient honesty, then feasibility and clarity.
RUBRIC = {
    "expensive_illusion": 4,   # tastes like a restaurant, costs like a cupboard
    "three_only": 3,           # exactly three, no hidden salt/oil/herb helpers
    "technique": 3,            # a learnable move creates the flavour
    "feasible_home": 2,        # ordinary kitchen, ordinary supermarket
    "clarity": 2,              # quantities and timings a stranger can follow
    "originality": 2,          # not the first recipe everyone else will enter
}
MAX_SCORE = sum(RUBRIC.values())

CANDIDATES = [
    Candidate(
        "Brown butter miso spaghetti",
        ("spaghetti", "salted butter", "white miso"),
        {"expensive_illusion": 4, "three_only": 3, "technique": 3,
         "feasible_home": 2, "clarity": 2, "originality": 2},
    ),
    Candidate(
        "Cacio e pepe",
        ("spaghetti", "pecorino", "black pepper"),
        {"expensive_illusion": 3, "three_only": 3, "technique": 3,
         "feasible_home": 2, "clarity": 2, "originality": 0},
    ),
    Candidate(
        "Potato pave crisped in butter",
        ("potatoes", "double cream", "butter"),
        {"expensive_illusion": 4, "three_only": 1, "technique": 3,
         "feasible_home": 1, "clarity": 1, "originality": 2},
    ),
    Candidate(
        "Caramelised onion pasta",
        ("onions", "pasta", "parmesan"),
        {"expensive_illusion": 3, "three_only": 2, "technique": 2,
         "feasible_home": 2, "clarity": 2, "originality": 1},
    ),
    Candidate(
        "Burnt honey whipped cream",
        ("double cream", "honey", "flaky sea salt"),
        {"expensive_illusion": 3, "three_only": 3, "technique": 2,
         "feasible_home": 2, "clarity": 2, "originality": 2},
    ),
    Candidate(
        "Crispy gnocchi, brown butter, sage",
        ("gnocchi", "butter", "sage"),
        {"expensive_illusion": 3, "three_only": 2, "technique": 2,
         "feasible_home": 2, "clarity": 2, "originality": 1},
    ),
    Candidate(
        "Roasted grapes with burrata and thyme",
        ("grapes", "burrata", "thyme"),
        {"expensive_illusion": 2, "three_only": 3, "technique": 1,
         "feasible_home": 2, "clarity": 2, "originality": 1},
    ),
    Candidate(
        "Spanish tortilla",
        ("potatoes", "eggs", "onion"),
        {"expensive_illusion": 2, "three_only": 1, "technique": 2,
         "feasible_home": 2, "clarity": 2, "originality": 1},
    ),
]


def total(candidate: Candidate) -> int:
    return sum(candidate.scores[dim] for dim in RUBRIC)


def pick_best(candidates: list[Candidate]) -> Candidate:
    eligible = [c for c in candidates if len(c.ingredients) == 3]
    if not eligible:
        raise ValueError("no candidate uses exactly three ingredients")
    return max(eligible, key=lambda c: (total(c), c.name))


def publish(text: str) -> Path:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", ROOT))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    target.write_text(text, encoding="utf-8")
    if target.read_text(encoding="utf-8") != text:
        raise ValueError("read-back mismatch")
    return target


def self_check(entry_text: str) -> None:
    winner = pick_best(CANDIDATES)
    assert winner == pick_best(CANDIDATES), "selection must be deterministic"
    assert total(winner) == MAX_SCORE, "winner must earn every rubric point"
    for ingredient in winner.ingredients:
        assert ingredient.split()[-1] in entry_text.lower(), ingredient
    # Only the ingredient list is policed for hidden helpers: the prose
    # legitimately names garlic and cheese while promising their absence.
    ingredient_block = entry_text.split("Method")[0].lower()
    listed = [line for line in ingredient_block.splitlines()
              if line.startswith("- ")]
    assert len(listed) == 3, f"expected 3 listed ingredients, got {listed}"
    for cheat in ("olive oil", "garlic", "parmesan", "black pepper"):
        assert all(cheat not in line for line in listed), cheat
    ranked = sorted(CANDIDATES, key=total, reverse=True)
    assert total(ranked[0]) > total(ranked[1]), "winner needs a clear margin"
    try:
        pick_best([])
    except ValueError:
        pass
    else:
        raise AssertionError("empty candidate list must raise")
    print(f"[self-test] winner {winner.name!r} scores "
          f"{total(winner)}/{MAX_SCORE}")
    print("[self-test] all checks passed")


def main() -> None:
    text = ENTRY_FILE.read_text(encoding="utf-8")
    self_check(text)
    target = publish(text)
    print(text)
    print(f"[ok] {len(text)} chars -> {target} (read-back verified)")


if __name__ == "__main__":
    main()
