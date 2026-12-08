r"""
from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHROMA_FOLDER = PROJECT_ROOT / "chroma_db"

COLLECTION_NAME = "company_policy_chunks"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

TOP_K = 2
DISTANCE_THRESHOLD = 0.70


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


def main():
    print("Loading embedding model...")
    model = SentenceTransformer(MODEL_NAME)

    client = chromadb.PersistentClient(
        path=str(CHROMA_FOLDER)
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    total_correct_sources = 0
    total_retrieved_sources = 0
    total_expected_sources = 0
    abstentions = 0

    print("\nStarting retrieval evaluation...\n")

    for index, test_case in enumerate(evaluation_dataset, start=1):

        question = test_case["question"]
        expected_sources = set(test_case["expected_sources"])

        query_embedding = model.encode([question])

        results = collection.query(
            query_embeddings=query_embedding.tolist(),
            n_results=TOP_K,
        )

        retrieved_sources = set()

        for metadata, distance in zip(
            results["metadatas"][0],
            results["distances"][0],
        ):
            if distance <= DISTANCE_THRESHOLD:
                source = Path(metadata["source"]).name
                retrieved_sources.add(source)

        correct_sources = retrieved_sources & expected_sources

        if not retrieved_sources:
            abstentions += 1

        total_correct_sources += len(correct_sources)
        total_retrieved_sources += len(retrieved_sources)
        total_expected_sources += len(expected_sources)

        print(f"Test {index}: {question}")
        print("Expected:", expected_sources)
        print("Retrieved:", retrieved_sources)
        print("Correct:", correct_sources)
        print("Abstained:", not retrieved_sources)
        print("-" * 60)

    precision = (
        total_correct_sources / total_retrieved_sources
        if total_retrieved_sources else 0
    )

    recall = (
        total_correct_sources / total_expected_sources
        if total_expected_sources else 0
    )

    f1_score = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Top-K: {TOP_K}")
    print(f"Distance threshold: {DISTANCE_THRESHOLD}")
    print(f"Total test questions: {len(evaluation_dataset)}")
    print(f"Total abstentions: {abstentions}")
    print(f"Precision: {precision:.2%}")
    print(f"Recall: {recall:.2%}")
    print(f"F1 Score: {f1_score:.2%}")


if __name__ == "__main__":
    main()
"""
r"""
Step 2. Run it
From your project root:
python .\04_python_engineering\38_automated_retrieval_evaluation.py
This script makes no Groq API calls. It only generates embeddings and queries ChromaDB.
Step 3. Understand what we've automated
- TOP_K = 3: retrieve at most three chunks per question.
- DISTANCE_THRESHOLD = 0.50: accept only chunks whose distance is at most 0.50.
- expected_sources: our manually defined evaluation labels.
- retrieved_sources: sources actually retrieved.
- correct_sources: intersection of expected and retrieved sources.
The script calculates aggregate source-level precision and recall. These are teaching metrics based on our current labels, not a definitive benchmark of retrieval quality. The maternity question is an abstention test and should be assessed separately from answerable questions.

Run the script and share the output. We'll check whether the automated results match what we observed manually.
"""

r"""
Actual output --


Starting retrieval evaluation...

Test 1: How often should employees change their passwords?
Expected: {'apextech_company_manual.pdf'}
Retrieved: {'apextech_company_manual.pdf'}
Correct: {'apextech_company_manual.pdf'}
Abstained: False
------------------------------------------------------------
Test 2: How many days can employees work remotely?
Expected: {'apextech_company_manual.pdf'}
Retrieved: {'company_manual.pdf', 'apextech_company_manual.pdf'}
Correct: {'apextech_company_manual.pdf'}
Abstained: False
------------------------------------------------------------
Test 3: How many annual paid leave days are available?
Expected: {'employee_policy.txt', 'apextech_company_manual.pdf'}
Retrieved: {'employee_policy.txt', 'apextech_company_manual.pdf'}
Correct: {'employee_policy.txt', 'apextech_company_manual.pdf'}
Abstained: False
------------------------------------------------------------
Test 4: When should business travel receipts be submitted?
Expected: {'apextech_company_manual.pdf'}
Retrieved: set()
Correct: set()
Abstained: True
------------------------------------------------------------
Test 5: What is the maternity leave policy?
Expected: set()
Retrieved: set()
Correct: set()
Abstained: True
------------------------------------------------------------

========== EVALUATION SUMMARY ==========
Top-K: 3
Distance threshold: 0.5
Total test questions: 5
Total abstentions: 2
Precision: 80.00%
Recall: 80.00%

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""

r"""
Look closely at lines 77–98 of your code—that is the exact engine making this an automated evaluation rather than a manual test script:

