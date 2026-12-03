
import chromadb
from sentence_transformers import SentenceTransformer


def main():
    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    client = chromadb.PersistentClient(
        path="./chroma_db"
    )

    documents = [
        "Employees can work from home two days a week.",
        "Employees must change their passwords every 90 days.",
        "The company provides medical insurance to employees."
    ]

    ids = ["doc1", "doc2", "doc3"]

    metadatas = [
        {"category": "remote_work"},
        {"category": "security"},
        {"category": "benefits"}
    ]

    embeddings = model.encode(documents).tolist()

    collection = client.get_or_create_collection(
        name="employee_policies_cosine",
        metadata={"hnsw:space": "cosine"}
    )

    if collection.count() == 0:
        collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )
        print("Cosine collection created and populated.")
    else:
        print("Existing cosine collection found.")

    query = "How often should I update my login password?"

    query_embedding = model.encode([query]).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=3
    )

    print("\nUser query:", query)
    print("\nCosine-distance results:\n")

    for i in range(len(results["ids"][0])):
        print("Document:", results["documents"][0][i])
        print("Distance:", results["distances"][0][i])
        print("-" * 50)


if __name__ == "__main__":
    main()

r"""
Run:
python .\04_python_engineering\36_chromadb_distance_metrics.py


What we're testing: The same documents, same embeddings, same query, but a different distance metric.

A smaller cosine distance means a more similar direction between the query and document vectors.

The Hugging Face unauthenticated warning is harmless for this public model; you don't need to configure a token for this exercise.

"""
r"""
Actual output--
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Cosine collection created and populated.

User query: How often should I update my login password?

Cosine-distance results:

Document: Employees must change their passwords every 90 days.
Distance: 0.40938735008239746
--------------------------------------------------
Document: Employees can work from home two days a week.
Distance: 0.8825316429138184
--------------------------------------------------
Document: The company provides medical insurance to employees.
Distance: 1.020746111869812
--------------------------------------------------

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""

r"""
Your cosine-distance collection is working correctly. We now have a direct comparison between L2 and cosine distance using exactly the same documents and embeddings.
1. Compare L2 vs cosine distance
Same query: "How often should I update my login password?"
Document	L2 distance	Cosine distance
Password policy	0.819	0.409
Remote work policy	1.765	0.883
Medical insurance	2.041	1.021

Notice something important: the ranking is identical, even though the numerical distances are different.

This is expected because your Sentence Transformer embeddings are normalized by default. For normalized vectors:
\[
\text{Squared L2 distance}=2(1-\text{Cosine Similarity})
\]

Therefore, in this experiment, L2 and cosine produce equivalent rankings.

For example:
\[
2 \times 0.409387 \approx 0.818775
\]

That matches your password document's L2 distance.
2. Does cosine give better retrieval quality?
Not necessarily.

Changing the distance metric does not automatically improve retrieval quality. The quality depends on several factors:
- Embedding model quality.
- Document chunking.
- Query wording.
- Metadata filters.
- Distance metric and vector normalization.
- The relevance of the source documents.
For our current normalized embeddings, both metrics rank documents identically.
3. Important: Understanding distance scores
Your cosine distances are:

Lower cosine distance indicates a closer embedding match.
"""
"""
A distance of 0.409 does not mean 40.9% relevance.

It means the cosine similarity is approximately:
\[
1-0.409=0.591
\]
That's a mathematical similarity measure, not a calibrated probability that the document answers the question.
4. Knowledge check
Suppose you use two different embedding models:
- Model A produces normalized vectors.
- Model B produces non-normalized vectors.
You switch from L2 to cosine distance.

Which statement is correct?

A. Both metrics will always produce identical rankings.

B. Cosine distance ignores vector magnitude, while L2 distance is affected by vector magnitude.

C. L2 distance always produces better retrieval results.

D. Cosine distance is always between 0 and 1.

Think about it before answering. Next, we'll investigate retrieval quality and why retrieving the top three documents isn't necessarily better than retrieving the top two.

"""
"""
the key distinction.
- Cosine distance: Measures the difference in direction between vectors. It ignores their magnitude.
- L2 distance: Measures the squared straight-line distance between vectors, so magnitude affects the result.
This is why cosine distance is commonly used for semantic text retrieval.

One qualification: cosine distance is not universally better. The appropriate metric depends on the embedding model and how its vectors are trained and normalized.
Project 36 — Exercise 7: Retrieval quality
Now let's address a practical RAG engineering question:

Should we always retrieve more documents to improve the answer?

Let's use our existing cosine collection.

