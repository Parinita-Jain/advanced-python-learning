import sqlite3
import json
import time

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

DB_PATH = "semantic_cache.db"

CACHE_TTL_SECONDS = 7 * 24 * 60 * 60

# Load embedding model
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")


def initialize_cache():

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS semantic_cache (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT NOT NULL,
            embedding TEXT NOT NULL,
            answer TEXT NOT NULL,
            created_at REAL NOT NULL
        )
    """)

    cursor.execute("""
            CREATE TABLE IF NOT EXISTS cache_metadata (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)

    cursor.execute("PRAGMA table_info(semantic_cache)")
    
    columns = [column[1] for column in cursor.fetchall()]

    if "created_at" not in columns:
        cursor.execute("""
            ALTER TABLE semantic_cache
            ADD COLUMN created_at REAL
        """)
        print("created_at column added.")
    else:
        print("created_at column already exists.")

    connection.commit()
    connection.close()



def check_knowledge_base_version(current_version):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT value
        FROM cache_metadata
        WHERE key = ?
    """, ("knowledge_base_version",))

    result = cursor.fetchone()

    if result is None:

        cursor.execute("""
            INSERT INTO cache_metadata (key, value)
            VALUES (?, ?)
        """, ("knowledge_base_version", current_version))

        print("Initial knowledge-base version recorded.")

    elif result[0] != current_version:

        cursor.execute("DELETE FROM semantic_cache")

        cursor.execute("""
            UPDATE cache_metadata
            SET value = ?
            WHERE key = ?
        """, (current_version, "knowledge_base_version"))

        print("Knowledge base changed!")
        print("Old semantic cache cleared.")

    else:

        print("Knowledge base unchanged. Existing cache retained.")

    connection.commit()
    connection.close()

def find_similar_response(query_embedding, similarity_threshold=0.55):

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        SELECT query, embedding, answer, created_at
        FROM semantic_cache
    """)

    rows = cursor.fetchall()

    connection.close()

    if not rows:
        print("Cache is empty.")
        return None

    current_time = time.time()

    valid_rows = [
        row for row in rows
        if row[3] is not None
        and current_time - row[3] <= CACHE_TTL_SECONDS
    ]

    if not valid_rows:
        print("All cache entries have expired.")
        return None

    cached_embeddings = [
        json.loads(row[1])
        for row in valid_rows
    ]

    similarities = cosine_similarity(
        [query_embedding],
        cached_embeddings
    )[0]

    best_index = int(similarities.argmax())

    best_similarity = float(similarities[best_index])

    print("Closest cached query:", valid_rows[best_index][0])
    print("Similarity:", round(best_similarity, 4))

    if best_similarity >= similarity_threshold:

        print("Semantic Cache HIT")

        return valid_rows[best_index][2]

    print("Semantic Cache MISS")

    return None



def store_response(query, embedding, answer):

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    embedding_json = json.dumps(embedding.tolist())

    created_at = time.time()

    cursor.execute("""
        SELECT id FROM semantic_cache
        WHERE query = ?
    """, (query,))

    existing_record = cursor.fetchone()

    if existing_record:

        cursor.execute("""
            UPDATE semantic_cache
            SET embedding = ?, answer = ?, created_at = ?
            WHERE id = ?
        """, (embedding_json, answer, created_at, existing_record[0]))

        print("Existing cache entry updated.")

    else:

        cursor.execute("""
            INSERT INTO semantic_cache
            (query, embedding, answer, created_at)
            VALUES (?, ?, ?, ?)
        """, (query, embedding_json, answer, created_at))

        print("New response stored in semantic cache.")

    connection.commit()
    connection.close()