1. Automatic Filtering (DISTANCE_THRESHOLD = 0.50)

Instead of you manually reading chunks to decide if they are relevant, your code enforces a strict mathematical gatekeeper:
python
if distance <= DISTANCE_THRESHOLD:
    source = Path(metadata["source"]).name
    retrieved_sources.add(source)
Use code with caution.
If ChromaDB returns chunks with a distance > 0.50 (for example, on Test 5: maternity leave), retrieved_sources stays completely empty (set()), automatically triggering an abstention (Abstained: True).

2. Automated Answer-Key Grading (set Intersection)

Instead of you visually checking whether the right document showed up, Python compares the system's output against your evaluation_dataset answer key using set math:
python
correct_sources = retrieved_sources & expected_sources
Use code with caution.
• Test 3 requires both employee_policy.txt and apextech_company_manual.pdf. The & operator automatically calculates whether it found 0, 1, or both.

3. Automated Metric Aggregation (Precision & Recall)

At the end of the loop, the script aggregates every test case into two industry-standard evaluation metrics with zero human input:
• Precision (total_correct_sources / total_retrieved_sources): Out of all the files the retriever pulled up, what percentage were actually relevant? (Penalizes noisy/irrelevant retrievals.)
• Recall (total_correct_sources / total_expected_sources): Out of all the files that should have been found across Tests 1–4, what percentage did the retriever actually catch? (Penalizes missed documents.)

4. Why This Matters in Practice

Because everything is automated, you can now treat Precision and Recall like a scoreboard whenever you tune your RAG pipeline:
1. Run the script with DISTANCE_THRESHOLD = 0.50 → say you get 80% Recall, 1 abstention.
2. Change DISTANCE_THRESHOLD = 0.40 or TOP_K = 5 and hit Run again → in 2 seconds, the script tells you mathematically whether your change improved or broke your retriever.
(One subtle detail to watch in your code: total_abstentions counts any test where retrieved_sources is empty—even if the question was supposed to have an answer like Test 1. If a valid question gets abstained on, total_expected_sources still counts it, which automatically lowers your Recall score!)
Would you like to see how to separate "True Abstentions" (correctly staying silent on Test 5) from "False Abstentions" (accidentally staying silent on Tests 1–4), or see how to plug Groq into this exact loop to evaluate the generated answers too?

"""
r"""
Good! The automated evaluation is working, and it has exposed an important retrieval problem that we didn't notice in the earlier manual tests.

Let's examine the results.
1. Test-by-test analysis
Test	Result	Interpretation
Password	Pass	Correct source retrieved.
Remote work	Partial	Correct source retrieved, but an additional source was also retrieved.
Annual leave	Pass	Both conflicting sources retrieved.
Expense reimbursement	Fail	Relevant source was rejected by the threshold.
Maternity leave	Pass	Correctly abstained.

2. Why did expense reimbursement fail?
Your threshold is:
DISTANCE_THRESHOLD = 0.50



But the relevant ApexTech document had a distance of approximately 0.5913 in our earlier experiment.

Since:
\[
0.5913 > 0.50
\]

The relevant document was rejected.

This is a false negative: relevant information exists, but the retrieval system fails to accept it.
3. Understanding the 80% precision and recall
Your script calculates source-level metrics.
- Precision = 80%: four of the five retrieved source instances were relevant.
- Recall = 80%: four of the five expected source instances were retrieved.
The maternity question is excluded from the recall denominator because it has no expected source. However, its empty retrieval also contributes nothing to the precision denominator.

One limitation: these aggregate metrics don't distinguish the quality of each individual query. We should also report answerable-query performance and abstention separately.
4. Next experiment: Change only the threshold
Let's test whether increasing the threshold recovers the expense document.

In your script, change:
DISTANCE_THRESHOLD = 0.50



to:
DISTANCE_THRESHOLD = 0.70



Do not change TOP_K or anything else.

