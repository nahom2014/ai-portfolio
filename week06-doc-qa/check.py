import re
import unicodedata

from ask import answer_from
from search import embed_questions, search_by_embedding

# (question, section that has the answer, words that must be in the answer)
# None means the documents do not have the answer.
TESTS = [
    ("パスワードを何回間違えるとロックされますか？", "4. アカウントロック", "5"),
    ("パスワードは最低何文字必要ですか？", "3. パスワードの規則", "10"),
    ("How long do you keep daily backups?", "2. バックアップ", "30"),
    ("定期メンテナンスは何曜日ですか？", "4. 定期メンテナンス", "水曜"),
    ("What is the HTTP status of E-203?", "4. エラーコード", "409"),
    ("予約を取り消すAPIのIDは何ですか？", "2. エンドポイント一覧", "API-103"),
    ("What is the maximum number of nights for one booking?", "3. 予約登録の入力チェック", "10"),
    ("How much is breakfast for an adult?", "2. 朝食の料金", "1500"),
    ("What is the hotel's phone number?", None, None),
    ("駐車場の料金はいくらですか？", None, None),
]


def simplify(text: str) -> str:
    """Make "１,500" and "1500" the same, so only the fact is compared."""
    return unicodedata.normalize("NFKC", text).replace(",", "")


def is_japanese(text: str) -> bool:
    """Japanese sentences contain hiragana or katakana."""
    return re.search(r"[ぁ-んァ-ヶ]", text) is not None

embeddings = embed_questions([question for question, _, _ in TESTS])

correct = 0
for (question, section, fact), embedding in zip(TESTS, embeddings):
    sections = search_by_embedding(embedding)
    result, used = answer_from(question, sections)

    if section is None:
        problems = ["made up an answer"] if result.found or used else []
    else:
        problems = []
        if section not in [found.section for found in sections]:
            problems.append("R: the search did not find the section")
        if section not in [found.section for found in used]:
            problems.append("G: Claude did not name the right source")
        if fact not in simplify(result.answer):
            problems.append(f"G: the answer does not contain {fact}")

    if is_japanese(question) != is_japanese(result.answer):
        problems.append("G: the answer is in the wrong language")
    
    correct += not problems
    print("NG " if problems else "OK ", question)
    print("    ", result.answer)
    for problem in problems:
        print("     ->", problem)

print(f"\nCorrect: {correct}/{len(TESTS)}")