"""
from sentence_transformers import SentenceTransformer


def main():
    # Load the embedding model
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

    sentences = [
        "Employees can work from home two days a week.",
        "Staff members are allowed to work remotely twice weekly.",
        "The company provides medical insurance to employees."
    ]

    # Convert sentences into numerical vectors
    embeddings = model.encode(sentences)

    print("Number of sentences:", len(sentences))
    print("Embedding shape:", embeddings.shape)

    for index, sentence in enumerate(sentences):
        print(f"\nSentence {index + 1}: {sentence}")
        print("First 10 embedding values:")
        print(embeddings[index][:10])


if __name__ == "__main__":
    main()
"""
r"""
python .\04_python_engineering\35_text_embeddings.py
Loading weights: 100%|█████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 1169.67it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Number of sentences: 3
Embedding shape: (3, 384)

Sentence 1: Employees can work from home two days a week.
First 10 embedding values:
[ 0.01483524 -0.00125294  0.05740957 -0.00528518 -0.02180762  0.00046927
 -0.03015391 -0.06067194 -0.15636766 -0.07988638]

Sentence 2: Staff members are allowed to work remotely twice weekly.
First 10 embedding values:
[-0.0293507  -0.06440743  0.05344124  0.00099242 -0.02856685  0.04134759
 -0.03061103 -0.08400696 -0.02581833 -0.01330905]

Sentence 3: The company provides medical insurance to employees.
First 10 embedding values:
[-0.04515184  0.12753592 -0.01131862 -0.02138043 -0.02913799  0.04084169
  0.09573756  0.05901251  0.01134924 -0.05501312]

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""
"""
The important part is:

(3, 384)
- 3 = three sentences were converted.
- 384 = each sentence has an embedding vector containing 384 numbers.
So, conceptually:
Sentence 1 → [384 numbers]
Sentence 2 → [384 numbers]
Sentence 3 → [384 numbers]
Why does this matter in RAG?

Instead of searching documents only by matching keywords, we can convert document chunks and 
user questions into embeddings. We can then compare their vectors to retrieve chunks 
with similar meanings.

"""
r"""
Excellent! Project 35 is running successfully. Your output confirms that the model has generated embeddings for all three sentences.

Let's understand what you've achieved before moving forward.
1. Interpreting your output
Successful
 Embedding generation
Number of sentences: 3
Embedding shape: (3, 384)


This means:
- Three sentences were processed.
- Each sentence was converted into a vector of 384 numerical values.
- Total numerical values generated: \(3 \times 384 = 1,152\).
The first 10 values you printed are only a small preview. The complete embedding contains 384 values.
2. What about the Hugging Face warning?
Warning: You are sending unauthenticated requests to the HF Hub.
Please set a HF_TOKEN...


This is not an error. Your model loaded successfully.

You can continue without a Hugging Face token. Authentication mainly helps with download rate limits and access to certain restricted models.
3. Next: Calculate cosine similarity
Generating embeddings is only half the job. We now need to compare them.

We'll use cosine similarity, which measures the angle between two vectors.
\[
Similarity(A,B)=\frac{A\cdot B}{\|A\|\|B\|}
\]

A higher score generally indicates greater semantic similarity.

For our three sentences, we expect:
- Sentence 1 vs Sentence 2: relatively high similarity.
- Sentence 1 vs Sentence 3: lower similarity.
- Sentence 2 vs Sentence 3: lower similarity.
4. Modify your existing file
Replace the contents of 35_text_embeddings.py with this:
"""
"""
No—the first 10 values are NOT more important than the rest; all 384 numbers work together equally as a single "meaning fingerprint" (coordinate) for the entire sentence.
Your output just printed the first 10 numbers so your terminal wouldn't get flooded with 1,152 numbers on screen.

1. Are the First Few Values More Important?