Run:
python .\04_python_engineering\38_automated_retrieval_evaluation.py


Before running, one question:

What do you expect to happen to the number of retrieved documents when we increase the distance threshold from 0.50 to 0.70?

A. It will decrease.

B. It will increase or remain the same.

C. It will remain exactly the same.
"""

r"""
for threshld - 0.70

Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.

Starting retrieval evaluation...

Test 1: How often should employees change their passwords?
Expected: {'apextech_company_manual.pdf'}
Retrieved: {'apextech_company_manual.pdf', 'employee_policy.txt', 'company_manual.pdf'}
Correct: {'apextech_company_manual.pdf'}
Abstained: False
------------------------------------------------------------
Test 2: How many days can employees work remotely?
Expected: {'apextech_company_manual.pdf'}
Retrieved: {'apextech_company_manual.pdf', 'employee_policy.txt', 'company_manual.pdf'}
Correct: {'apextech_company_manual.pdf'}
Abstained: False
------------------------------------------------------------
Test 3: How many annual paid leave days are available?
Expected: {'apextech_company_manual.pdf', 'employee_policy.txt'}
Retrieved: {'apextech_company_manual.pdf', 'employee_policy.txt'}
Correct: {'apextech_company_manual.pdf', 'employee_policy.txt'}
Abstained: False
------------------------------------------------------------
Test 4: When should business travel receipts be submitted?
Expected: {'apextech_company_manual.pdf'}
Retrieved: {'apextech_company_manual.pdf', 'company_manual.pdf'}
Correct: {'apextech_company_manual.pdf'}
Abstained: False
------------------------------------------------------------
Test 5: What is the maternity leave policy?
Expected: set()
Retrieved: {'apextech_company_manual.pdf', 'employee_policy.txt', 'company_manual.pdf'}
Correct: set()
Abstained: False
------------------------------------------------------------

========== EVALUATION SUMMARY ==========
Top-K: 3
Distance threshold: 0.7
Total test questions: 5
Total abstentions: 0
Precision: 38.46%
Recall: 100.00%

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""

r"""
Correct! B is the right answer. Increasing the distance threshold allows more documents to pass the filter; it cannot reduce the accepted set, assuming the retrieved top-K results remain unchanged.

Your experiment demonstrates an important trade-off.
1. Compare the results
SOURCE-LEVEL RETRIEVAL METRICS
Threshold 0.5080%
Precision
80%
Recall
Threshold 0.7038.46%
Precision
100%
Recall
Observation	0.50	0.70
Relevant sources retrieved	4/5	5/5
Irrelevant sources retrieved	1	8
Abstentions	2	0
The source-level counts above use the expected-source labels in your evaluation dataset.
2. The most important observation
Look at the maternity leave test.

At threshold 0.50:
- No documents passed.
- System abstained.
- Correct behaviour.
At threshold 0.70:
- All three sources passed.
- None contained the maternity leave policy.
- The system would now send irrelevant context to the LLM.
This is a false positive retrieval problem.

So, increasing the threshold recovered the expense policy but also allowed irrelevant documents through.
3. What should we learn from this?
There is no universally correct distance threshold.
- Too strict → relevant documents rejected (low recall).
- Too relaxed → irrelevant documents accepted (low precision).
The correct threshold must be calibrated using a sufficiently large, representative evaluation dataset.

Also, your Hugging Face warning is harmless. It doesn't indicate a retrieval failure; the model has loaded and the evaluation completed.
4. Next exercise: Understand the effect of Top-K
So far, we've kept:
TOP_K = 3
Let's investigate whether retrieving fewer chunks can improve precision.

Question: Suppose the three nearest chunks have these distances:
Rank	Distance	Relevance
1	0.25	Relevant
2	0.35	Relevant
3	0.48	Irrelevant
With TOP_K = 2 and threshold 0.50, what happens?
A. Two relevant chunks are retrieved; precision is 100%.
B. Three chunks are retrieved; precision is 66.7%.
C. Only one relevant chunk is retrieved; precision is 50%.
D. No chunks are retrieved.
Submit answer
"""