def main():

    question_1 = "How often should employees change their passwords?"

    question_2 = "What is the password rotation frequency?"

    question_3 = "How many days of annual leave are available?"

    # Generate embeddings
    embedding_1 = model.encode([question_1])
    embedding_2 = model.encode([question_2])
    embedding_3 = model.encode([question_3])

    # Compare embeddings
    similarity_12 = cosine_similarity(
        embedding_1, embedding_2
    )[0][0]

    similarity_13 = cosine_similarity(
        embedding_1, embedding_3
    )[0][0]

    print("Embedding shape:", embedding_1.shape)

    print("\nQuestion 1 vs Question 2:",
        round(float(similarity_12), 4))

    print("Question 1 vs Question 3:",
        round(float(similarity_13), 4))


    initialize_cache()

    # Original question and its cached answer
    original_query = "How often should employees change their passwords?"

    original_answer = "Employees should change their passwords every 90 days."

    # Generate embedding for the original question
    original_embedding = model.encode(original_query)

    # Store the original question and answer
    store_response(
        original_query,
        original_embedding,
        original_answer
    )

    # for aging query
    '''
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE semantic_cache
        SET created_at = ?
        WHERE query = ?
    """, (time.time() - (10 * 24 * 60 * 60), original_query))

    connection.commit()
    connection.close()

    #print("Test: Cache entry artificially aged by 10 days.")
    '''

    # New question with different wording
    #new_query = "How many days of annual leave are available?"
    new_query = "What is the password rotation frequency?"

    new_embedding = model.encode(new_query)

    '''
    connection = sqlite3.connect(DB_PATH)
    # for aging query
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE semantic_cache
        SET created_at = ?
        WHERE query = ?
    """, (time.time() - (10 * 24 * 60 * 60), original_query))

    connection.commit()
    connection.close()

    print("Test: Cache entry artificially aged by 10 days.")
    '''

    # Search semantic cache
    cached_answer = find_similar_response(new_embedding)

    if cached_answer:
        print("\nCached Answer:", cached_answer)
    else:
        print("\nNo suitable cached answer found.")
        
def get_query_embedding(query):    
    return model.encode(query)

if __name__ == "__main__":
    main()


r"""
uv run python 04_python_engineering/43_semantic_caching.py

What we're testing
- Question 1 vs Question 2: Different wording, similar meaning.
- Question 1 vs Question 3: Different wording and different meaning.
We expect the first pair to have a higher cosine similarity.
"""

r"""
sklearn.metrics.pairwise.cosine_similarity(X, Y) is designed to compare lists of multiple vectors all at once (for example, comparing 3 embeddings against 4 embeddings to get a 3 × 4 table of scores).
Even when you only pass 1 vector (embedding_1, shape (1, 384)) and 1 vector (embedding_3, shape (1, 384)), it still returns a 1 × 1 2D NumPy array:
python
result = cosine_similarity(embedding_1, embedding_3)
# result looks like: array([[0.8421]])
Use code with caution.
• result[0] grabs the first row: array([0.8421]) (still a 1D array)
• result[0][0] grabs the first element inside that row: 0.8421 (a plain float number)

"""

r"""
(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> python 04_python_engineering/43_semantic_caching.py  
Loading weights: 100%|████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 1907.43it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Embedding shape: (1, 384)

Question 1 vs Question 2: 0.572
Question 1 vs Question 3: 0.3462
(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> 
"""

r"""
Your semantic similarity experiment worked as expected.
Embeddings generated successfully
1. Understanding your results
Comparison	Cosine similarity	Interpretation
Password question vs password question (rephrased)	0.5720	More semantically similar
Password question vs annual leave question	0.3462	Less semantically similar

Your embedding shape is:
(1, 384)


This confirms that MiniLM generated one 384-dimensional embedding for each question.
2. An important observation
The first similarity score is 0.572, not 0.95 or 0.99.

That's perfectly possible. Semantic similarity scores depend on the wording, embedding model and context.

Do not assume that 0.80 is always the correct threshold. We'll need to experiment with thresholds and evaluate whether the cache returns appropriate answers.
3. Next step — Build the semantic cache
Now we'll combine three things:
1. SQLite — persist cached questions and answers.
2. MiniLM — convert questions into embeddings.
3. Cosine similarity — find previously cached questions with similar meanings.
The intended workflow:
New user question

Generate question embedding

Compare against stored question embeddings

Similar match
Return cached answer.


No match
Generate new answer and store it.




Step 2 — Prepare the SQLite database
Before writing the complete implementation, let's understand how we'll store embeddings.

SQLite doesn't have a native vector data type in our basic implementation.

We'll store each embedding as a JSON string in a TEXT column and convert it back into a NumPy array when retrieving it.

For example:

import json

embedding = model.encode(
    ["How often should employees change their passwords?"]
)[0]

stored_embedding = json.dumps(embedding.tolist())


"""

