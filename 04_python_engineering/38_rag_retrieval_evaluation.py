r"""
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHROMA_FOLDER = PROJECT_ROOT / "chroma_db"

COLLECTION_NAME = "company_policy_chunks" #36_policy_ingestion_to_chroma

evaluation_dataset = [
    {
        "question": "How often should employees change their passwords?",
        "expected_source": "apextech_company_manual.pdf",
    },
    {
        "question": "How many days can employees work remotely?",
        "expected_source": "apextech_company_manual.pdf",
    },
    {
        "question": "How many annual paid leave days are available?",
        "expected_source": "apextech_company_manual.pdf",
    },
    {
        "question": "When should business travel receipts be submitted?",
        "expected_source": "apextech_company_manual.pdf",
    },
    {
        "question": "What is the maternity leave policy?",
        "expected_source": None,
    },
]


def main():
    print("Loading embedding model...")

    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    client = chromadb.PersistentClient(
        path=str(CHROMA_FOLDER)
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    for index, test_case in enumerate(evaluation_dataset, start=1):
        question = test_case["question"]

        query_embedding = model.encode([question])

        results = collection.query(
            query_embeddings=query_embedding.tolist(),
            n_results=3,
        )

        retrieved_sources = results["metadatas"][0]

        print(f"\nTest {index}: {question}")
        print("-" * 60)

        for rank, metadata in enumerate(retrieved_sources, start=1):
            source = Path(metadata["source"]).name
            print(f"Rank {rank}: {source}")

        expected_source = test_case["expected_source"]

        if expected_source is None:
            print("Expected: No relevant source")
        else:
            print("Expected source:", expected_source)


if __name__ == "__main__":
    main()
"""
r"""
What this exercise does
1. Loads your existing ChromaDB collection.
2. Converts each test question into an embedding.
3. Retrieves the top three documents.
4. Displays the source filenames and their ranking.
5. Shows the expected source for comparison.
No Groq API calls are made. This exercise only uses your local embedding model and ChromaDB.

Run:
python .\04_python_engineering\38_rag_retrieval_evaluation.py


Share the output. We'll then calculate how many questions retrieved the expected source and identify where retrieval needs improvement.

Test 1: How often should employees change their passwords?
------------------------------------------------------------
Rank 1: apextech_company_manual.pdf
Rank 2: company_manual.pdf
Rank 3: employee_policy.txt
Expected source: apextech_company_manual.pdf

Test 2: How many days can employees work remotely?
------------------------------------------------------------
Rank 1: apextech_company_manual.pdf
Rank 2: company_manual.pdf
Rank 3: employee_policy.txt
Expected source: apextech_company_manual.pdf

Test 3: How many annual paid leave days are available?
------------------------------------------------------------
Rank 1: employee_policy.txt
Rank 2: apextech_company_manual.pdf
Rank 3: apextech_company_manual.pdf
Expected source: apextech_company_manual.pdf

Test 4: When should business travel receipts be submitted?
------------------------------------------------------------
Rank 1: apextech_company_manual.pdf
Rank 2: company_manual.pdf
Rank 3: employee_policy.txt
Expected source: apextech_company_manual.pdf

Test 5: What is the maternity leave policy?
------------------------------------------------------------
Rank 1: employee_policy.txt
Rank 2: apextech_company_manual.pdf
Rank 3: company_manual.pdf
Expected: No relevant source

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""

"""
Good. These results reveal something important: your retriever is finding relevant documents, but it is not consistently ranking the most authoritative or expected source first.

Let's analyse the five tests.
1. Retrieval results analysis
Test	Expected source	Actual rank	Result
Password policy	ApexTech manual	1	Correct
Remote work	ApexTech manual	1	Correct
Annual leave	ApexTech manual	2	Ranking issue
Expense reimbursement	ApexTech manual	1	Correct
Maternity leave	No relevant source	Irrelevant results returned	Abstention issue

Two observations deserve attention.

Annual leave: employee_policy.txt appears first, even though the ApexTech manual is our expected source. This is understandable because the employee policy contains an annual leave figure of 20 days, making it semantically relevant. The retriever doesn't know which document should take priority.

Maternity leave: The retriever returns three documents even though none contains maternity leave information. This is normal behaviour for basic vector similarity search: it returns the nearest available matches, even when they are not actually relevant.
2. One limitation in our current evaluation
Our current test only checks whether the expected source appears in the top three.

It does not yet measure:
- Whether the retrieved chunk actually answers the question.
- Whether irrelevant documents are being retrieved.
- Whether the first relevant document is ranked correctly.
Also, we should not automatically label employee_policy.txt as irrelevant for annual leave. It contains a genuine, conflicting policy figure.
3. Next exercise: calculate Precision and Recall
Let's use the annual leave question.

For this question, suppose we define the relevant documents as:
- employee_policy.txt
- apextech_company_manual.pdf
The retriever returns:
1. employee_policy.txt
2. apextech_company_manual.pdf
3. apextech_company_manual.pdf (another chunk)
For this exercise, count the two ApexTech chunks as one relevant source, so we evaluate unique sources.

Question: What are Precision and Recall?
Choose the correct answer.

Precision = 100%, Recall = 100%

Precision = 66.7%, Recall = 100%

Precision = 100%, Recall = 66.7%

Precision = 50%, Recall = 100%

We'll use this to understand why duplicate chunks and irrelevant retrievals matter when evaluating a real RAG system.

"""

r"""

Not quite. The correct answer is B. Precision = 66.7%, Recall = 100%.

Let's calculate it carefully.

Relevant unique sources:
- employee_policy.txt
- apextech_company_manual.pdf
Total relevant sources = 2.

Retrieved unique sources:
- employee_policy.txt — relevant
- apextech_company_manual.pdf — relevant
- The third result is another chunk from ApexTech, so we don't count it twice when evaluating unique sources.
Therefore:
\[
Precision = \frac{2}{3}\times100 = 66.7\%
\]

