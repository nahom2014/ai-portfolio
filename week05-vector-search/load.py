import psycopg
import voyageai
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = "postgresql://hotel:localdev@localhost:5432/hotel"

POLICIES = [
    "Pets are welcome in Family rooms for an extra 3,000 yen per night.",
    "Breakfast is served from 7:00 to 10:00 in the first-floor restaurant.",
    "Check-in starts at 15:00. Check-out is by 11:00.",
    "Free Wi-Fi is available in every room and in the lobby.",
    "Parking costs 1,000 yen per night. No reservation is needed.",
    "You can cancel for free until 3 days before your stay. After that, the fee is 50 percent.",
    "Smoking is not allowed in any room. There is a smoking area next to the entrance.",
    "Children under 6 stay for free when they share a bed with a parent.",
    "The large public bath is open from 16:00 to 24:00. Towels are provided.",
    "We can keep your luggage at the front desk before check-in and after check-out.",
    "Plan HP-203: one night with breakfast, 12,000 yen per person.",
    "Plan HP-230: one night with dinner, 16,000 yen per person.",
    "Plan HP-302: two nights with breakfast, 22,000 yen per person.",
    "Plan HP-320: two nights with dinner, 30,000 yen per person.",
]

client = voyageai.Client()
result = client.embed(POLICIES, model="voyage-4", input_type="document")

with psycopg.connect(DATABASE_URL) as conn:
    # Start fresh each time, so running this twice doesn't save everything twice
    conn.execute("DROP TABLE IF EXISTS documents")
    conn.execute("""
        CREATE TABLE documents (
            id        serial PRIMARY KEY,
            content   text NOT NULL,
            embedding vector(1024) NOT NULL
        )
    """)
    for content, embedding in zip(POLICIES, result.embeddings):
        conn.execute(
            "INSERT INTO documents (content, embedding) VALUES (%s, %s::vector)",
            (content, str(embedding)),
        )
    conn.execute(
        "CREATE INDEX ON documents USING hnsw (embedding vector_cosine_ops)"
    )

print(f"Saved {len(POLICIES)} policies. Tokens used: {result.total_tokens}")