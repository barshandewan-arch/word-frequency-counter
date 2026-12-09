
text = input("Type something here: ")


text = text.lower()

words_list = text.split()

clean_words = []
for word in words_list:

    clean_word = ''
    for char in word:
        if char.isalpha():
            clean_word += char
        else:
            break # Stop adding symbols
    clean_words.append(clean_word)

word_count = {}
for word in clean_words:
    # If word exists, add 1 to its count. Else, set it to 1.
    if word in word_count:
        word_count[word] += 1
    else:
        word_count[word] = 1
print("\n--- Word Frequency Counter ---")
for word, count in sorted(word_count.items(), key=lambda x: x[1], reverse=True):
    print(f"Word: {word} | Count: {count}")

# Find the TOP most common words
top_words = sorted(word_count.items(), key=lambda x: x[1], reverse=True)[:5]

print("\n--- Top 5 Most Frequent Words ---")
for word, count in top_words:
    print(f"{word}: {count}")