\[
Recall = \frac{2}{2}\times100 = 100\%
\]

Important lesson
This example exposes a limitation in our evaluation approach: counting unique sources is useful for source-level evaluation, 
but conventional retrieval metrics usually operate on individual retrieved chunks.

We'll eventually evaluate both:
- Chunk-level precision and recall
- Source-level coverage
For now, remember: retrieving every relevant source gives 100% recall, but retrieving additional irrelevant results reduces precision.

"""
"""

Let's automate the evaluation rather than calculating Precision and Recall manually.
Project 38 — Exercise 3: Automatic Precision and Recall
We'll modify our existing file:

04_python_engineering/38_rag_retrieval_evaluation.py

The key idea is to compare the retrieved document IDs against a list of expected relevant document IDs.

For this first implementation, we'll evaluate source-level retrieval, counting each source only once.
Step 1 — Add the evaluation logic
Replace the existing code with this:
"""


from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHROMA_FOLDER = PROJECT_ROOT / "chroma_db"

COLLECTION_NAME = "company_policy_chunks"
TOP_K = 3

evaluation_dataset = [
    {
        "question": "How often should employees change their passwords?",
        "expected_sources": ["apextech_company_manual.pdf"],
    },
    {
        "question": "How many days can employees work remotely?",
        "expected_sources": ["apextech_company_manual.pdf"],
    },
    {
        "question": "How many annual paid leave days are available?",
        "expected_sources": [
            "employee_policy.txt",
            "apextech_company_manual.pdf",
        ],
    },
    {
        "question": "When should business travel receipts be submitted?",
        "expected_sources": ["apextech_company_manual.pdf"],
    },
    {
        "question": "What is the maternity leave policy?",
        "expected_sources": [],
    },
]


def calculate_metrics(retrieved_sources, expected_sources):
    retrieved = set(retrieved_sources)
    expected = set(expected_sources)

    relevant_retrieved = retrieved.intersection(expected)

    if not retrieved:
        precision = 0.0
    else:
        precision = len(relevant_retrieved) / len(retrieved)

    if not expected:
        recall = None
    else:
        recall = len(relevant_retrieved) / len(expected)

    return precision, recall


def main():
    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    client = chromadb.PersistentClient(
        path=str(CHROMA_FOLDER)
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    total_precision = 0.0
    total_recall = 0.0
    recall_test_count = 0

    for index, test_case in enumerate(evaluation_dataset, start=1):
        question = test_case["question"]

        query_embedding = model.encode([question])

        results = collection.query(
            query_embeddings=query_embedding.tolist(),
            n_results=3,
        )

        print("\nRetrieved distances:")

        for metadata, distance in zip(
            results["metadatas"][0],
            results["distances"][0],
        ):
            source = Path(metadata["source"]).name
            print(f"{source}: {distance:.4f}")


        # Use all retrieved sources without threshold filtering
        retrieved_sources = {
            Path(metadata["source"]).name
            for metadata in results["metadatas"][0]
        }
     
        expected_sources = set(test_case["expected_sources"])

        precision, recall = calculate_metrics(
            retrieved_sources,
            expected_sources,
        )

        print(f"\nTest {index}: {question}")
        print("Retrieved sources:", retrieved_sources)
        print("Expected sources:", expected_sources)
        print(f"Precision: {precision:.2%}")

        total_precision += precision

        if recall is not None:
            print(f"Recall: {recall:.2%}")
            total_recall += recall
            recall_test_count += 1
        else:
            print("Recall: N/A (no relevant source expected)")

    print("\n" + "=" * 50)
    print("OVERALL EVALUATION")
    print("=" * 50)

    print(
        "Average Precision:",
        f"{total_precision / len(evaluation_dataset):.2%}",
    )

    if recall_test_count:
        print(
            "Average Recall:",
            f"{total_recall / recall_test_count:.2%}",
        )


if __name__ == "__main__":
    main()

r"""
you are not comparing document IDs at all—you are comparing source filenames
 ("apextech_company_manual.pdf", "employee_policy.txt") stored inside each chunk's metadata["source"].
Here is the exact chain of how those filenames are retrieved and compared:

1. What collection.query() Returns

When you run collection.query(...), ChromaDB returns a dictionary containing parallel lists for your TOP_K = 3 matches:

results = {
    "ids": [["id_1", "id_2", "id_3"]],            # Chunk IDs (ignored in your code)
    "metadatas": [[                                # Metadata dicts for the 3 chunks
        {"source": "C:/project/documents/apextech_company_manual.pdf", "page": 2},
        {"source": "C:/project/documents/apextech_company_manual.pdf", "page": 5},
        {"source": "C:/project/documents/employee_policy.txt", "page": 1}
    ]],
    "documents": [["chunk text 1", ...]],
    "distances": [[0.21, 0.34, 0.45]]
}



"""

r"""
Here is the step-by-step data flow for that loop, showing what happens to your data at every single line during Iteration 1:

1. Start the Loop (enumerate)

python
for index, test_case in enumerate(evaluation_dataset, start=1):
Use code with caution.
• What it does: Pulls the first dictionary out of evaluation_dataset and assigns index = 1.
• Values:
	• index → 1
	• test_case → {"question": "How often should employees change their passwords?", "expected_sources": ["apextech_company_manual.pdf"]}

2. Extract the Question String

python
question = test_case["question"]
Use code with caution.
• What it does: Reads the text string stored under the "question" key.
• Value:
	• question → "How often should employees change their passwords?"

3. Convert Text to Numbers (model.encode)

python
query_embedding = model.encode([question])
Use code with caution.
• What it does: Passes the question inside a list ([question]) to the SentenceTransformer model, 
which translates the meaning of the sentence into a 2D NumPy array of 384 floating-point numbers.
• Value:
	• query_embedding → array([[0.0412, -0.0891, 0.1205, ...]]) (shape: 1 row × 384 columns)