r"""
Because you passed a list of 1 string (["How often should..."]) into model.encode(...), 
the model returns a 2D array of shape (1, 384)—one row per input sentence:

Because you passed a list of 1 string (["How often should..."]) into model.encode(...), 
the model returns a 2D array of shape (1, 384)—one row per input sentence:

raw_output = model.encode(["How often should employees change their passwords?"])
# raw_output.shape -> (1, 384)  --> [[0.012, -0.045, ..., 0.089]]

embedding = raw_output[0]
# embedding.shape  -> (384,)    --> [0.012, -0.045, ..., 0.089]

f you pass the string directly without square brackets—model.encode("How often...")—
SentenceTransformers already returns a 1D (384,) array so you don't even need ``!)


Why .tolist() Is Needed Before json.dumps()

model.encode() returns a NumPy ndarray (containing np.float32 numbers), not a built-in Python list.
Python's built-in json module only knows how to serialize standard Python types (list, dict, str, int, float, bool, None). If you pass a NumPy array directly into json.dumps(embedding), Python immediately crashes with:
TypeError: Object of type ndarray is not JSON serializable
Calling .tolist() does two essential things at once:
1. Converts the NumPy ndarray into a standard Python list.
2. Converts every np.float32 value inside it into a standard Python float so json.dumps() can turn it into a JSON string for saving in a database or file.



"""

"""
43_semantic_caching.py

add--
import sqlite3
import json

then add initialize_cache() function to create the database and table if they don't exist.

Understand the table
Column	Purpose
id	Unique identifier for each cached entry
query	Original question
embedding	384-dimensional vector stored as JSON text
answer	Generated answer

Why do we need both query and embedding?
- query preserves the original question for reference.
- embedding allows us to compare the meaning of future questions.
- answer stores the response to reuse.
"""

r"""
Now we need to implement the function that stores a question, its embedding and its answer in SQLite.
Step 4 — Add store_response()
Add this function below initialize_cache():

Understand this line
embedding_json = json.dumps(embedding.tolist())



There are two conversions:
1. embedding.tolist() converts the NumPy array into a normal Python list.
2. json.dumps() converts that list into a JSON string that SQLite can store.
For retrieval, we'll reverse this process using json.loads() and numpy.array().

Your task: Add the function. Don't run the program yet.
"""

r"""
One small point: model.encode([question_1]) returns an array of shape (1, 384). For storing an individual embedding, we'll use model.encode(query), which returns a one-dimensional array of shape (384,).

Let's implement the next function.
Project 43 — Step 4: Retrieve a semantically similar cached answer
File: 04_python_engineering/43_semantic_caching.py

Add this function immediately after store_response():
"""

r"""
What this function does
1. Reads all cached queries, embeddings and answers from SQLite.
2. Converts stored JSON embeddings back into Python lists.
3. Compares the new query embedding against every cached embedding.
4. Finds the highest similarity score.
5. Returns the cached answer if the score meets the threshold.
Why 0.55? Your earlier paraphrase pair scored 0.572. So 0.55 is a provisional threshold for this experiment, 
not a production recommendation. We'll test it and examine the possibility of incorrect cache hits.

"""

r"""
After adding main --

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>uv run python 04_python_engineering/43_semantic_caching.py
Loading weights: 100%|█████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 1689.64it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Embedding shape: (1, 384)

Question 1 vs Question 2: 0.572
Question 1 vs Question 3: 0.3462
Response stored in semantic cache.
Closest cached query: How often should employees change their passwords?
Similarity: 0.572
Semantic Cache HIT

Cached Answer: Employees should change their passwords every 90 days.

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""

"""
Item	Result	Meaning
Embedding dimensions	384	Each question is represented by 384 numbers
Original vs paraphrased question	0.572	Similar enough to cross our 0.55 threshold
Original vs annual leave question	0.3462	Less semantically similar
Cache result	HIT	Cached answer returned without calling an LLM

One important observation about your code: every time you run the script, it inserts the original question again. This will create duplicate cache entries over repeated runs. We'll fix that later.

"""

r"""
Project 43 — Step 7: Prevent duplicate cache entries
Currently, every execution inserts the original question again. Over time, your SQLite database will accumulate duplicate records.

Let's modify store_response() so that:
- If the query already exists, update its embedding and answer.
- Otherwise, insert a new record.
Replace your existing store_response() function with this:
"""

r"""
Why this matters: Running the same script repeatedly will now update the existing entry instead of inserting another copy.
"""

r"""
Output-
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Embedding shape: (1, 384)

