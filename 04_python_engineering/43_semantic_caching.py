import sqlite3
import json

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

DB_PATH = "semantic_cache.db"


def initialize_cache():

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS semantic_cache (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT NOT NULL,
            embedding TEXT NOT NULL,
            answer TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()

def store_response(query, embedding, answer):

    connection = sqlite3.connect(DB_PATH)

    cursor = connection.cursor()

    # Convert NumPy embedding into JSON string
    embedding_json = json.dumps(embedding.tolist())

    cursor.execute("""
        INSERT INTO semantic_cache (query, embedding, answer)
        VALUES (?, ?, ?)
    """, (query, embedding_json, answer))

    connection.commit()
    connection.close()

    print("Response stored in semantic cache.")

# Load embedding model
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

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


r"""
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