4. Search ChromaDB (collection.query)

python
results = collection.query(
    query_embeddings=query_embedding.tolist(),
    n_results=TOP_K,
)
Use code with caution.
• What it does:
	1. .tolist() converts the NumPy array into a standard Python nested list ([[0.0412, -0.0891, ...]]).
	2. ChromaDB compares those numbers against all stored chunks and returns the TOP_K (3) closest matches inside a nested dictionary.
• Value:python
results = {
    "ids": [["id_1", "id_2", "id_3"]],
    "metadatas": [[
        {"source": "C:/project/documents/apextech_company_manual.pdf", "page": 2},
        {"source": "C:/project/documents/apextech_company_manual.pdf", "page": 5},
        {"source": "C:/project/documents/employee_policy.txt", "page": 1}
    ]],
    "documents": [["Passwords must be updated every 90 days...", ...]],
    "distances": [[0.21, 0.34, 0.45]]
}
Use code with caution.

5. Extract Unique Filenames (set Comprehension)

python
retrieved_sources = {
    Path(metadata["source"]).name
    for metadata in results["metadatas"][0]
}
Use code with caution.
This single expression runs three sub-steps in order:
1. results["metadatas"]: Unwraps the outer list to get the list of 3 metadata dictionaries for this query:python
[
    {"source": "C:/project/documents/apextech_company_manual.pdf", "page": 2},
    {"source": "C:/project/documents/apextech_company_manual.pdf", "page": 5},
    {"source": "C:/project/documents/employee_policy.txt", "page": 1}
]
Use code with caution.
2. Path(metadata["source"]).name: Loops over each dictionary, grabs the full file path string, and extracts only the filename at the end:
	• Iteration A → "apextech_company_manual.pdf"
	• Iteration B → "apextech_company_manual.pdf"
	• Iteration C → "employee_policy.txt"
3. { ... } (Set Creation): Collects those filenames into a Python set, automatically discarding the duplicate "apextech_company_manual.pdf":
	• Final retrieved_sources → {"apextech_company_manual.pdf", "employee_policy.txt"}
(Then the loop repeats the exact same 5 steps for index = 2, 3, 4, and 5.)
Would you like to see how to keep track of the rank order (using a list instead of a set) so you can also compute MRR, or inspect how each of the 5 test cases scores?

"""
r"""
Step 2 — Understand two important decisions
Why use set()?

Because we are evaluating unique sources. If three chunks come from the same PDF, that PDF counts only once.

Why is Recall N/A for maternity leave?

There are no expected relevant sources. Dividing by zero would be mathematically invalid. We'll evaluate abstention separately.
Step 3 — Run it
python .\04_python_engineering\38_rag_retrieval_evaluation.py
Share the output.

We'll then discuss an important limitation: this is a useful introductory evaluation, but production RAG evaluation should generally use chunk-level relevance labels and rank-sensitive metrics as well.

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python .\04_python_engineering\38_rag_retrieval_evaluation.py
Loading weights: 100%|█████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 1673.37it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.

Test 1: How often should employees change their passwords?
Retrieved sources: {'employee_policy.txt', 'company_manual.pdf', 'apextech_company_manual.pdf'}
Expected sources: {'apextech_company_manual.pdf'}
Precision: 33.33%
Recall: 100.00%

Test 2: How many days can employees work remotely?
Retrieved sources: {'employee_policy.txt', 'company_manual.pdf', 'apextech_company_manual.pdf'}
Expected sources: {'apextech_company_manual.pdf'}
Precision: 33.33%
Recall: 100.00%

Test 3: How many annual paid leave days are available?
Retrieved sources: {'employee_policy.txt', 'apextech_company_manual.pdf'}
Expected sources: {'employee_policy.txt', 'apextech_company_manual.pdf'}
Precision: 100.00%
Recall: 100.00%

Test 4: When should business travel receipts be submitted?
Retrieved sources: {'employee_policy.txt', 'company_manual.pdf', 'apextech_company_manual.pdf'}
Expected sources: {'apextech_company_manual.pdf'}
Precision: 33.33%
Recall: 100.00%

Test 5: What is the maternity leave policy?
Retrieved sources: {'employee_policy.txt', 'company_manual.pdf', 'apextech_company_manual.pdf'}
Expected sources: set()
Precision: 0.00%
Recall: N/A (no relevant source expected)

==================================================
OVERALL EVALUATION
==================================================
Average Precision: 40.00%
Average Recall: 100.00%

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>

"""
r"""
Your evaluation script is working, and it has exposed a significant weakness in the current retrieval system.
Exercise 3 completed
1. Interpret your results
Average Precision
40%
Only 40% of retrieved unique sources were relevant on average.
Average Recall
100%
Every expected source was retrieved in the four answerable tests.
Test	Precision	Recall
Password	33.33%	100%
Remote work	33.33%	100%
Annual leave	100%	100%
Expenses	33.33%	100%
Maternity	0%	N/A
What does this tell us?
High Recall: The retriever is finding the expected documents.

Low Precision: It is also retrieving unnecessary documents.

For example, for the password question, it retrieves three different sources, even though only the ApexTech manual is labelled relevant.

Maternity leave: This is particularly important. The retriever returns three sources despite having no relevant source. We need an abstention mechanism, such as a calibrated similarity threshold.

One qualification: our 100% recall is based on the expected source labels we supplied, not proof that every relevant chunk was found.
2. Important limitation in our current evaluation
We are evaluating unique filenames rather than individual chunks.

This is useful for understanding source-level retrieval, but it can hide important details:
- A source may have several relevant and irrelevant chunks.
- A source may appear in the top three multiple times.
- A relevant document may appear at rank 1 or rank 3.
Later, we'll introduce chunk-level evaluation and MRR.
3. Next exercise — Improve retrieval precision
Let's investigate why irrelevant documents are being returned.

Currently, our retrieval uses:
results = collection.query(    query_embeddings=query_embedding.tolist(),    n_results=3,)
This always returns up to three nearest matches, even if they are poor matches.

