"""Command-line interface for the Word Frequency Counter."""

from api.analyzer import analyze_text


def main() -> None:
    text = input("Type something here: ")
    result = analyze_text(text=text, top_n=5)

    print("\n--- Word Frequency Counter ---")
    if not result["all_words"]:
        print("No valid words found in the input text.")
        return

    for item in result["all_words"]:
        print(f"Word: {item['word']} | Count: {item['count']}")

    print("\n--- Top 5 Most Frequent Words ---")
    for item in result["top_words"]:
        print(f"{item['word']}: {item['count']}")


if __name__ == "__main__":
    main()