• No. Unlike a ranked list where #1 is most important, an embedding is a 384-dimensional GPS coordinate in "meaning space."
• Every single one of those 384 positions represents a tiny abstract feature learned by the model (like topic, tone, action, or subject).
• If you only compared the first 10 numbers and ignored the other 374, your search accuracy would collapse. All 384 numbers must be compared together (using Cosine Similarity) to measure how close two sentences are in meaning.

2. How 10 Words Become One 384-Number Vector (Mean Pooling)

You might wonder: "If a sentence has 10 words, why do I only get ONE list of 384 numbers instead of 10 lists?"
Here is what happens inside your embedding model (like all-MiniLM-L6-v2) in 3 simple steps:
1. Each Word Gets Its Own 384 Numbers: First, the model turns all 10 words into 10 separate vectors of 384 numbers each (shape: (10, 384)).
2. Self-Attention Mixes Their Meanings: The words look at each other so every word's 384 numbers now reflect the context of the whole sentence.
3. Averaging ("Mean Pooling") Squashes 10 Into 1: Finally, the model takes the average across all 10 words for each of the 384 columns—squashing (10, 384) down into a single (1, 384) vector that summarizes the entire sentence!

Key Takeaway

Whether your input chunk has 3 words or 200 words, the embedding model always compresses its overall meaning into a fixed-size list of 384 numbers so any two chunks can be easily compared against each other.

"""


from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


def main():
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

    sentences = [
        "Employees can work from home two days a week.",
        "Staff members are allowed to work remotely twice weekly.",
        "The company provides medical insurance to employees."
    ]

    embeddings = model.encode(sentences)

    # Calculate pairwise cosine similarity
    similarity_matrix = cosine_similarity(embeddings)

    print("\nCosine Similarity Matrix:\n")
    print(similarity_matrix)

    print("\nSentence Pair Comparisons:\n")

    for i in range(len(sentences)):
        for j in range(i + 1, len(sentences)):
            score = similarity_matrix[i][j]

            print(f"Sentence {i + 1} vs Sentence {j + 1}")
            print(f"Similarity: {score:.4f}\n")


if __name__ == "__main__":
    main()

r"""
If scikit-learn isn't installed in this environment, run:
uv add scikit-learn


Then execute:
python .\04_python_engineering\35_text_embeddings.py


Your task: Run this and share the cosine similarity scores.

We'll interpret the actual numbers together and then connect 
this directly to how RAG retrieves relevant document chunks.
"""

"""
Perfect! Your results demonstrate exactly why embeddings are useful in semantic search.
1. Interpret your results
Expected pattern achieved
Sentence comparison	Similarity	Interpretation
1 vs 2	0.6532	Relatively similar
1 vs 3	0.2998	Less similar
2 vs 3	0.2416	Less similar

The first two sentences express essentially the same policy:
- Employees can work from home two days a week.
- Staff members are allowed to work remotely twice weekly.
Notice that they use different words, but the embedding model recognises their semantic relationship.

That's the important point: semantic similarity is not the same as keyword matching.
2. Why is the similarity not 1.0?
You might expect the first two sentences to have a score close to 1 because they mean almost the same thing.

However, they aren't identical sentences.

The model considers factors such as wording, sentence structure and contextual meaning. Therefore, a score of 0.6532 is reasonable.

Also, don't interpret these scores as percentages. A similarity of 0.65 does not mean the sentences are 65% identical.

The diagonal values are 1 because each vector is being compared with itself. The value 1.0000002 is a tiny floating-point precision effect.
3. How this works in RAG
Let's connect this to your Corporate Memory project.

Imagine a user asks:
Can I work from home twice a week?

Your document contains:
Employees are permitted to work remotely for two days per week with prior manager approval.

A keyword search might struggle because the wording differs.

An embedding-based retrieval system works differently:
User question

"Can I work from home twice a week?"


Embedding model

Converts question into a 384-dimensional vector


Vector database

Compares question vector with stored document chunk vectors


Retrieved chunk

"Employees are permitted to work remotely for two days per week..."


The vector database will help us retrieve relevant chunks based on similarity. The LLM can then use those chunks to formulate an answer.