Our query is:
query = "How often should I update my login password?"
Try these three retrieval settings:
# Experiment 1n_results=1# Experiment 2n_results=2# Experiment 3n_results=3
You already know the three documents in our collection:
1. Password policy — directly relevant.
2. Remote work policy — irrelevant.
3. Medical insurance — irrelevant.
Expected retrieval behaviour:
Top-k	Documents retrieved	Retrieval quality
1	Password policy	Highly relevant
2	Password + remote work	One irrelevant document
3	Password + remote work + benefits	Two irrelevant documents
Here, k represents the number of documents retrieved.
Why does this matter?
Imagine sending retrieved documents to an LLM.
- More documents mean more context tokens and potentially higher cost.
- Irrelevant documents can distract the LLM.
- Too few documents may omit useful information.
The goal is not to retrieve the maximum number of documents. It is to retrieve the smallest sufficient set of relevant documents.
Knowledge check
Suppose a query needs information contained in two separate policy documents. You retrieve only the top 1 document.

What is the possible problem?

A. The LLM will automatically retrieve the second document.

B. The answer may be incomplete because the second relevant document was never retrieved.

C. ChromaDB will automatically increase top-k.

D. The embedding model will generate additional documents.
"""
r"""
Your understanding is spot-on. L2 distance measures straight-line physical distance (sensitive to magnitude), while cosine distance measures the angular difference between vectors (focused strictly on direction).

Key Differences at a Glance


Feature	L2 Distance (Euclidean)	Cosine Distance
Core Concept	Straight-line distance between endpoints.	Angular separation between vector directions.
Formula	\(\sqrt{\sum (A_{i}-B_{i})^{2}}\)	\(1 - \frac{A \cdot B}{\Vert{}A\Vert{} \Vert{}B\Vert{}}\)
Range	\([0, \infty)\)	\([0, 2]\) (or \([0, 1]\) for non-negative vectors)
Magnitude Sensitivity	High. Scaling a vector changes the distance.	Zero. Scaling a vector leaves the angle unchanged.

"""

r"""
• Cosine Distance is \(0\): Both vectors point along the exact same \(45^{\circ }\) ray, so their directional difference is zero.
• L2 Distance is \(\approx 4.24\): The endpoints are separated by \(\sqrt{(4-1)^2 + (4-1)^2} = \sqrt{18} \approx 4.24\) units in space.

When to Use Which

• Use Cosine Distance when magnitude is noise—such as text embeddings, where a longer document shouldn't appear "further" from a shorter document on the exact same topic.
• Use L2 Distance when magnitude carries real meaning—such as spatial coordinates, physical measurements, or embeddings where vector length encodes confidence or intensity.
• The Equivalence Rule: If you L2-normalize all your vectors first (so every vector has a length of \(1\)), ranking by L2 distance produces the exact same order as ranking by cosine distance, because \(\text{L2}^2 = 2 \times \text{Cosine Distance}\).

"""

"""
If the answer requires two documents but we retrieve only one, the LLM cannot reliably use information it never received.

For example:
- Document 1: Employees receive 24 annual leave days.
- Document 2: Employees can carry forward up to 10 unused leave days.
If we retrieve only Document 1, the LLM may answer the annual leave question correctly but cannot accurately explain the carry-forward policy.

Key takeaway: Choosing the right top-k value is a balance between
 retrieval completeness, relevance, latency and token cost.
Exercise 8 — Introducing similarity thresholds
Now let's consider another problem.

Suppose ChromaDB retrieves a document with cosine distance 1.35.

Should we send that document to the LLM?

We can introduce a distance threshold to reject documents that are too far from the query.

For example:
"""
"""

DISTANCE_THRESHOLD = 0.8

for i in range(len(results["ids"][0])):
    distance = results["distances"][0][i]

    if distance <= DISTANCE_THRESHOLD:
        print("Relevant:", results["documents"][0][i])
    else:
        print("Rejected:", results["documents"][0][i])
"""
"""
With our existing password query:
- Password policy: 0.409 → accepted.
- Remote work: 0.883 → rejected.
- Medical insurance: 1.021 → rejected.
The threshold of 0.8 is an illustrative starting point for this exercise, not a universally valid relevance threshold.
Why is this useful?
Without a threshold, ChromaDB returns the requested number of nearest documents even when none is genuinely relevant.

A threshold can help your RAG application avoid passing irrelevant documents to the LLM.

However, setting it too strictly can reject useful documents.
Knowledge check
Suppose your threshold is set to 0.3, but the most relevant document has a cosine distance of 0.41.

What happens?

A. The document is accepted because it is the closest match.

B. The document is rejected because its distance exceeds the threshold.

C. ChromaDB automatically changes the threshold.

D. ChromaDB generates a new document.
"""