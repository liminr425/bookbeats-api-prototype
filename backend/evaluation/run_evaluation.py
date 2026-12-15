import json
import sys
from datetime import datetime, timezone
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent

sys.path.insert(0, str(BACKEND_DIR))

from app.services.gemini import generate_soundtrack

EVALUATION_DIR = Path(__file__).resolve().parent
CASES_FILE = EVALUATION_DIR / "cases.json"
RESULTS_FILE = EVALUATION_DIR / (
    f"evaluation_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
)

def ask_rating(question):
    while True:
        try:
            rating = int(input(question))
            if 1 <= rating <= 5:
                return rating
        except ValueError:
            pass

        print("Please enter a number from 1 to 5.")

def evaluate_case(case, index):
    print("\n" + "=" * 60)
    print(f"CASE {index}: {case['book_title']}")
    print(f"Mood: {case['mood']} | Intensity: {case['intensity']}/100")
    print("=" * 60)

    result = {
        "book_title": case["book_title"],
        "book_author": case["book_author"],
        "mood": case["mood"],
        "intensity": case["intensity"],
        "status": "failed",
    }

    try:
        soundtrack = generate_soundtrack(
            book_title=case["book_title"],
            book_author=case["book_author"],
            mood=case["mood"],
            intensity=case["intensity"],
        )

        songs = [
            {
                "title": song.title,
                "artist": song.artist,
                "reason": song.reason,
            }
            for song in soundtrack.songs
        ]

        unique_songs = {
            (song["title"].casefold(), song["artist"].casefold())
            for song in songs
        }

        structural_validity = (
            len(songs) == 10
            and len(unique_songs) == 10
            and all(
                song["title"].strip()
                and song["artist"].strip()
                and len(song["reason"]) >= 10
                for song in songs
            )
        )

        result.update({
            "status": "completed",
            "structural_validity": structural_validity,
            "song_count": len(songs),
            "unique_song_count": len(unique_songs),
            "songs": songs,
            "overall_explanation": soundtrack.overall_explanation,
        })

        print("\nGenerated songs:")
        for number, song in enumerate(songs, start=1):
            print(f"\n{number}. {song['title']} — {song['artist']}")
            print(f"   Reason: {song['reason']}")

        print("\nOverall explanation:")
        print(soundtrack.overall_explanation)

        print("\nRate the generated soundtrack.")
        print("1 = Poor, 2 = Below average, 3 = Acceptable,")
        print("4 = Good, 5 = Excellent.")

        result["relevance_rating"] = ask_rating(
            "How relevant are the songs to the book and requested mood? (1-5): "
        )

        result["explanation_rating"] = ask_rating(
            "How meaningful and specific are the explanations? (1-5): "
        )

    except Exception as error:
        result["error"] = str(error)
        print(f"\nEvaluation failed: {error}")

    return result

def main():
    with open(CASES_FILE, "r", encoding="utf-8") as file:
        cases = json.load(file)

    results = []

    for index, case in enumerate(cases, start=1):
        results.append(evaluate_case(case, index))

    completed = [
        result for result in results
        if result["status"] == "completed"
    ]

    structurally_valid = [
        result for result in completed
        if result["structural_validity"]
    ]
    

    relevance_ratings = [
        result["relevance_rating"] for result in completed
        if "relevance_rating" in result
    ]

    explanation_ratings = [
        result["explanation_rating"] for result in completed
        if "explanation_rating" in result
    ]

    summary = {
        "evaluation_date": datetime.now(timezone.utc).isoformat(),
        "total_cases": len(cases),
        "completed_cases": len(completed),
        "structurally_valid_cases": len(structurally_valid),
        "structural_validity_rate": (
            round(len(structurally_valid) / len(completed) * 100, 2)
            if completed else 0
        ),
        "service_availability_rate": (
            round(len(completed) / len(cases) * 100, 2)
            if cases else 0
        ),
        "average_relevance_rating": (
            round(sum(relevance_ratings) / len(relevance_ratings), 2)
            if relevance_ratings else None
        ),
        "average_explanation_rating": (
            round(sum(explanation_ratings) / len(explanation_ratings), 2)
            if explanation_ratings else None
        ),
        "results": results,
    }

    with open(RESULTS_FILE, "w", encoding="utf-8") as file:
        json.dump(summary, file, indent=2, ensure_ascii=False)

    print("\n" + "=" * 60)
    print("AI EVALUATION SUMMARY")
    print("=" * 60)
    print(f"Cases completed: {len(completed)}/{len(cases)}")
    print(
        f"Structural validity: "
        f"{summary['structural_validity_rate']}%"
    )
    print(
        f"Service availability: "
        f"{summary['service_availability_rate']}%"
    )
    print(
        f"Average relevance: "
        f"{summary['average_relevance_rating']}/5"
    )
    print(
        f"Average explanation quality: "
        f"{summary['average_explanation_rating']}/5"
    )
    print(f"\nDetailed results saved to: {RESULTS_FILE}")

if __name__ == "__main__":
    main()