We'll introduce a cosine distance threshold:
DISTANCE_THRESHOLD = 0.50
Only results with:
distance <= DISTANCE_THRESHOLD
will be accepted.

Important: This is an experimental threshold, not a universally correct value. We'll compare its effect on Precision, Recall and abstention.
Your next task
Before modifying the code, one knowledge-check question:

If we make the similarity threshold stricter, what is the most likely outcome?

A. Precision may increase, but Recall may decrease.

B. Precision and Recall will always increase.

C. Precision may decrease, but Recall will increase.

D. Neither Precision nor Recall will change.

What is your answer?
"""
r"""
Exactly right. This is one of the most important trade-offs in retrieval optimization.
Why does this happen?
A stricter threshold means fewer documents are accepted.
- Irrelevant documents are more likely to be rejected → Precision may increase.
- Some genuinely relevant documents may also be rejected → Recall may decrease.
For example:
Threshold	Precision	Recall
0.80	Lower	Higher
0.50	Moderate	Moderate
0.30	Potentially higher	Potentially lower

These are illustrative tendencies, not measured results. Remember that our ChromaDB cosine distance uses lower values for better matches.
Exercise 4 — Experiment with thresholds
Let's modify 38_rag_retrieval_evaluation.py.

Find this section:
results = collection.query(
    query_embeddings=query_embedding.tolist(),
    n_results=3,
)

and 

retrieved_sources = {
    Path(metadata["source"]).name
    for metadata in results["metadatas"][0]
}

and replace them.
"""

r"""

Everything else remains unchanged.
Test it
Run the script with threshold 0.50.

Then change only this value:
DISTANCE_THRESHOLD = 0.30
Run it again.

Finally, try:
DISTANCE_THRESHOLD = 0.70
Share the results for all three thresholds.

No Groq calls are required. We're measuring retrieval behaviour using your local ChromaDB.

We'll compare the results and decide how to select a threshold systematically rather than simply guessing one.

"""

r"""
Excellent experiment. Your results demonstrate exactly why similarity thresholds must be calibrated rather than chosen arbitrarily.

Let's compare the three experiments.
1. Results comparison
Source-level evaluation; averages are based on the five test cases, with Recall averaged over the four answerable cases.
Cosine distance threshold	Average Precision	Average Recall
No threshold	40.00%	100.00%
0.70	43.33%	100.00%
0.50	50.00%	75.00%
0.30	0.00%	0.00%

Measured average retrieval precision and recall at each threshold.

"""

r"""
What happened?
- 0.70: Removed some irrelevant results without losing any expected sources.
- 0.50: Improved precision further, but lost the expense-reimbursement result.
- 0.30: Rejected everything, including relevant documents.
This is the precision–recall trade-off we discussed.
2. One important correction to our evaluation
The maternity test has no expected relevant source. It is better to evaluate it separately as an abstention test, rather than include its 0% precision in the average precision calculation.

For the four answerable questions:
Threshold	Average Precision	Average Recall
No threshold	50.00%	100.00%
0.70	54.17%	100.00%
0.50	62.50%	75.00%
0.30	0.00%	0.00%

This gives us a more meaningful comparison.

The maternity test should be reported separately:
- Threshold 0.70: Did it return irrelevant documents?
- Threshold 0.50: Did it correctly return nothing?
- Threshold 0.30: Did it correctly abstain?
3. What threshold should we select?
Based on these five tests, 0.70 looks like a better initial candidate than 0.50.

Why?
- It achieves 100% recall on the answerable questions.
- It improves precision compared with no threshold.
- It avoids losing the expense-reimbursement result.
But we cannot declare 0.70 the optimal threshold yet. Five questions are too few to establish that reliably.
4. Next exercise — Understand the actual distances
Before choosing a threshold, we should inspect the distance values themselves.

In your evaluation script, find: do the changes.
The changes are important in case --

Temporarily remove the threshold filtering and run the script.

This will show us the actual distances for each query.

Why is this important?

Suppose a relevant document has distance 0.62 and an irrelevant document has distance 0.48. A threshold of 0.50 would reject the relevant document but accept the irrelevant one.

That tells us something important: a threshold cannot always distinguish relevant from irrelevant documents.

Run it and share the output. We'll use the actual distances to understand the retrieval behaviour before moving to chunk-level evaluation.
"""
"""
Next we want  the script to :
1. Display the distance of each of the three retrieved results.
2. Evaluate all three retrieved sources without applying a threshold.
Run it and share the output. We'll examine the distances before deciding which threshold makes sense.
"""
r"""
In cosine distance (distance = 1 - cosine_similarity), lower distance means higher similarity. However, a truly relevant document can end up with a higher distance (worse score) than an irrelevant one because embedding models measure surface-level topic and word overlap, not whether a chunk actually answers your specific question.
Here are the three most common reasons this happens, with concrete examples:

1. Keyword Overlap Trap (Irrelevant Chunk Shares Your Words)

An irrelevant paragraph might repeat your exact words in a completely different context, giving it a low distance (0.48), while the real answer uses synonyms or indirect phrasing, pushing its distance higher (0.62).
• User Question: "What is the maternity leave policy?"
• Irrelevant Chunk (distance = 0.48 — Accepted):"Employees returning from maternity leave or paternity leave must update their emergency contact details and tax declarations on the HR policy portal within 15 days."

	• Why it scored 0.48: It contains almost every keyword from your question (maternity, leave, policy), so the embedding model thinks it's a great match—even though it says nothing about the leave duration or pay.
• Relevant Chunk (distance = 0.62 — Rejected by a 0.50 threshold):"Female staff who have completed 80 working days are entitled to 26 weeks of paid time off for childbirth and post-natal recovery under statutory benefits."

	• Why it scored 0.62: It never uses the exact phrase "maternity leave" or "policy", using "paid time off for childbirth" instead.