r"""
Correct! A is the right answer.

With TOP_K = 2, ChromaDB returns only the two nearest chunks.
Rank	Distance	Relevance	Retrieved?
1	0.25	Relevant	Yes
2	0.35	Relevant	Yes
3	0.48	Irrelevant	No

Both retrieved chunks pass the 0.50 threshold.
\[
Precision = \frac{2}{2}\times100 = 100\%
\]

Important: Top-K limits how many chunks are retrieved. The distance threshold determines which retrieved chunks are accepted. They perform different jobs.
Next exercise — Change Top-K in your actual script
In 38_automated_retrieval_evaluation.py, change:

TOP_K = 3
DISTANCE_THRESHOLD = 0.70

TOP_K = 2
DISTANCE_THRESHOLD = 0.70
"""

r"""
Good. Your experiment shows that reducing TOP_K from 3 to 2 improved precision while maintaining recall.
1. Compare both experiments
DISTANCE THRESHOLD = 0.70
Metric	Top-K = 3	Top-K = 2
Precision	38.46%	50.00%
Recall	100%	100%
Abstentions	0	0
"""

r"""
Reducing Top-K removed some irrelevant sources without losing any expected sources in this small dataset.
2. But notice the maternity leave result
Even with Top-K = 2, the system retrieved:
- apextech_company_manual.pdf
- employee_policy.txt
Neither contains the maternity leave policy.

Therefore, the system did not abstain.

This demonstrates that Top-K alone cannot determine whether retrieved documents are relevant. The distance threshold is still important.
3. What have we learned?
We have now experimented with two retrieval controls:
- Distance threshold: Controls how far away a retrieved chunk can be before rejection.
- Top-K: Controls the maximum number of nearest chunks considered.
Both influence precision and recall. We need to tune them together.

One qualification: our evaluation uses unique source filenames rather than individually judged chunks. It's useful for learning, but it can hide irrelevant chunks from an otherwise relevant source.
4. Next: Add F1 score to our evaluation
Precision and recall can move in opposite directions. F1 combines both into a single metric:
\[
F1 = 2 \times \frac{Precision \times Recall}{Precision+Recall}
\]

For your current result:
\[
F1 = 2 \times \frac{0.5 \times 1.0}{0.5+1.0}
= 0.6667
\]

F1 = 66.67%
Your next task: Add this calculation immediately after the precision and recall calculations in 38_automated_retrieval_evaluation.py:

Run the script with your existing settings (TOP_K = 2, threshold 0.70) and share the output
"""

r"""
Excellent! Your F1 calculation is correct.
Current retrieval evaluation50%
Precision
100%
Recall
66.67%
F1 score


Configuration: Top-K = 2, distance threshold = 0.70

1. What does this F1 score tell us?
Your system has perfect recall according to the current source labels, but only 50% precision.

In other words:
- It retrieves all expected sources.
- It also retrieves several irrelevant sources.
- F1 reflects the balance between these two metrics.
Important limitation: This aggregate F1 is calculated from pooled source counts, not the average F1 across individual questions. Also, our evaluation labels need further refinement before treating this as a reliable benchmark.
2. One improvement to our evaluation
Our current calculation includes the maternity question in the total precision calculation. That question has no expected sources, so it is better to evaluate it separately as an abstention test.

For now, let's leave the code unchanged and understand the concept.
Knowledge check
Suppose two retrieval systems have these results:
Metric	System A	System B
Precision	90%	70%
Recall	50%	90%
"""

r"""
- System B has better recall (90%): it retrieves a larger proportion of all relevant documents available.
- System A has better precision (90%): a larger proportion of the documents it retrieves are relevant.
The choice depends on the application:
- For legal or medical document retrieval, missing important information can be costly, so higher recall may be preferable.
- For a system where irrelevant context increases cost or confuses the LLM, higher precision may be preferable.
Neither system is automatically better in every situation.
1. Compare their F1 scores
F1 balances precision and recall.

System A:
\[
F1 = \frac{2 \times 0.9 \times 0.5}{0.9+0.5}
=64.29\%
\]
System B:
\[
F1 = \frac{2 \times 0.7 \times 0.9}{0.7+0.9}
=78.75\%
\]
System B has the higher F1 score because its stronger recall compensates for its lower precision.
2. Next practical improvement — evaluate abstention separately
Our current script calculates precision, recall and F1 across all five questions. But we have two different types of questions:
- Answerable questions (4): Relevant information exists in the documents.
- Unanswerable questions (1): Maternity leave information is absent.
We should measure these separately.

For the unanswerable question, we want to know whether the system correctly abstains.

Let's introduce one additional metric:
\[
\text{Abstention Accuracy} =
\frac{\text{Correct abstentions}}{\text{Unanswerable questions}}
\]
For example, if the system correctly abstains on the maternity question, its abstention accuracy is 100%.
Knowledge check
With TOP_K = 2 and DISTANCE_THRESHOLD = 0.70, your actual maternity test retrieved two irrelevant sources.

What should the system have done?
Generate an answer using the two closest documents.
Abstain because neither retrieved source contains the requested policy.
Choose the source with the lower distance.
Submit answer
"""