One important distinction: embeddings identify semantic similarity, not whether a policy is authoritative or factually correct. We must still preserve source metadata and handle conflicting documents carefully.
4. Knowledge check
Before moving to Project 36 (ChromaDB), answer this:

Suppose a document contains:
Employees must change their passwords every 90 days.

A user asks:
How frequently should I update my login password?

Why can embedding-based retrieval find the relevant document chunk even 
though the user didn't use the words "change" or "90 days"?

Explain in your own words.
"""

"""
Correct! You've understood the central idea.

Your answer has two important points:
1. Semantic similarity: The model understands that "change" and "update" have closely related meanings in this context.
2. Contextual relationship: Both sentences refer to passwords, so the model recognises that they are discussing the same subject.
There is one more important detail: the user doesn't need to mention "90 days". The embedding model can still recognise the relationship between the question and the document based on their overall meaning.
Project 35 completed
Next: Project 36 — ChromaDB (Vector Database)
We'll learn:
1. What a vector database is and why we need one.
2. Store document chunks and their embeddings in ChromaDB.
3. Store metadata such as source, page number and chunk ID.
4. Perform semantic similarity searches.
5. Retrieve the most relevant chunks for a user query.
We'll use the chunks created in Project 34, so the next step will 
connect the concepts you've learned into an actual retrieval system.
"""
"""
Your Project 35 — Text Embeddings and Cosine Similarity is safely backed up.

Next, we'll begin Project 36 — ChromaDB: Building a Vector Database.

We'll start by understanding why storing embeddings in ordinary Python variables isn't sufficient for a practical RAG application.

"""
"""
Stage 8 — Project 36: ChromaDB (Vector Database)
Let's begin!

In Project 35, we generated embeddings using sentence-transformers and compared them using cosine similarity.

Now we'll learn how to store those embeddings and retrieve them efficiently using ChromaDB.
1. Why do we need a vector database?
In our previous project, we did something like this:

embeddings = model.encode(sentences)

The embeddings were stored in a Python variable.

This works for a small experiment, but consider a practical RAG application containing:
- 100 PDF documents.
- 10,000 document chunks.
- 10,000 corresponding embeddings.
- Metadata such as document name, page number and chunk ID.
If we store everything in ordinary Python variables, we encounter several problems.
Problem	Explanation
Persistence	Data disappears when the Python program terminates unless we save it ourselves.
Retrieval	We need to implement similarity search ourselves.
Scalability	Managing thousands or millions of vectors becomes cumbersome.
Metadata	We need to manage document information alongside embeddings.
Maintenance	Adding, updating and deleting vectors requires additional code.

A vector database helps manage these tasks.
2. What is ChromaDB?










ChromaDB

A vector database designed to store, manage and search embeddings.

Website: ChromaDB


Think of ChromaDB as a database where, instead of searching only through ordinary text fields, we can search using the numerical representations of meaning.

It can store three important things together:
1. Documents: Actual text chunks.
2. Embeddings: Numerical vectors representing those chunks.
3. Metadata: Additional information about each chunk.
For example:

One ChromaDB record

DOCUMENT

"Employees can work remotely two days per week."

EMBEDDING

[0.0148, -0.0012, 0.0574, ...]

384 numerical dimensions

METADATA

{
    "source": "company_manual.pdf",
    "page": 1,
    "chunk_id": 0
}
"""
"""
3. How ChromaDB fits into RAG
Documents (PDF / TXT)


Chunking

Break documents into smaller pieces


Embedding model

Convert chunks into vectors


ChromaDB

Store documents + embeddings + metadata


Similarity search

Retrieve relevant chunks


LLM generates the answer
"""
"""
ChromaDB is the storage and retrieval component here. It does not replace the embedding model or the LLM.

4. Install ChromaDB
Let's build this incrementally.

From your activated terminal, run:

uv add chromadb


This installs ChromaDB in your existing project environment.
5. Our first ChromaDB experiment
Create a new file:

04_python_engineering/36_chromadb_basics.py

Paste the following code:
"""