Question 1 vs Question 2: 0.572
Question 1 vs Question 3: 0.3462
Existing cache entry updated.
Closest cached query: How often should employees change their passwords?
Similarity: 0.3462
Semantic Cache MISS

No suitable cached answer found.

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>

"""

r"""
Your duplicate-prevention logic is working.
What your output confirms
1. Existing cache entry updated — SQLite found the original query and updated that record instead of inserting another one.
2. Similarity = 0.3462 — the annual-leave question is not sufficiently similar to the password question.
3. Semantic Cache MISS — the system correctly refused to return the password answer.
The Hugging Face warning is harmless.
"""
"""
Understand an important limitation
Your current semantic cache uses only the similarity score to decide whether to reuse an answer.

Consider this:
- Cached question: "How often should employees change their passwords?"
- New question: "Can employees change their passwords every 30 days?"
These questions are semantically similar, but their intent and expected answers may differ.

A semantic cache can therefore return an incorrect answer even when similarity is high.

Before we improve it, one question:

Why do you think semantic caching can be risky in a company policy RAG system?
"""
r"""

There are actually two related problems:
1. Semantic similarity risk: Two questions may have similar wording but require different answers.
2. Stale cache risk: Suppose the company changes its password policy from 90 days to 60 days. Your cache may still return the old 90-day answer.
For a production RAG system, semantic caching should ideally consider:
- Similarity threshold.
- Document or policy version.
- User permissions and access controls.
- Cache expiry or invalidation when source documents change.
Project 43 — Step 9: One final improvement
Let's add a simple cache expiry mechanism using a timestamp.

This will teach you how to prevent old cached answers from remaining valid indefinitely.

We'll add a created_at column to the SQLite table and later reject expired entries.

Before proceeding: Are you comfortable with the reason for cache expiry, or would you like a practical example first?
"""

r"""
No problem. Let's understand cache expiry with a practical example before writing any code.
1. What is cache expiry?
Imagine your company has this password policy:
January 1 — Original policy

Question: How often should employees change their passwords?

Answer: Every 90 days.
Cached
March 1 — Policy updated

The company changes the password policy to every 60 days.
New policy
March 5 — Employee asks the same question

Your semantic cache finds the old question and returns:

"Employees should change their passwords every 90 days."
Incorrect — stale answer
The problem is that the cache doesn't automatically know the company has changed its policy.
2. How does cache expiry help?
We assign a lifetime to every cached answer.

For example, suppose we set the cache expiry to 7 days.
Day	Behaviour
Day 1	Answer is generated and cached
Day 3	Similar question arrives; cached answer is reused
Day 7	Cached answer reaches its expiry
Day 8	Cache rejects the expired answer and generates a fresh one
This is called TTL — Time To Live.

The basic logic is:
New question arrives

Find similar cached question

Is the cached answer still within its TTL?
YES

Return cached answer
NO

Treat as cache miss; generate fresh answer
3. Is TTL enough for a RAG system?
Not always.

Suppose a policy changes today, but the cache has a 7-day TTL. The old answer could still be returned for the next 7 days.

A better production approach is to invalidate affected cache entries immediately when the underlying document changes. TTL is an additional safety mechanism.

Remember these distinctions:
- Semantic similarity checks whether two questions are related.
- TTL checks whether a cached answer is too old.
- Cache invalidation removes entries when their underlying information changes.
Quick understanding check
Suppose the cache has a TTL of 7 days. An answer was cached 10 days ago, and a very similar question arrives now.

What should the system do?
A. Return the cached answer because similarity is high.
B. Reject the expired entry and generate a fresh answer.
C. Increase the similarity threshold.
Submit
"""

r"""
The cached answer is 10 days old, while its TTL is only 7 days. Therefore, the cache entry has expired.

The system should:
1. Reject the expired cached answer.
2. Treat the request as a cache miss.
3. Retrieve fresh information from the RAG knowledge base.
4. Generate a new answer using the LLM.
5. Store the new answer with a fresh timestamp.
One important distinction: expiry does not necessarily mean the answer is incorrect. It means we no longer trust it enough to reuse without checking.
Project 43 — Step 10: Add timestamps to SQLite
Let's implement TTL now.

