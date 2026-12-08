
import sqlite3
from pathlib import Path

# Store database alongside this Python file
DB_PATH = Path(__file__).resolve().with_name("response_cache.db")


def initialize_cache():

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS response_cache (
            query TEXT PRIMARY KEY,
            answer TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def get_cached_response(query):

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    query = query.strip().lower()

    cursor.execute(
        "SELECT answer FROM response_cache WHERE query = ?",
        (query,)
    )

    result = cursor.fetchone()

    connection.close()

    if result:
        print("Cache HIT")
        return result[0]

    print("Cache MISS")
    return None


def store_response(query, answer):

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    query = query.strip().lower()

    cursor.execute(
        "INSERT OR REPLACE INTO response_cache (query, answer) VALUES (?, ?)",
        (query, answer)
    )

    connection.commit()
    connection.close()


def main():

    initialize_cache()

    query = "How often should employees change their passwords?"

    answer = get_cached_response(query)

    if answer is None:

        print("Generating answer...")

        # Simulated LLM response
        answer = "Employees must change passwords every 90 days."

        store_response(query, answer)

    print("Answer:", answer)


if __name__ == "__main__":
    main()

r"""
3. Understand three important SQLite operations
Operation	Purpose
CREATE TABLE IF NOT EXISTS	Creates the cache table if it doesn't exist
SELECT	Retrieves a cached answer
INSERT OR REPLACE	Stores a new answer or updates an existing one
Notice this SQL statement:
SELECT answer FROM response_cache WHERE query = ?
The ? is a parameter placeholder. The query value is supplied separately, which is safer than inserting user input directly into SQL.
4. Your first test
Run:
python 04_python_engineering/42_persistent_caching.py
You should see:
Cache MISS
Generating answer...
Answer: Employees must change passwords every 90 days.
Then run the exact same command again. This time you should see:
Cache HIT
Answer: Employees must change passwords every 90 days.
Important: Don't delete response_cache.db between executions. That file is where the persistent data is stored.

Run the first test and share your output. We'll verify persistence across executions before moving on.
"""

r"""
Actual output--

(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> python 04_python_engineering/42_persistent_caching.py
Cache MISS
Generating answer...
Answer: Employees must change passwords every 90 days.
(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> 
"""

r"""
The first execution worked correctly.
SQLite database created
Your cache now has a persistent database file:

04_python_engineering/response_cache.db
Step 2 — Test persistence
Now run exactly the same command again, without changing the code:
python 04_python_engineering/42_persistent_caching.py
Expected output:
Cache HIT
Answer: Employees must change passwords every 90 days.
This time:
- The program starts afresh.
- The Python process has no previous dictionary in memory.
- SQLite retrieves the answer from the database on disk.
- No simulated generation takes place.
Share the second execution output.
"""

r"""
(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> python 04_python_engineering/42_persistent_caching.py
Cache HIT
Answer: Employees must change passwords every 90 days.
"""

r"""
Persistent caching verified


You've successfully demonstrated that SQLite retains cached answers even after the Python program terminates and restarts.
What you've learned
Feature	Python dictionary	SQLite cache
Stores query and answer	Yes	Yes
Survives program restart	No	Yes
Requires database	No	Yes
Suitable for persistent application cache	Limited	Yes

One important improvement
Your current SQLite implementation uses the original query as the key. We should apply the same normalisation we learned earlier:
query = query.strip().lower()



Apply this in both get_cached_response() and store_response() before executing SQL.

This prevents differences in letter casing and leading/trailing spaces from creating unnecessary cache entries.

Next: Semantic caching
Now we move to the more interesting part.

We'll use your existing embedding model:

sentence-transformers/all-MiniLM-L6-v2

It converts questions into numerical vectors, allowing us to compare their meanings.

For example:
- "How often should employees change their passwords?"
- "What is the password rotation frequency?"
These can have different text but similar embeddings.

We'll implement this step by step, initially without any Groq API calls.

Before proceeding: Do you understand how SQLite persistence differs from the Python dictionary cache?
"""

r"""
SQLite stores the data persistently on disk, whereas a Python dictionary stores it in process memory (RAM).

Even if you:
- Close the Python program.
- Restart your computer.
- Run the application again tomorrow.
The SQLite database will still contain the cached responses, unless you delete or modify the database.
Next: Stage 3 — Semantic caching
We'll now use embeddings to compare the meaning of questions rather than their exact wording.

We'll use your existing all-MiniLM-L6-v2 embedding model, so no new model installation or Groq API calls are required.
Step 1 — Understand the concept
Consider these questions:
Question A	Question B
How often should employees change their passwords?	What is the password rotation frequency?

The embedding model converts each question into a numerical vector of 384 dimensions.

We then calculate cosine similarity between the vectors.
- Similarity close to 1: highly similar meaning.
- Similarity close to 0: generally less similar.
- Similarity close to -1: opposite directions.
These are similarity scores, not percentages.

Before coding: Do you remember how embeddings and cosine similarity worked in Project 35? We can revise them briefly if needed.

"""

r"""
1. Text to embeddings — the correct sequence
There are two separate processes:

Process A — Tokenisation
- tiktoken converts text into tokens.
- These tokens are represented by token IDs.
- This is useful for measuring token counts and managing LLM context windows.
Process B — Embedding generation
- all-MiniLM-L6-v2 has its own tokenizer.
- It processes the input text and generates contextual representations.
- It produces a 384-dimensional sentence embedding.
So, we don't need to decode tiktoken tokens before passing text to MiniLM. The embedding model handles its own tokenisation.
2. Cosine similarity versus cosine distance
You correctly remembered that greater similarity means closer meaning.
Measurement	Interpretation
Cosine similarity close to 1	More similar
Cosine similarity close to 0	Less similar
Cosine distance close to 0	More similar
Cosine distance close to 1	Less similar

For cosine distance:
\[
\text{Cosine Distance}=1-\text{Cosine Similarity}
\]

Remember our ChromaDB implementation: lower cosine distance means a closer match.

Step 1 — Let's generate embeddings
Create a new file:

04_python_engineering/43_semantic_caching.py

Add this code:
"""