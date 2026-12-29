import math

import voyageai
from dotenv import load_dotenv

load_dotenv()
client = voyageai.Client()  # reads VOYAGE_API_KEY from .env

QUESTION = "Can I bring my dog?"

TEXTS = [
    "Pets are welcome in Family rooms.",
    "犬を連れて行けますか？",
    "Breakfast is served from 7 to 10.",
    "Check-out is at 11 in the morning.",
]


def similarity(a: list[float], b: list[float]) -> float:
    """Cosine similarity: closer to 1 means a more similar meaning."""
    dot = sum(x * y for x, y in zip(a, b))
    length_a = math.sqrt(sum(x * x for x in a))
    length_b = math.sqrt(sum(y * y for y in b))
    return dot / (length_a * length_b)


# One API call turns all the sentences into lists of numbers
result = client.embed([QUESTION] + TEXTS, model="voyage-4")
question_numbers = result.embeddings[0]
text_numbers = result.embeddings[1:]

print("Numbers per sentence:", len(question_numbers))
print("First 5 numbers:", question_numbers[:5])
print("Tokens used:", result.total_tokens)
print()
print("Question:", QUESTION)

scores = [(similarity(question_numbers, n), text) for n, text in zip(text_numbers, TEXTS)]
for score, text in sorted(scores, reverse=True):
    print(f"{score:.3f}  {text}")