First, we need to modify the SQLite table to store when each answer was cached.

In initialize_cache(), replace your existing table definition with:
"""

r"""
created_at will store the timestamp when the cache entry is created.

We'll use Python's time.time() to generate this timestamp.

Important: SQLite's CREATE TABLE IF NOT EXISTS does not modify an existing table. Since you already created semantic_cache.db, this change alone will not add the new column.

So, before running anything, add this import at the top:

created_at will store the timestamp when the cache entry is created.

We'll use Python's time.time() to generate this timestamp.

Important: SQLite's CREATE TABLE IF NOT EXISTS does not modify an existing table. Since you already created semantic_cache.db, this change alone will not add the new column.

So, before running anything, add this import at the top:
import time
Then tell me when done. I'll guide you through safely adding the column to your existing database without losing your cached entries.

"""

r"""
Good. Now we need to update your existing SQLite database because CREATE TABLE IF NOT EXISTS will not add a new column to a table that already exists.
Step 11 — Add created_at to the existing table
Inside initialize_cache(), immediately after the existing CREATE TABLE statement, add:
"""

r"""
Your initialize_cache() should now:
1. Create the table if it doesn't exist.
2. Check whether created_at exists.
3. Add it only if necessary.
Do not delete your database file. We want to preserve the existing cached entries.

Make this change and tell me when done.
"""

r"""
Now let's update store_response() so that every new or updated cache entry records its creation time.
Step 12 — Store the timestamp
Replace your existing store_response() function with this version:

"""

r"""
What's new?
created_at = time.time()



This records the current Unix timestamp (seconds since January 1, 1970).

We store it in SQLite along with the answer.

Your task: Replace the function and tell me when done. Next, we'll make find_similar_response() reject expired entries using a 7-day TTL.

"""
"""
Now we'll implement the actual TTL check.
Project 43 — Step 13: Reject expired cache entries
We'll set the TTL to 7 days.

In your existing find_similar_response() function, make the following changes.

1. Add this constant near the top of your file, after DB_PATH:
"""

"""
Understand the important logic
current_time - row[3] <= CACHE_TTL_SECONDS



- current_time = current timestamp.
- row[3] = timestamp when the answer was cached.
- Their difference = age of the cached entry.
- If age is within seven days, the entry is valid.
Notice that we filter expired entries before calculating semantic similarity.

One detail: this code ignores expired entries but doesn't physically delete them from SQLite. We can add cleanup later.

Your task: Update the constant and function. Don't run the script yet. Tell me when done, and we'll test both valid and expired cache entries.
"""

r"""

Now let's test whether the TTL mechanism works.
Step 14 — Test a valid cache entry
First, in main(), change the test query back to the paraphrased password question:
new_query = "What is the password rotation frequency?"



Keep the original query and answer unchanged.

Run:
uv run python 04_python_engineering/43_semantic_caching.py


Expected result
- Existing cache entry updated with the current timestamp.
- Similarity approximately 0.572.
- Semantic Cache HIT.
- Cached answer returned.
Note: Older database entries with a NULL timestamp will be ignored. Our store_response() call updates the original entry with a fresh timestamp before lookup.

Run it and share the output. Next, we'll deliberately expire an entry to test the TTL mechanism.
"""

r"""
Embedding shape: (1, 384)

Question 1 vs Question 2: 0.572
Question 1 vs Question 3: 0.3462
created_at column already exists.
Existing cache entry updated.
Closest cached query: How often should employees change their passwords?
Similarity: 0.572
Semantic Cache HIT

Cached Answer: Employees should change their passwords every 90 days.

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>

"""

"""
Excellent! Valid cache — HIT


Your TTL implementation is working for a non-expired entry.

The output confirms:
- created_at column exists.
- Existing cache entry was updated with a fresh timestamp.
- Similarity is 0.572, above the threshold of 0.55.
- The cached answer was returned successfully.
Step 15 — Test an expired cache entry
Now let's deliberately make the cached entry older than seven days.

In main(), immediately after store_response() and before find_similar_response(), temporarily add:
"""
r"""

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>uv run python 04_python_engineering/43_semantic_caching.py
Loading weights: 100%|█████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 1599.54it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Embedding shape: (1, 384)