2. Chunk Dilution ("Noise" Burying the Answer)

Remember that model.encode() averages all words in a chunk into one single vector. If a 200-token chunk covers 4 different HR rules and only 1 sentence answers your question, the other 3 rules dilute its vector away from your query.
• User Question: "When should business travel receipts be submitted?"
• Relevant Chunk (distance = 0.62):"All employees must book flights through the corporate portal at least 14 days in advance. Economy class is mandatory for domestic trips under 4 hours. Hotel bookings are capped at ₹6,000 per night in metro cities. Expense receipts must be uploaded within 7 days of return."

	• Why it scored 0.62: 80% of this chunk is about flights, economy class, and hotel caps, which drags the vector away from "receipts" and "submitted".

3. Question vs. Statement Asymmetry

Questions ("How often should employees change their passwords?") and declarative policy rules ("Credential rotation is enforced every 90 days") have different sentence structures and lengths. Short queries compared against long, formal paragraphs often sit naturally around 0.55–0.65 cosine distance in models like all-MiniLM-L6-v2.

Why This Matters for Your Experiment

Because cosine distance shifts depending on how a question is phrased and how dense a chunk is, a hard cutoff like 0.50 is brittle:
• Set it too strict (0.50), and you silently drop valid answers phrased with synonyms (0.62).
• Set it too loose (0.70), and out-of-scope questions (like "maternity leave" when no policy exists) let garbage through.
That is why engineers inspect the raw distances first (as your instructions suggest) and often use a Cross-Encoder Reranker afterward—which reads the (question, chunk) pair together to judge actual relevance rather than relying on vector distance alone.

"""

r"""
give me revision of Remember that model.encode() averages all words in a chunk into one single vector--

When you pass a chunk of text into model.encode(), it compresses the entire paragraph into one single fixed-length list of numbers (a vector)—usually 384 or 768 numbers—no matter how many sentences or topics are inside that chunk.

How That Happens Internally (3 Quick Steps)

1. Tokenization: The model breaks your chunk into individual words/tokens (e.g., 150 tokens).
2. Contextual Scoring: Each token gets its own vector based on the words around it.
3. Mean Pooling (Averaging): Because ChromaDB can only store one vector per chunk, the model averages all 150 token vectors together into a single "summary vector" representing the overall theme of the whole chunk.

Why This Causes "Vector Dilution" (The Smoothie Analogy)

Think of model.encode() like blending fruits into a smoothie:
• Focused Chunk (1 topic): If a chunk is 100% about travel receipts, the vector points purely toward "travel receipts" (low distance to your question).
• Mixed Chunk (4 topics): If a chunk contains 4 sentences about flights, 3 sentences about hotels, and 1 sentence about travel receipts, averaging them blends all those topics together. The resulting vector points mostly toward "flights and hotels", pushing it further away (higher cosine distance) from a question specifically asking about "receipts".

Key Takeaway for RAG

• Smaller, single-topic chunks produce sharp, accurate vectors.
• Large, multi-topic chunks produce "blurry" averaged vectors that can hide the exact sentence you are searching for.

"""

r"""
understand this output-

Retrieved distances:
apextech_company_manual.pdf: 0.4958
company_manual.pdf: 0.5700
employee_policy.txt: 0.6580

Test 1: How often should employees change their passwords?
Retrieved sources: {'company_manual.pdf', 'employee_policy.txt', 'apextech_company_manual.pdf'}
Expected sources: {'apextech_company_manual.pdf'}
Precision: 33.33%
Recall: 100.00%

Retrieved distances:
apextech_company_manual.pdf: 0.3000
company_manual.pdf: 0.3462
employee_policy.txt: 0.5122

Test 2: How many days can employees work remotely?
Retrieved sources: {'company_manual.pdf', 'employee_policy.txt', 'apextech_company_manual.pdf'}
Expected sources: {'apextech_company_manual.pdf'}
Precision: 33.33%
Recall: 100.00%

Retrieved distances:
employee_policy.txt: 0.3568
apextech_company_manual.pdf: 0.3747
apextech_company_manual.pdf: 0.4579

Test 3: How many annual paid leave days are available?
Retrieved sources: {'employee_policy.txt', 'apextech_company_manual.pdf'}
Expected sources: {'employee_policy.txt', 'apextech_company_manual.pdf'}
Precision: 100.00%
Recall: 100.00%

Retrieved distances:
apextech_company_manual.pdf: 0.5913
company_manual.pdf: 0.6017
employee_policy.txt: 0.8031

Test 4: When should business travel receipts be submitted?
Retrieved sources: {'company_manual.pdf', 'employee_policy.txt', 'apextech_company_manual.pdf'}
Expected sources: {'apextech_company_manual.pdf'}
Precision: 33.33%
Recall: 100.00%

Retrieved distances:
employee_policy.txt: 0.5437
apextech_company_manual.pdf: 0.5612
company_manual.pdf: 0.5843

Test 5: What is the maternity leave policy?
Retrieved sources: {'company_manual.pdf', 'employee_policy.txt', 'apextech_company_manual.pdf'}
Expected sources: set()
Precision: 0.00%
Recall: N/A (no relevant source expected)

==================================================
OVERALL EVALUATION
==================================================
Average Precision: 40.00%
Average Recall: 100.00%

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>


2. Understanding your distance results

1. Your evaluation results
Test	Precision	Recall
Password	33.33%	100%
Remote work	33.33%	100%
Annual leave	100%	100%
Expense receipts	33.33%	100%
Maternity leave	0%	N/A

Your script is calculating the metrics correctly according to the current source-level labels.

3. One correction to the overall metrics
Your reported average precision of 40% includes the maternity query's 0% precision.

For the four answerable questions, the average precision is:
\[
(33.33+33.33+100+33.33)/4 = 50\%
\]

Recall remains 100% for those four questions.

Maternity should be evaluated separately as an abstention test.