r"""
The system should abstain because retrieving the nearest documents does not mean those documents contain the answer.

This is an important distinction:
- Similarity search: Finds the closest available documents.
- Relevance evaluation: Determines whether those documents actually answer the question.
- Abstention: Prevents the LLM from generating an unsupported answer.
Our current maternity test exposes a weakness: the distance threshold of 0.70 is too permissive for this query.
Practical improvement — separate answerable and unanswerable tests
We'll modify the evaluation script to calculate:
1. Precision, recall and F1 for answerable questions only.
2. Abstention accuracy for unanswerable questions.
3. Number of false abstentions on answerable questions.
4. Number of false acceptances on unanswerable questions.
This gives us a more meaningful evaluation.
Step 1. Replace your existing script
Open 04_python_engineering/38_automated_retrieval_evaluation.py and replace its contents with this version.
"""


from pathlib import Path

import chromadb
from sentence_transformers import SentenceTransformer


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHROMA_FOLDER = PROJECT_ROOT / "chroma_db"

COLLECTION_NAME = "company_policy_chunks"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

TOP_K = 2
DISTANCE_THRESHOLD = 0.70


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


def main():

    print("Loading embedding model...")
    model = SentenceTransformer(MODEL_NAME)

    client = chromadb.PersistentClient(
        path=str(CHROMA_FOLDER)
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    # Metrics for answerable questions
    total_correct_sources = 0
    total_retrieved_sources = 0
    total_expected_sources = 0

    # Abstention metrics
    unanswerable_questions = 0
    correct_abstentions = 0
    false_acceptances = 0
    false_abstentions = 0

    print("\nStarting retrieval evaluation...\n")

    for index, test_case in enumerate(evaluation_dataset, start=1):

        question = test_case["question"]
        expected_sources = set(test_case["expected_sources"])

        query_embedding = model.encode([question])

        results = collection.query(
            query_embeddings=query_embedding.tolist(),
            n_results=TOP_K,
        )

        retrieved_sources = set()

        for metadata, distance in zip(
            results["metadatas"][0],
            results["distances"][0],
        ):
            if distance <= DISTANCE_THRESHOLD:
                source = Path(metadata["source"]).name
                retrieved_sources.add(source)

        correct_sources = retrieved_sources & expected_sources

        is_answerable = bool(expected_sources)
        abstained = not bool(retrieved_sources)

        if is_answerable:

            total_correct_sources += len(correct_sources)
            total_retrieved_sources += len(retrieved_sources)
            total_expected_sources += len(expected_sources)

            if abstained:
                false_abstentions += 1

        else:

            unanswerable_questions += 1

            if abstained:
                correct_abstentions += 1
            else:
                false_acceptances += 1

        print(f"Test {index}: {question}")
        print("Expected:", expected_sources)
        print("Retrieved:", retrieved_sources)
        print("Correct:", correct_sources)
        print("Answerable:", is_answerable)
        print("Abstained:", abstained)
        print("-" * 60)

    # Calculate answerable-question retrieval metrics
    precision = (
        total_correct_sources / total_retrieved_sources
        if total_retrieved_sources else 0
    )

    recall = (
        total_correct_sources / total_expected_sources
        if total_expected_sources else 0
    )

    f1_score = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    # Calculate abstention accuracy
    abstention_accuracy = (
        correct_abstentions / unanswerable_questions
        if unanswerable_questions else 0
    )

    print("\n========== EVALUATION SUMMARY ==========")
    print(f"Top-K: {TOP_K}")
    print(f"Distance threshold: {DISTANCE_THRESHOLD}")

    print("\n--- Answerable Questions ---")
    print(f"Correct sources: {total_correct_sources}")
    print(f"Retrieved sources: {total_retrieved_sources}")
    print(f"Expected sources: {total_expected_sources}")
    print(f"Precision: {precision:.2%}")
    print(f"Recall: {recall:.2%}")
    print(f"F1 Score: {f1_score:.2%}")
    print(f"False abstentions: {false_abstentions}")

    print("\n--- Unanswerable Questions ---")
    print(f"Total unanswerable questions: {unanswerable_questions}")
    print(f"Correct abstentions: {correct_abstentions}")
    print(f"False acceptances: {false_acceptances}")
    print(f"Abstention accuracy: {abstention_accuracy:.2%}")


if __name__ == "__main__":
    main()

r"""
Step 2. Run the script
python .\04_python_engineering\38_automated_retrieval_evaluation.py
No Groq API calls are made.
Step 3. Understand the new metrics
Metric	What it measures
Precision	Proportion of retrieved sources that are relevant, for answerable questions.
Recall	Proportion of expected relevant sources successfully retrieved.
F1	Balance between precision and recall.
False abstentions	Answerable questions for which no source was retrieved.
False acceptances	Unanswerable questions for which at least one source was accepted.
Abstention accuracy	Proportion of unanswerable questions correctly rejected.
Expected result based on your previous output: With Top-K 2 and threshold 0.70, 
answerable-query precision should be 62.50%, recall 100%, F1 approximately 76.92%, and maternity abstention accuracy 0%.

This is a more meaningful evaluation because the maternity test no longer artificially reduces answerable-query precision.

Run it and share the output. We'll then discuss how to improve the system's ability to recognise irrelevant 
context without rejecting valid documents.
"""

r"""
Excellent. Your revised evaluation script is working correctly, and the results reveal an important weakness in your RAG system.
1. Evaluation results
Answerable questions
62.5%
Precision
100%
Recall
76.92%
F1


Unanswerable questions
0%
Abstention accuracy
1
False acceptance


2. What should we conclude?
Your system retrieves all five expected source instances across the four answerable questions.

However, it also retrieves three irrelevant source instances.

More importantly, it fails the maternity leave test: 
it accepts two sources even though neither contains the requested information.

This demonstrates that retrieval similarity alone cannot reliably establish whether a document contains an answer.
3. The next improvement: Query-specific relevance checking
We have two possible approaches:

Approach A — Better retrieval
- Improve chunk boundaries.
- Experiment with different embedding models.
- Tune Top-K and distance thresholds.

- Use a reranker to reorder retrieved chunks.
Approach B — Add a relevance-checking stage
- Retrieve candidate chunks from ChromaDB.
- Check whether each chunk actually addresses the question.
- Pass only relevant chunks to the LLM.
- Abstain if no relevant chunks remain.
For practical RAG engineering, I recommend learning both, starting with Approach A and then implementing Approach B.
4. One important question before proceeding
A reranker is particularly relevant to your earlier Corporate Memory RAG project, 
where retrieval latency and reranking cost were concerns.

Which approach would you prefer to learn first?
A. Retrieval optimization

Improve chunking, embeddings, Top-K, thresholds and reranking.
B. Relevance checking

Add a separate stage to determine whether retrieved chunks actually answer the question.
Continue
"""

r"""
This updated script is a major upgrade over your first version: 
it separates answerable questions (Tests 1–4) from unanswerable questions (Test 5) 
and introduces the F1 Score and Abstention Accuracy so a single metric doesn't mislead you when 
tuning TOP_K and DISTANCE_THRESHOLD.

1. What Changed at the Top (Hyperparameters)

• TOP_K = 2 (down from 3): Pulls fewer chunks per query, which reduces noise and helps keep Precision high.
• DISTANCE_THRESHOLD = 0.70 (up from 0.50): Allows chunks with slightly higher embedding distance
 (less strict similarity) to pass through. This helps catch valid answers 
 (increasing Recall) without accidentally blocking legitimate matches.

2. The Core Logic Upgrade: Splitting Answerable vs. Unanswerable

In your previous script, abstentions were lumped together. 
Here, two boolean flags separate every test case into a clear 2×2 matrix:
python
is_answerable = bool(expected_sources)   # True for Tests 1–4, False for Test 5
abstained = not bool(retrieved_sources)  # True if no chunk had distance <= 0.70
Use code with caution.

Scenario	is_answerable	abstained	Metric Tracked	What It Means
Good Retrieval	True (Tests 1–4)	False	total_correct_sources	System found documents; graded for Precision & Recall.
False Abstention	True (Tests 1–4)	True	false_abstentions += 1	Bad: System stayed silent even though an answer existed (threshold too strict).
Correct Abstention	False (Test 5)	True	correct_abstentions += 1	Good: System properly refused an out-of-scope question.
False Acceptance	False (Test 5)	False	false_acceptances += 1	Bad: System retrieved irrelevant chunks for maternity leave (threshold too loose).


3. New Summary Metrics Explained


A. F1 Score (For Answerable Questions)

python
f1_score = 2 * precision * recall / (precision + recall)
Use code with caution.
• Why you need it: Raising DISTANCE_THRESHOLD to 0.70 boosts Recall 
(fewer missed documents) but can hurt Precision 
(more irrelevant files sneaking in). The F1 Score is the harmonic mean of both—giving you one balanced number to 
judge whether TOP_K = 2 and DISTANCE_THRESHOLD = 0.70 is actually better than TOP_K = 3 and 0.50.

B. Abstention Accuracy (For Unanswerable Questions)

python
abstention_accuracy = correct_abstentions / unanswerable_questions
Use code with caution.
• Measures what percentage of out-of-scope questions (like Test 5) your retriever 
successfully blocked before they ever reach the LLM. 
With 1 unanswerable question in your dataset, this will either be 100.00% 
(if 0.70 blocks maternity leave) or 0.00% (if 0.70 is too loose and lets a chunk through).

4. One Subtle Catch to Watch Out For

Notice that TOP_K = 2 on Test 3:
• Test 3 expects 2 distinct files: "employee_policy.txt" and "apextech_company_manual.pdf".
• If the top 2 closest chunks in ChromaDB both come from "apextech_company_manual.pdf", retrieved_sources 
(a set) will only have 1 unique filename, capping Test 3's maximum possible recall at 50% (1 / 2) 
unless TOP_K is at least 3 or 4.
If you share the terminal output when you run this script, 
I can help you interpret your exact Precision, Recall, and Abstention scores and 
recommend the ideal TOP_K and DISTANCE_THRESHOLD values.

"""
r"""
Your script now evaluates retrieval quality using:
- Precision: How many retrieved sources are relevant?
- Recall: How many expected sources were retrieved?
- F1 score: Balance between precision and recall.
- Abstention accuracy: Does the system correctly abstain when no relevant information exists?
- False acceptance: Does it retrieve documents for an unanswerable question?
- False abstention: Does it fail to retrieve documents for an answerable question?
One important limitation: your current evaluation uses source-level metrics, not chunk-level metrics. It also has only five test questions, so the results are useful for learning but not sufficient to judge production performance.
What next?
I recommend moving to Project 39 — Automated RAG Generation Evaluation.

So far, we have evaluated whether the correct documents are retrieved. Now we need to evaluate whether the LLM generates a good answer from those documents.
Project 39 learning plan
Step	What we will implement
1	Create a generation evaluation dataset with expected answers
2	Run the complete RAG pipeline for each question
3	Evaluate faithfulness — is the answer supported by retrieved context?
4	Evaluate answer relevance — does it answer the question?
5	Evaluate context relevance — is the retrieved context useful?
6	Calculate evaluation scores
7	Compare results and identify failure cases

We will initially implement the evaluation ourselves using Python, without introducing RAGAS. This will help you understand the underlying logic before using an evaluation framework.
Why this matters for your AI/ML interview
You should be able to explain:
I evaluated my RAG pipeline at both retrieval and generation levels. For retrieval, I used Precision, Recall and F1 score, along with abstention checks. For generation, I evaluated faithfulness, answer relevance and context relevance to identify hallucinations and irrelevant responses.

"""
"""
Let's start Project 39 — Automated RAG Generation Evaluation.

In Project 38, we evaluated whether the retriever finds the right documents. Now we'll evaluate whether the LLM produces a correct, relevant and context-supported answer.
Step 1 — Create the generation evaluation dataset
We will reuse the same five questions from Project 38, but add two new fields:
- expected_answer: What a good answer should contain.
- expected_sources: Which documents should support the answer.
Create a new file:

04_python_engineering/39_rag_generation_evaluation.py

Add this code:
"""