Question 1 vs Question 2: 0.572
Question 1 vs Question 3: 0.3462
created_at column already exists.
Existing cache entry updated.
Test: Cache entry artificially aged by 10 days.
Test: Cache entry artificially aged by 10 days.
All cache entries have expired.

No suitable cached answer found.

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""

r"""
Excellent! Your TTL test passed. The semantic cache correctly rejected an expired entry even though the query was semantically similar.
TTL validation successful
Understanding the output
Existing cache entry updated.
Test: Cache entry artificially aged by 10 days.
All cache entries have expired.
No suitable cached answer found.
This confirms that:
1. The cache entry was initially updated.
2. We artificially moved its timestamp back by 10 days.
3. The TTL check identified that it exceeded the 7-day limit.
4. The system rejected the cached answer.
One small cleanup
Your output prints this twice:
Test: Cache entry artificially aged by 10 days.
You probably have the print statement in two places. Remove one.

Also, remove the temporary SQL block that artificially ages the entry. It was only for testing.
Project 43 — Where we stand
You've now implemented:
Feature	Status
Generate 384-dimensional embeddings	Done
Calculate cosine similarity	Done
Store embeddings in SQLite	Done
Retrieve semantically similar answers	Done
Similarity threshold	Done
Prevent duplicate query entries	Done
Cache expiry using TTL	Done
Next: Integrate semantic caching with RAG
This is the important part.

Currently, Project 43 works independently. We'll connect it to your Project 37 RAG pipeline.

The intended flow will be:
User query

Generate query embedding

Check semantic cache
Cache HIT

Return cached answer
Cache MISS

Run RAG retrieval and LLM generation
Store fresh answer in cache

Only after successful generation
One important production consideration: cache reuse must also account for changes to source documents and user permissions. TTL alone cannot guarantee that an answer remains valid.

Next step: We'll integrate this into Project 37 without disturbing your existing RAG implementation.
"""

r"""
ok. also after cache expiry it is doing what? and what about changes to source documents?
Good questions. These are two important aspects of building a reliable RAG system. Let's distinguish what your current implementation does from what we need to add.

1. What happens after cache expiry?
In our current Project 43 implementation, when a cached answer expires:

find_similar_response() filters out the expired entry.

It returns None.

Your main() prints No suitable cached answer found.

Nothing else happens currently. We haven't connected the cache to the RAG pipeline yet.

Once integrated, the flow will be:

User asks a question

Semantic cache lookup

Expired entry / Cache MISS
RAG retrieves relevant document chunks

LLM generates a fresh answer

Store new answer with current timestamp

Return fresh answer
So the expired answer is not returned. The RAG pipeline takes over and generates a fresh answer.

2. What happens when source documents change?
This is a more serious issue.

Imagine this scenario:

January 1 — Original document

Password policy: Change passwords every 90 days.

Answer cached: 90 days
January 3 — Document updated

New password policy: Change passwords every 60 days.

Source document changed
January 4 — User asks the same question

Semantic cache finds the old answer.

Potentially incorrect: 90 days
Even though the source document has changed, your current cache has no knowledge of that change.

Waiting for the seven-day TTL is not a good enough solution for important company policies.

3. How should we solve this?
There are three approaches worth understanding.

Approach

How it works

Suitability

TTL

Expire answers after a fixed duration

Additional safety

Cache invalidation

Clear affected cached answers when documents change

Very useful

Document versioning

Associate cached answers with the version of the source knowledge base

Strong production approach

My recommendation for our RAG project
Use a combination of:

A. Document versioning

Maintain a version identifier for your knowledge base.

For example:

Original knowledge base: v1

Updated knowledge base: v2

Store that version alongside every cached answer.

When a user asks a question, only reuse a cache entry if its knowledge-base version matches the current version.

B. Cache invalidation

When documents are updated, re-ingested or deleted, invalidate the affected cache entries.

For a small project, we can initially clear the entire semantic cache whenever the knowledge base changes. Later, we can implement document-specific invalidation.

C. TTL

Keep the seven-day TTL as an additional safeguard.

4. One important distinction
These mechanisms solve different problems:

Mechanism

Protects against

Similarity threshold

Reusing an answer for a different question

TTL

Reusing an old cached answer

Document versioning

Reusing an answer based on an outdated knowledge base

Cache invalidation

Continuing to reuse affected answers after source changes

Also, remember that cache invalidation must respect user permissions. An answer generated for one user's access rights must not be reused for another user who has different access.

5. What we'll implement next
I suggest this sequence:

Finish the semantic cache as a standalone module.

Integrate it with Project 37.

Add knowledge-base versioning.

Implement cache invalidation when source documents change.

Test that an expired or outdated cache entry triggers fresh RAG retrieval and generation.

This will give you a much more realistic understanding of semantic caching in production RAG systems.


"""