"""

r"""
: Top-K controls the number of retrieved documents, not their actual relevance. It does not guarantee a correct answer.
2. Top-K versus distance threshold
These are two different retrieval controls.
Parameter	What it controls
top_k = 3	Maximum number of documents returned
distance_threshold = 0.50	Maximum acceptable distance

You can combine them.

For example, suppose you use:
results = collection.query(    query_embeddings=query_embedding.tolist(),    n_results=5,)

Then filter:

DISTANCE_THRESHOLD = 0.50

accepted_results = [
    (document, distance)
    for document, distance in zip(
        results["documents"][0],
        results["distances"][0],
    )
    if distance <= DISTANCE_THRESHOLD
]
"""

r"""

recall only 50%?
Although both retrieved documents are relevant, the retriever missed two other relevant documents.

This means the answer could be incomplete because the LLM never received those missing documents.
2. What happens if we increase Top-K?
Suppose we increase top_k from 2 to 4 and retrieve all four relevant documents.
Metric	Top-K = 2	Top-K = 4
Relevant documents retrieved	2	4
Total relevant documents	4	4
Recall	50%	100%
However, increasing Top-K can also introduce irrelevant documents. Therefore, recall may improve while precision decreases.
3. Next concept: MRR (Mean Reciprocal Rank)
Precision and recall tell us how many relevant documents we retrieved.

But they don't tell us how highly the relevant documents were ranked.

MRR measures how early the first relevant result appears.

For example:
Rank	Document	Relevant?
1	A	No
2	B	Yes
3	C	No
4	D	Yes
The first relevant document appears at rank 2.
\[
RR = \frac{1}{2} = 0.5
\]
Here, RR means Reciprocal Rank.

MRR is the average reciprocal rank across multiple queries:
\[
MRR = \frac{1}{N}\sum_{i=1}^{N}\frac{1}{rank_i}
\]
4. Knowledge check
If the first relevant document appears at rank 4, what is its Reciprocal Rank?
A. 0.25
B. 0.50
C. 0.75
D. 4.00
Submit answer
"""

r"""
The formula for Reciprocal Rank (RR) is:
\[
RR = \frac{1}{\text{Rank of first relevant document}}
\]
Here, the first relevant document appears at rank 4:
\[
RR = \frac{1}{4} = 0.25
\]
1. Understanding MRR with an example
Suppose we have three queries:
Query	First relevant result	Reciprocal Rank
Q1	Rank 1	1.00
Q2	Rank 2	0.50
Q3	Rank 4	0.25
Mean Reciprocal Rank:
\[
MRR = \frac{1.00+0.50+0.25}{3}
= 0.583
\]
MRR = 0.583
Interpretation: The higher the MRR, the earlier the first relevant document tends to appear.

Remember:
- Precision: How many retrieved documents are relevant?
- Recall: How many available relevant documents did we retrieve?
- MRR: How early does the first relevant document appear?
2. Next concept: NDCG (Normalized Discounted Cumulative Gain)
NDCG is another ranking metric. Unlike MRR, it considers the relevance of multiple retrieved documents, not just the first relevant one.

For example, relevance can have graded values:
- 3 = Highly relevant
- 2 = Relevant
- 1 = Slightly relevant
- 0 = Irrelevant
This is useful in RAG because not every retrieved document is equally useful.

You don't need to memorise the formula immediately. Understand the purpose first.
3. Knowledge check
Consider these two retrieval results:
Rank	Result A	Result B
1	Highly relevant (3)	Irrelevant (0)
2	Relevant (2)	Highly relevant (3)
3	Irrelevant (0)	Relevant (2)
Which result is likely to have a higher NDCG?
A. Result A
B. Result B
C. Both are equal
Submit answer

"""

r"""
Result A has a higher NDCG because the most relevant document appears at rank 1.
1. Why does ranking matter?
NDCG gives more importance to relevant documents appearing near the top.
Rank	Result A	Result B
1	Highly relevant (3)	Irrelevant (0)
2	Relevant (2)	Highly relevant (3)
3	Irrelevant (0)	Relevant (2)
Result A places its most relevant document first. Result B places an irrelevant document first.

This matters in RAG because the LLM receives retrieved documents as context. Better-ranked documents can make it easier for the LLM to find the information needed to answer.
2. The four retrieval metrics you should know
Metric	What it measures
Precision	Proportion of retrieved documents that are relevant
Recall	Proportion of all relevant documents that were retrieved
MRR	Rank of the first relevant document
NDCG	Quality of the ranking, considering multiple documents and graded relevance
Interview tip: Precision and recall measure retrieval coverage and relevance; MRR and NDCG measure ranking quality.
3. Project 38 — Where we stand
You have covered the main retrieval evaluation concepts:
- Evaluation datasets
- Precision and recall
- Distance thresholds
- Top-K retrieval
- MRR
- NDCG
The next important step is to connect these concepts to actual RAG evaluation: measuring whether the generated answer is faithful to the retrieved context and relevant to the question.
4. Knowledge check
Suppose a RAG system retrieves the correct policy document, but the LLM generates an answer containing a policy that does not exist in that document.

Which evaluation dimension has failed?
A. Faithfulness
B. Recall
C. MRR
D. Precision
Submit answer
"""

"""

Exactly!

Faithfulness measures whether the generated answer is supported by the retrieved context.

In your example:
- Retriever fetched the correct policy document.
- LLM generated an unsupported policy.
- Retrieval succeeded, but generation failed the faithfulness check.
1. Three important RAG evaluation dimensions
Dimension	What it evaluates	Example failure
Context relevance	Are retrieved documents relevant to the question?	Retrieving password policy for a leave question
Faithfulness	Is the answer supported by retrieved context?	Claiming 30 leave days when context says 24
Answer relevance	Does the answer actually address the question?	User asks about leave entitlement, LLM explains password security
These are particularly important for RAG interviews.
2. Let's apply this to your ApexTech project
Suppose the retrieved context says:
Employees can work remotely up to two days per week with prior manager approval.

