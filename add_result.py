"""Add a result code from listening_test.html to ratings.csv and participants.csv.

Run: python3 add_result.py
"""
import re

from listening_test import HERE, PARTICIPANTS, QUESTIONS, RATINGS, append, gold_msi_row, read


def main():
    files = [row["file"] for row in read(HERE / "predictions.csv")]
    code = input("Paste the result code: ").strip()
    match = re.fullmatch(rf"(w[0-9a-f]{{6}})-([1-7]{{{len(QUESTIONS)}}})-([1-7]{{{len(files)}}})", code)
    if not match:
        raise SystemExit("That is not a complete result code. Nothing was saved.")
    participant, answers, ratings = match.groups()
    if participant in {row["participant"] for row in read(RATINGS)}:
        raise SystemExit(f"{participant} is already saved. Nothing was added.")
    for file, rating in zip(files, ratings):
        append(RATINGS, participant=participant, file=file, rating=rating)
    append(PARTICIPANTS, participant=participant, **gold_msi_row(map(int, answers)))
    print(f"Saved {participant}.")


if __name__ == "__main__":
    main()