r"""
Great. We'll follow that sequence, one step at a time.

First, let's finish and clean up Project 43. Then we'll integrate semantic caching into Project 37, followed by document versioning and cache invalidation.

For now, remove the temporary code that artificially ages the cache entry. Keep the TTL implementation itself.

Once that's done, we'll proceed with the integration.
"""

r"""
Great. Project 43 is ready for integration.
Project 44 — Integrating semantic caching with RAG
We'll use your existing Project 37 — 37_langchain_rag_pipeline.py rather than duplicate the RAG implementation.

First, let's inspect its current structure so we integrate caching without disturbing your working code.

Step 1 — Open this file:
04_python_engineering/37_langchain_rag_pipeline.py
Please share the following functions from it:
- run_rag_query()
- initialize_vector_store()
- generate_answer()
We'll use these to decide exactly where the cache lookup and storage should happen.

We'll make the integration one change at a time and avoid unnecessary Groq API calls.
"""
r"""

Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Embedding shape: (1, 384)

Question 1 vs Question 2: 0.572
Question 1 vs Question 3: 0.3462
created_at column already exists.
New response stored in semantic cache.
Closest cached query: How often should employees change their passwords?
Similarity: 0.572
Semantic Cache HIT

Cached Answer: Employees should change their passwords every 90 days.
(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> 


"""

r"""
Step 2: Connect the semantic cache to Project 37
Before modifying Project 37, let's check its current structure.

Open 04_python_engineering/37_langchain_rag_pipeline.py and share these two sections:
1. The import statements at the top.
2. The complete run_rag_query() function.
We'll integrate the cache without changing your existing retrieval, prompt-building, or LLM-generation logic unnecessarily.
"""
r"""
Import Project 43 into Project 37
Your filename starts with a number (43_semantic_caching.py), so we cannot use a normal Python import statement.

1. Add this import to the top of 37_langchain_rag_pipeline.py:
from importlib import import_module



2. Immediately below your existing imports, add:
semantic_cache = import_module("43_semantic_caching")



This gives Project 37 access to these functions:
- semantic_cache.initialize_cache()
- semantic_cache.get_query_embedding(query)
- semantic_cache.find_similar_response(embedding)
- semantic_cache.store_response(query, embedding, answer)
Don't modify run_rag_query() yet.

Why this approach? Python's import_module() allows us to import a module whose filename begins with a number.
"""

r"""

**************************************************************************



(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> uv run python 04_python_engineering/43_semantic_caching.py
Loading weights: 100%|████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 1839.44it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Embedding shape: (1, 384)

Question 1 vs Question 2: 0.572
Question 1 vs Question 3: 0.3462
created_at column already exists.
Existing cache entry updated.
Closest cached query: How often should employees change their passwords?
Similarity: 0.572
Semantic Cache HIT

Cached Answer: Employees should change their passwords every 90 days.
(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> 

"""

r"""

The new cache_metadata table was created without errors (SQLite does not print a message when it creates a table).

One important point: you have added the table, but haven't added the check_knowledge_base_version() function yet. So automatic invalidation is not active.
Step 7.2 — Add the version-checking function
In 43_semantic_caching.py, add the following function immediately after initialize_cache():
"""
r"""
Now we'll connect the document fingerprint to the cache-version function.
Step 7.3 — Add the document fingerprint function
Open 37_langchain_rag_pipeline.py.

Add this function immediately after the configuration constants:


What does this detect?
Document change	Detected?
Edit an existing PDF	Yes
Edit a TXT file	Yes
Add a new document	Yes
Delete a document	Yes
Rename a document	Yes
No changes	No new version
The function reads the source files as bytes. It does not extract PDF text, split documents, or generate embeddings.

For now, just add and save this function. Don't run the application yet. Next, we'll connect it to main() so version checking happens before the semantic-cache lookup.


"""