The LLM responds:
Employees can work remotely up to three days per week without manager approval.

Which evaluation dimension has failed?
A. Faithfulness
B. Context relevance
C. Answer relevance
Submit answer

My answer is A. Explain and continue.
Correct — A. Faithfulness
Exactly. The retrieved context says two days with prior manager approval, but the LLM claims three days without approval.

The LLM has contradicted the source. This is a faithfulness failure.
1. Let's distinguish the three evaluation dimensions
Using the same remote-work policy:

Retrieved context:
Employees can work remotely up to two days per week with prior manager approval.

LLM response	Evaluation
"Employees can work remotely up to three days."	Faithfulness failure
"Employees receive 24 annual leave days."	Answer relevance failure
Retriever fetches an unrelated password policy	Context relevance failure
Notice that the first two examples concern generation, while the third concerns retrieval.
2. How can we improve faithfulness?
Some practical techniques:
1. Explicitly instruct the LLM to answer only from retrieved context.
2. Tell it to say "Information not available" when context is insufficient.
3. Include source references in the prompt.
4. Evaluate generated claims against retrieved documents.
5. Use human evaluation or automated evaluation frameworks.
Your existing build_prompt() already includes instructions to avoid outside knowledge and identify conflicting values. That's a good foundation.
3. Next knowledge check
Suppose the user asks:
How many annual leave days are available?

The retriever fetches the correct documents:
- employee_policy.txt: 20 days.
- apextech_company_manual.pdf: 24 days.
But the LLM answers:
Employees receive 24 days of annual leave.

It does not mention the conflicting 20-day policy.

Which issue is most directly demonstrated?
A. Faithfulness / incomplete representation of retrieved evidence
B. MRR failure
C. Tokenization failure
D. Embedding dimension mismatch
Submit answer
"""

"""
1. Three evaluation dimensions — quick revision
Dimension	What went wrong?
Context relevance	Retrieved documents are unrelated to the question
Faithfulness	Answer contains unsupported or contradictory claims
Answer relevance	Answer does not address the question

A useful way to remember:
- Context relevance → Did we retrieve the right information?
- Faithfulness → Did we stay true to that information?
- Answer relevance → Did we answer the question?
"""

"""
So far, we have evaluated retrieval using metrics and studied generation quality conceptually.

Let's now introduce an evaluation framework called RAGAS (RAG Assessment).

It helps evaluate RAG systems using metrics such as:
RAGAS metric	Purpose
Faithfulness	Are answer claims supported by retrieved context?
Answer Relevancy	Does the answer address the question?
Context Precision	Are relevant retrieved chunks ranked higher?
Context Recall	Does retrieved context contain the information needed for the reference answer?
These are related to the concepts you've already learned, but RAGAS provides a structured evaluation approach.
3. Knowledge check
Suppose a RAG system retrieves five chunks:
- Two are highly relevant.
- Three are completely unrelated.
- The two relevant chunks appear at ranks 4 and 5.
Which metric would be particularly useful for identifying this poor ranking?
A. Context Precision
B. Faithfulness
C. Answer Relevancy
D. Token count
Submit answer

answer - context precision
"""

r"""
Groq (spelled with a q, not to be confused with Elon Musk's Grok) is an AI inference company and cloud API provider known for running open-source Large Language Models (like Llama, Mistral, and OpenAI's open-weight models) at ultra-fast speeds using its custom-built LPU (Language Processing Unit) hardware.

Why Do We Need It in Your RAG Script?

In your RAG pipeline, every question goes through two distinct stages that require two different models:
1. Retrieval (ChromaDB + all-MiniLM-L6-v2): Finds the 3 most relevant paragraphs from your HR PDFs. (ChromaDB is just a search engine—it cannot write sentences or summarize rules.)
2. Generation (Groq): Takes those 3 raw paragraphs + your question, reads them, and writes a clean, human-readable answer.
You need Groq (or an equivalent LLM provider) for Stage 2—turning raw retrieved text chunks into an intelligent answer.

3 Reasons Developers Use Groq Specifically

1. Extreme Speed (Low Latency):
	• Traditional AI providers run models on GPUs, which can take 3–10 seconds to stream an answer.
	• Groq's custom LPU chips are designed specifically for sequential text generation, delivering hundreds of tokens per second—so your RAG answer appears almost instantaneously.
2. No Expensive Local GPU Needed:
	• Running a large model like openai/gpt-oss-120b or Llama-3.3-70B locally on your laptop would require massive VRAM (80GB+ of expensive GPUs).
	• Calling Groq's API lets your lightweight laptop offload the heavy reasoning to Groq's cloud servers while keeping your document search (ChromaDB) local.
3. Generous Free Tier & OpenAI-Compatible API:
	• Groq offers a free developer tier with API keys (GROQ_API_KEY) that makes it ideal for building, testing, and learning RAG pipelines without upfront server costs.

Quick Analogy

• ChromaDB is the librarian who pulls the right 3 pages off the shelf.
• Groq is the analyst who reads those 3 pages in 0.2 seconds and writes a direct answer to your question.


your uvicorn + FastAPI analogy is spot-on.
Just like FastAPI is your application code and Uvicorn is the server engine that runs it and exposes an HTTP endpoint so you can call it, an LLM (like Llama or Mistral) is the "brain/weights," and Groq is the cloud inference server hosting it so your Python code can send requests and get responses via an API.

Can Groq Host All LLMs, or Only a Few?

Groq only hosts a curated list of specific open-weight LLMs—it cannot run every LLM out there. Here is why:
1. Closed-Source Models Are Exclusive:
	• Proprietary models like OpenAI's GPT-4o / GPT-5, Anthropic's Claude, and Google's Gemini are private—only OpenAI, Anthropic, and Google can host them on their own servers.
2. Custom Hardware Compilation (LPU):
	• Unlike standard GPUs where you can easily load almost any open-source model from Hugging Face, Groq runs models on its custom LPU chips. Each model must be specifically compiled and optimized by Groq's engineering team to run on their hardware architecture.
