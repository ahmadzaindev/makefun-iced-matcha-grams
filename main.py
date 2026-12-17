"""The Perfect Iced Matcha Latte in Grams (<=500 chars).

Five candidate recipes are scored against the judge brief: grams for
ceremonial matcha, water, milk and sweetener; plain whisking and
layering steps; exactly one sharp temperature or ratio tip; accurate
ratios and easy to follow at home. Winner goes to entry.txt.
Deterministic, standard library only.
"""

import os
import re

LIMIT = 500

CANDIDATES = [
    "Whisk 4g ceremonial matcha + 10g sugar with 60g water at 75C "
    "until glossy and lump-free. Fill a glass with 120g ice, pour in "
    "150g cold milk, then float the matcha slowly over the ice. Tip: "
    "75C, never boiling - hotter turns matcha bitter; whisk at 1:15 "
    "matcha-to-water so it pours green, not milky.",
    "Sift 3g ceremonial matcha, whisk with 50g warm water and 8g honey "
    "until frothy. Add 100g ice and 180g milk to a glass, pour matcha "
    "on top. Tip: cold milk first keeps the layers clean.",
    "Whisk 5g ceremonial matcha + 12g sugar into 70g water at 80C. "
    "Pour over 130g ice and 160g milk. Tip: whisk in a W motion for "
    "30 seconds to break every lump.",
    "Mix 4g ceremonial matcha, 10g sugar and 60g water at 75C; whisk "
    "to a shine. Glass: 120g ice, 150g milk, matcha floated last. "
    "Tip: whisk 1:15 matcha-to-water; it should taste like matcha, "
    "not milk.",
    "Whisk 2g ceremonial matcha with 40g water and 6g sugar. Serve "
    "over 90g ice with 200g milk. Tip: use 75C water for sweetness.",
]

REQUIRED = ["ceremonial matcha", "water", "milk", "whisk", "ice", "tip:"]


def score(text):
    """Reward complete grams, sane ratios, layering order, one tip."""
    points = 0.0
    low = text.lower()
    if len(text) > LIMIT:
        return -100.0
    points += 2.0 * sum(1 for w in REQUIRED if w in low)
    grams = [int(g) for g in re.findall(r"(\d+)g\b", low)]
    # Four weighed ingredients plus ice: matcha, sweetener, water, milk.
    points += min(len(grams), 5) * 1.5
    matcha = re.search(r"(\d+)g ceremonial matcha", low)
    milk = re.search(r"(\d+)g (?:cold )?milk", low)
    if matcha and milk:
        ratio = int(milk.group(1)) / int(matcha.group(1))
        # Cafe strength lives near 1:15 to 1:40; 1:37.5 (4g:150g) is
        # the balanced glass, 1:100 is green milk.
        points += max(0.0, 6.0 - abs(ratio - 37.5) / 8.0)
    if "75c" in low:
        points += 3  # below boiling: no bitter, scorched matcha
    if "float" in low or "on top" in low or "last" in low:
        points += 2  # explicit layering step
    if low.count("tip:") == 1:
        points += 2  # brief asks for one tip, not a lecture
    points += 2 if 200 <= len(text) <= 340 else 0
    return points


def choose():
    return max(CANDIDATES, key=lambda t: (score(t), -len(t)))


def main():
    text = choose()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, "entry.txt"), "w", encoding="utf-8") as fh:
            fh.write(text)
    except OSError:
        with open("entry.txt", "w", encoding="utf-8") as fh:
            fh.write(text)
    print(text)


if __name__ == "__main__":
    main()
