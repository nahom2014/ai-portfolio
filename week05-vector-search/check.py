from hybrid import combine, keyword_search
from search import embed_questions, search_by_embedding

# (question, words that must be in the correct text)
TESTS = [
    ("Can I bring my dog?", "Pets are welcome"),
    ("朝ごはんは何時ですか？", "Breakfast is served"),
    ("I will arrive early. Where can I leave my bags?", "keep your luggage"),
    ("What happens if I change my mind about the booking?", "cancel for free"),
    ("Where can I wash my clothes?", "coin laundry"),
    ("I don't eat meat. Is that OK?", "Vegetarian"),
    ("車で行きます。停める場所はありますか？", "Parking costs"),
    ("Can we celebrate my wife's birthday?", "誕生日"),
    ("क्या कमरे में इंटरनेट है?", "Wi-Fi"),
    ("How much is HP-302?", "HP-302"),
]

embeddings = embed_questions([question for question, _ in TESTS])

meaning_ok = 0
hybrid_ok = 0
in_top_3 = 0
for (question, expected), embedding in zip(TESTS, embeddings):
    by_meaning = [content for content, _ in search_by_embedding(embedding, limit=10)]
    by_hybrid = [content for content, _ in combine(by_meaning, keyword_search(question))]

    meaning_right = expected in by_meaning[0]
    hybrid_right = expected in by_hybrid[0]
    meaning_ok += meaning_right
    hybrid_ok += hybrid_right
    in_top_3 += any(expected in content for content in by_hybrid[:3])

    print(f"meaning {'OK ' if meaning_right else 'NG '} hybrid {'OK ' if hybrid_right else 'NG '} {question}")
    if not hybrid_right:
        print("   hybrid put this first:", by_hybrid[0])

print(f"\nMeaning only: {meaning_ok}/{len(TESTS)}   Hybrid: {hybrid_ok}/{len(TESTS)}")
print(f"Right text in hybrid's top 3: {in_top_3}/{len(TESTS)}")