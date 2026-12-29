"""Compare the model with the ratings, one part per hypothesis.

Run: python3 analysis.py
"""
from statistics import StatisticsError, correlation, mean

from listening_test import HERE, PARTICIPANTS, RATINGS, read


def spearman(x, y):
    try:
        return correlation(x, y, method="ranked")
    except StatisticsError:  # too few values, or all values are the same
        return float("nan")


def fit(sounds, ratings):
    """Spearman between predicted smoothness (minus dissonance) and ratings. 1 = perfect fit."""
    return spearman([-float(s["dissonance"]) for s in sounds], [ratings[s["file"]] for s in sounds])


def main():
    sounds = read(HERE / "predictions.csv")
    people = {}
    for row in read(RATINGS):
        people.setdefault(row["participant"], {})[row["file"]] = int(row["rating"])
    people = {p: r for p, r in people.items() if len(r) == len(sounds)}
    if not people:
        raise SystemExit("No complete participants in ratings.csv yet.")
    average = {s["file"]: mean(r[s["file"]] for r in people.values()) for s in sounds}

    normal = [s for s in sounds if not s["interval"].startswith("stretched")]
    harmonic = [s for s in normal if s["timbre"] == "harmonic"]
    inharmonic = [s for s in normal if s["timbre"] == "inharmonic"]
    print(f"{len(people)} complete participants\n")

    print("H1 and H2: model fit on the 13 normal intervals (Spearman)")
    print(f"  harmonic    {fit(harmonic, average):.2f}")
    print(f"  inharmonic  {fit(inharmonic, average):.2f}")

    print("\nH2: mean rating, inharmonic timbre   normal  stretched")
    pairs = {"fourth": "05", "fifth": "07", "octave": "12"}
    for name, number in pairs.items():
        a = average[f"inharmonic_{number}.wav"]
        b = average[f"inharmonic_stretched_{name}.wav"]
        print(f"  {name:<33}  {a:.2f}    {b:.2f}")

    print("\nNot planned: mean over the 13 normal intervals   rating  dissonance")
    for name, group in {"harmonic": harmonic, "inharmonic": inharmonic}.items():
        rating = mean(average[s["file"]] for s in group)
        print(f"  {name:<46} {rating:.2f}    {mean(float(s['dissonance']) for s in group):.2f}")

    # Above 0 = prefers the normal intervals, below 0 = prefers the stretched ones
    scores = {r["participant"]: int(r["gold_msi"]) for r in read(PARTICIPANTS)}
    trained = [p for p in people if p in scores]
    preference = [mean(people[p][f"inharmonic_{number}.wav"] - people[p][f"inharmonic_stretched_{name}.wav"]
                       for name, number in pairs.items()) for p in trained]
    inharmonic_all = [s for s in sounds if s["timbre"] == "inharmonic"]
    fits = [fit(inharmonic_all, people[p]) for p in trained]
    training = [scores[p] for p in trained]
    print(f"\nH3: Spearman with Gold-MSI musical training ({len(trained)} participants)")
    print(f"  preference for normal intervals  {spearman(training, preference):.2f}")
    print(f"  model fit, inharmonic timbre     {spearman(training, fits):.2f}")


if __name__ == "__main__":
    main()
