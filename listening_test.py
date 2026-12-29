"""Listening test: rate how pleasant each sound is from 1 to 7.

Run: python3 listening_test.py
Saves to ratings.csv and participants.csv. If a test is stopped halfway,
run it again with the same participant number to continue.
"""
import csv
import random
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
RATINGS = HERE / "ratings.csv"
PARTICIPANTS = HERE / "participants.csv"

# Musical Training questions from the Gold-MSI (Müllensiefen et al., 2014),
# wording from https://shiny.gold-msi.org/gmsiconfigurator/
AGREE = ["Completely disagree", "Strongly disagree", "Disagree", "Neither agree nor disagree",
         "Agree", "Strongly agree", "Completely agree"]
QUESTIONS = [  # question, options worth 1 to 7 points, reversed
    ("I engaged in regular, daily practice of a musical instrument (including voice) for _ years.",
     ["0", "1", "2", "3", "4-5", "6-9", "10 or more"], False),
    ("At the peak of my interest, I practised my primary instrument for _ hours per day.",
     ["0", "0.5", "1", "1.5", "2", "3-4", "5 or more"], False),
    ("I have never been complimented for my talents as a musical performer.", AGREE, True),
    ("I have had formal training in music theory for _ years.",
     ["0", "0.5", "1", "2", "3", "4-6", "7 or more"], False),
    ("I have had _ years of formal training on a musical instrument (including voice) during my lifetime.",
     ["0", "0.5", "1", "2", "3-5", "6-9", "10 or more"], False),
    ("I can play _ musical instruments.", ["0", "1", "2", "3", "4", "5", "6 or more"], False),
    ("I would not consider myself a musician.", AGREE, True),
]


def read(path):
    if not path.exists():
        return []
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def append(path, **row):
    new = not path.exists()
    with open(path, "a", newline="") as f:
        rows = csv.DictWriter(f, row)
        if new:
            rows.writeheader()
        rows.writerow(row)


def ask(prompt, low, high, extra=()):
    while True:
        answer = input(prompt).strip().lower()
        if answer in extra or (answer.isdecimal() and low <= int(answer) <= high):
            return answer
        print(f"Please type a number from {low} to {high}.")


def rate(file):
    while True:
        subprocess.run(["afplay", HERE / "stimuli" / file], check=True)  # macOS only
        answer = ask("How pleasant? 1 (very unpleasant) to 7 (very pleasant), r = replay: ", 1, 7, ("r",))
        if answer != "r":
            return answer


def gold_msi_row(answers):
    """The score (7 to 49) and the raw answers."""
    answers = list(answers)
    score = sum(8 - a if reverse else a for a, (_, _, reverse) in zip(answers, QUESTIONS))
    return {"gold_msi": score, **{f"q{i}": a for i, a in enumerate(answers, 1)}}


def gold_msi():
    print("\nLast part: 7 questions about your musical background.")
    answers = []
    for i, (question, options, _) in enumerate(QUESTIONS, 1):
        print(f"\n{i}. {question}")
        for number, option in enumerate(options, 1):
            print(f"   [{number}] {option}")
        answers.append(int(ask("Type the number in brackets, 1 to 7: ", 1, 7)))
    return gold_msi_row(answers)


def main():
    files = [row["file"] for row in read(HERE / "predictions.csv")]
    participant = ask("Participant number: ", 1, 999)
    done = {row["file"] for row in read(RATINGS) if row["participant"] == participant}
    todo = [f for f in files if f not in done]
    random.shuffle(todo)

    if done:
        print(f"Participant {participant} has already rated {len(done)} of {len(files)} sounds.")
    else:
        print("\nThree practice sounds first. These ratings are not saved.")
        for file in random.sample(files, 3):
            rate(file)
        input("\nPractice done. Press Enter to start.")

    for i, file in enumerate(todo, 1):
        print(f"\nSound {i} of {len(todo)}")
        append(RATINGS, participant=participant, file=file, rating=rate(file))

    if participant not in {row["participant"] for row in read(PARTICIPANTS)}:
        append(PARTICIPANTS, participant=participant, **gold_msi())
    print("\nDone. Thank you!")


if __name__ == "__main__":
    main()
