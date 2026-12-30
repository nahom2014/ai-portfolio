import re
import time
import unicodedata

from ask import answer_from
from search import embed_questions, search_by_embedding

# Claude Haiku 5.5, in dollars for 1 million tokens
INPUT_PRICE = 0.10
OUTPUT_PRICE = 0.50

# (question, sections that have the answer, words that must be in the answer)
# "a|b" means a or b. An empty list of sections means the documents do not have the answer.
PRACTICE = [
    ("パスワードを何回間違えるとロックされますか？", ["4. アカウントロック"], ["5"]),
    ("パスワードは最低何文字必要ですか？", ["3. パスワードの規則"], ["10"]),
    ("How long do you keep daily backups?", ["2. バックアップ"], ["30"]),
    ("定期メンテナンスは何曜日ですか？", ["4. 定期メンテナンス"], ["水曜"]),
    ("What is the HTTP status of E-203?", ["4. エラーコード"], ["409"]),
    ("予約を取り消すAPIのIDは何ですか？", ["2. エンドポイント一覧"], ["API-103"]),
    ("What is the maximum number of nights for one booking?", ["3. 予約登録の入力チェック"], ["10"]),
    ("How much is breakfast for an adult?", ["2. 朝食の料金"], ["1500"]),
    ("What is the hotel's phone number?", [], []),
    ("駐車場の料金はいくらですか？", [], []),
]

# Do not use these to improve the bot. They show how it does on questions it has never seen.
EXAM = [
    ("My server was hit by a cyberattack and all files were erased. What should I do now?",
     ["2. バックアップ", "5. 障害時の連絡"], ["backup|15"]),
    ("I went to lunch and now I have to log in again. Why?", ["5. セッション"], ["60"]),
    ("What are the rules for a new password?", ["3. パスワードの規則"], ["10", "letter|alphabet", "number|digit"]),
    ("ログインできなくなりました。どうすればいいですか？", ["4. アカウントロック"], ["30|管理者"]),
    ("E-202が返ってきました。原因は何ですか？", ["4. エラーコード"], ["見つから"]),
    ("The API is slow, about 5 seconds per request. Will anyone be told?", ["3. 監視"], ["mail|notif|alert"]),
    ("Can I stay for two weeks?", ["3. 予約登録の入力チェック"], ["10"]),
    ("नाश्ता कितने बजे तक मिलता है?", ["1. 朝食の時間"], ["10|१०|दस"]),
    ("夕食はいくらですか？", [], []),
    ("Can I pay by credit card?", [], []),
]


def simplify(text: str) -> str:
    """Make "１,500" and "1500" the same, so only the fact is compared."""
    return unicodedata.normalize("NFKC", text).replace(",", "").lower()


def language(text: str) -> str:
    if re.search(r"[ぁ-んァ-ヶ]", text):
        return "Japanese"
    if re.search(r"[\u0900-\u097F]", text):
        return "Hindi or Nepali"
    return "English"


def find_problems(question, expected, facts, sections, reply) -> list[str]:
    problems = []
    if not expected:
        if reply.result.found or reply.used:
            problems.append("made up an answer")
    else:
        if not any(found.section in expected for found in sections):
            problems.append("R: the search did not find the section")
        if not any(found.section in expected for found in reply.used):
            problems.append("G: Claude did not name the right source")
        answer = simplify(reply.result.answer)
        for fact in facts:
            if not any(simplify(option) in answer for option in fact.split("|")):
                problems.append(f"G: the answer does not contain {fact}")
    if language(question) != language(reply.result.answer):
        problems.append("G: the answer is in the wrong language")
    return problems


def run(name: str, tests: list) -> None:
    print(f"\n===== {name} =====")
    correct = input_tokens = output_tokens = 0
    seconds = []
    embeddings = embed_questions([question for question, _, _ in tests])
    for (question, expected, facts), embedding in zip(tests, embeddings):
        sections = search_by_embedding(embedding)

        start = time.perf_counter()
        reply = answer_from(question, sections)
        seconds.append(time.perf_counter() - start)
        input_tokens += reply.input_tokens
        output_tokens += reply.output_tokens

        problems = find_problems(question, expected, facts, sections, reply)
        correct += not problems
        print("NG " if problems else "OK ", question)
        print("    ", reply.result.answer)
        for problem in problems:
            print("     ->", problem)

    cost = (input_tokens * INPUT_PRICE + output_tokens * OUTPUT_PRICE) / 1_000_000
    print(f"\n{name}: {correct}/{len(tests)} correct")
    print(f"Cost for 100 questions: ${cost / len(tests) * 100:.4f}")
    print(f"Time for Claude's answer: {sum(seconds) / len(seconds):.1f}s average, {max(seconds):.1f}s slowest")


run("PRACTICE", PRACTICE)
run("EXAM", EXAM)