3. Supported Models:
	• Groq hosts a focused selection of popular open-weight models (such as Meta's Llama series, Qwen, Mistral, Gemma, and Whisper for audio), rather than every niche model on the internet.

Quick Mental Model


Layer	Web Development Analogy	Your RAG Pipeline
The Core Software / Brain	FastAPI (your app logic)	The LLM weights (e.g., Llama-3.3-70B)
The Hosting / Execution Engine	Uvicorn (runs on your machine)	Groq Cloud (runs on Groq's LPU servers)
How Your Code Talks to It	HTTP request (localhost:8000)	Groq API (client.chat.completions.create(...))

"""

"""
Exactly!

The retrieved context supports 24 days, but the LLM generates 20 days. The answer contradicts the retrieved evidence.

This is a faithfulness failure.
1. Understand the distinction between RAGAS metrics
Metric	What it checks
Faithfulness	Is the generated answer supported by the retrieved context?
Answer Relevancy	Does the generated answer address the question?
Context Precision	Are relevant chunks ranked higher than irrelevant ones?
Context Recall	Does the retrieved context contain the information needed for the reference answer?

One important distinction:

Faithfulness and answer correctness are not identical.

An answer can be faithful to retrieved context but still be factually incorrect if the retrieved context itself is outdated or wrong.

For example, if an outdated document says 20 days and the LLM faithfully repeats 20 days, faithfulness may be high even though the current policy might say 24 days.
2. Moving towards practical evaluation
Let's now connect RAGAS to your existing project.

Your pipeline currently looks like this:
"""

"""

User question
ChromaDB retrieval
Retrieved context
Groq LLM
Generated answer
RAGAS evaluates different stages of this pipeline using questions, retrieved contexts, generated answers and, for some metrics, reference answers.
3. Next knowledge check
Suppose:
- The reference answer says 24 days.
- The retrieved context contains the correct 24-day policy.
- The LLM answers 24 days.
- However, the LLM also adds an unrelated paragraph about the company's working hours.
Which metric would most directly identify that the answer contains unnecessary information and is not focused on the question?
A. Answer Relevancy
B. Context Recall
C. Context Precision
D. Embedding similarity
Submit answer

"""

"""
The correct answer is A — Answer Relevancy.

Let's understand the distinction.
1. Why A is correct
The user asked only about annual leave entitlement.

The LLM correctly answered 24 days but added an unnecessary paragraph about working hours.

The answer contains the requested information, but it is not sufficiently focused on the question.

Answer Relevancy evaluates how well the generated response addresses the user's question.
2. Why C is incorrect
Context Precision evaluates the quality and ranking of retrieved documents, not the relevance of the generated answer.

In this example, the retrieved context was correct. The problem occurred during answer generation.
3. Quick comparison
Situation	Evaluation metric
Retrieved irrelevant documents	Context Precision
Failed to retrieve necessary information	Context Recall
Generated unsupported claims	Faithfulness
Generated unnecessary or off-topic content	Answer Relevancy
Next knowledge check
Suppose the user asks:
What is the company's password policy?

The retriever fetches three documents, but none contains the password policy. The LLM cannot answer because the necessary information was never retrieved.

Which RAGAS metric would identify this problem most directly?
A. Context Recall
B. Faithfulness
C. Answer Relevancy
D. Context Precision
Submit answer
"""

"""

Correct — A. Context Recall
Exactly!

The retriever failed to fetch the necessary password policy information. This is a Context Recall failure.
1. Why?
The reference information exists in the knowledge base, but the retrieved documents don't contain it.

For example:
- Expected information: Passwords must be changed every 90 days.
- Retrieved documents: Remote work, annual leave and expense reimbursement.
- Result: The LLM cannot provide the required password policy from the supplied context.
Context Recall measures whether the retrieved context contains the information needed to answer the question.
2. RAGAS metrics — final revision
Metric	What it measures
Faithfulness	Whether the answer is supported by retrieved context
Answer Relevancy	Whether the answer addresses the question
Context Precision	Whether relevant context is ranked higher
Context Recall	Whether the retrieved context contains the necessary information
Interview tip: Context Recall is about missing information; Context Precision is about irrelevant information among retrieved results.
3. Where we go next
We have covered the conceptual foundation of RAG evaluation. Next, we'll implement a small practical evaluation using your existing RAG pipeline.

We'll use your five-question evaluation dataset and examine:
1. Questions
2. Retrieved contexts
3. Generated answers
4. Reference answers
5. Evaluation scores
We'll avoid unnecessary Groq API calls and use a small number of examples first.
One final knowledge check
If a RAG system retrieves all the necessary information, but the LLM invents an additional policy that isn't present in any retrieved document, which metric detects this?
A. Context Recall
B. Faithfulness
C. Context Precision
D. MRR
Submit answer
"""

"""

Correct — B. Faithfulness
Exactly!

The retriever successfully fetched all necessary information, but the LLM invented an additional policy that wasn't in the retrieved context.

That's a faithfulness failure, also commonly described as hallucination in this situation.

Let's move to the practical evaluation exercise using your existing RAG project. 
We'll reuse your working pipeline rather than build another one.
Project 38 — Practical RAG evaluation
Exercise 1: Capture the complete RAG output
Currently, your 37_langchain_rag_pipeline.py performs these operations:
1. Loads policy documents.
2. Retrieves relevant chunks from ChromaDB.
3. Builds a prompt.
4. Sends the prompt to Groq.
5. Prints the generated answer.
For evaluation, we need to capture three things separately:
- Question: What did the user ask?
- Retrieved contexts: What information did ChromaDB return?
- Answer: What did the LLM generate?

1. Modify 37_langchain_rag_pipeline.py

We will make a small change to the main() function so that it displays the three evaluation components separately.

Find the section where you generate the answer:
"""