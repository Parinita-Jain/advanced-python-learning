import json
import os

from dotenv import load_dotenv
from groq import Groq

load_dotenv(override=True)

MODEL_NAME = "openai/gpt-oss-120b"

from pathlib import Path

from importlib import import_module

# Import reusable functions from Project 37
rag_pipeline = import_module("37_langchain_rag_pipeline")

initialize_vector_store = rag_pipeline.initialize_vector_store
run_rag_query = rag_pipeline.run_rag_query


evaluation_dataset = [
    {
        "question": "How often should employees change their passwords?",
        "expected_answer": (
            "Employees must change their passwords every 90 days. "
            "Multi-factor authentication (MFA) must be enabled."
        ),
        "expected_sources": ["apextech_company_manual.pdf"],
    },
    {
        "question": "How many days can employees work remotely?",
        "expected_answer": (
            "Employees can work remotely up to two days per week, "
            "with prior approval through the HR portal."
        ),
        "expected_sources": ["apextech_company_manual.pdf"],
    },
    {
        "question": "How many annual paid leave days are available?",
        "expected_answer": (
            "There is conflicting information. The employee policy "
            "mentions 20 days, while the ApexTech company manual "
            "mentions 24 days of annual leave."
        ),
        "expected_sources": [
            "employee_policy.txt",
            "apextech_company_manual.pdf",
        ],
    },
    {
        "question": "When should business travel receipts be submitted?",
        "expected_answer": (
            "Business travel receipts must be submitted within "
            "15 days."
        ),
        "expected_sources": ["apextech_company_manual.pdf"],
    },
    {
        "question": "What is the maternity leave policy?",
        "expected_answer": (
            "The available documents do not contain sufficient "
            "information about the maternity leave policy."
        ),
        "expected_sources": [],
    },
]

def main():

    vector_store = initialize_vector_store()

    print("\n========== STARTING GENERATION EVALUATION ==========")

    for index, test_case in enumerate(evaluation_dataset, start=1):

        question = test_case["question"]

        print(f"\n\n========== TEST {index} ==========")
        print("Question:", question)

        result = run_rag_query(
            vector_store,
            question
        )

        retrieved_results = result["retrieved_results"]
        answer = result["answer"]

        retrieved_sources = {
            Path(document.metadata.get("source", "Unknown")).name
            for document, distance in retrieved_results
        }

        print("\nExpected sources:", test_case["expected_sources"])
        print("Retrieved sources:", retrieved_sources)

        print("\n--- Retrieved Contexts ---")

        for document, distance in retrieved_results:

            print("\nSource:", Path(
                document.metadata.get("source", "Unknown")
            ).name)

            print("Distance:", round(distance, 4))
            print("Content:", document.page_content)

        print("\n--- Expected Answer ---")
        print(test_case["expected_answer"])

        print("\n--- Generated Answer ---")
        print(answer)

        print("\n" + "=" * 70)


if __name__ == "__main__":
    main()


"""
Important
 This will make Groq API calls for the answerable questions. The maternity question should be handled through abstention without an LLM call if retrieval returns no accepted chunks.

Also, your existing Project 37 initialization calls Chroma.from_documents() each time. Since you use deterministic IDs, repeated runs should update existing IDs rather than continually duplicate them. However, stale chunks from older document versions can remain; we'll address ingestion reliability separately.
What I want you to check
After running it, share the output. We'll check:
- Did all five questions execute?
- Did the annual leave question identify both conflicting policies?
- Did the maternity question correctly abstain?
- Did the generated answers match the retrieved evidence?
Then Step 3: We'll implement automated faithfulness evaluation. This is where the actual generation evaluation begins.
"""

r"""
Note: These expected answers are reference answers for our evaluation exercise, based on the policy details we've been using. The conflicting leave figures are intentionally preserved.
Understand the three evaluation dimensions
1. Faithfulness

Does the generated answer contain only information supported by the retrieved documents?

Example: Retrieved context says passwords must be changed every 90 days. The LLM says every 60 days.
Unfaithful answer

2. Answer relevance

Does the generated answer actually address the user's question?

Example: User asks about remote working days. The LLM explains the company's password policy.
Irrelevant answer

3. Context relevance

Are the retrieved documents relevant to the question?

Example: User asks about maternity leave, but the retriever returns password and expense policies.
Irrelevant context

Your task
1. Create the file.
2. Run it:
python .\04_python_engineering\39_rag_generation_evaluation.py


3. Confirm that all five test cases print correctly.

Next step: We will connect this dataset to your existing Project 37 RAG pipeline, retrieve the context, generate answers, and capture all three evaluation inputs.
"""
r"""

I've reviewed your Project 37 code. We can reuse almost everything. We only need to make the pipeline callable from another Python file instead of accepting just one interactive question.
Project 39 — Step 2: Integrate the RAG pipeline
Our objective is to run all five evaluation questions automatically and capture:
1. The question.
2. The retrieved document chunks.
3. The generated answer.
4. The expected answer.
5. The expected and retrieved sources.
1. Modify Project 37
Open 37_langchain_rag_pipeline.py.

We'll make two small changes.

Change A — Add a function to initialize the vector store

Add this function after create_vector_store():

Change B — Add a function to execute one RAG query

Add this function after generate_answer():

Keep your existing main() function unchanged for now. We are adding reusable functions, not replacing your working pipeline.
2. Modify Project 39
Now open 39_rag_generation_evaluation.py.

Keep your existing dataset and replace the rest of the file with the following code:
"""

r"""
Actual output::

Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Creating vector store...
Total records in ChromaDB: 9

========== STARTING GENERATION EVALUATION ==========


========== TEST 1 ==========
Question: How often should employees change their passwords?

Expected sources: ['apextech_company_manual.pdf']
Retrieved sources: {'apextech_company_manual.pdf'}

--- Retrieved Contexts ---

Source: apextech_company_manual.pdf
Distance: 0.4893
Content: days lapse automatically.
4. Leave Requests
All planned leave exceeding two consecutive working days must be submitted on the HR portal at
least seven calendar days in advance so project handovers can be scheduled. For unplanned sick
leave, employees must notify their reporting manager before 10:00 AM IST on the day of absence
and submit a medical certificate for absences lasting three or more consecutive days.
5. Password Security
All company email, cloud, and internal tool accounts require strong passwords of at least 12
characters containing uppercase letters, lowercase letters, numbers, and special symbols.
Passwords must be rotated every 90 days, and hardware or authenticator-app multi-factor
authentication (MFA) must remain enabled on every corporate account at all times.
Page 1 of 2

--- Expected Answer ---
Employees must change their passwords every 90 days. Multi-factor authentication (MFA) must be enabled.

--- Generated Answer ---
Employees must change (rotate) their passwords **every 90 days**.

**Source:** apextech_company_manual.pdf – “Passwords must be rotated every 90 days.”

======================================================================


========== TEST 2 ==========
Question: How many days can employees work remotely?

Expected sources: ['apextech_company_manual.pdf']
Retrieved sources: {'apextech_company_manual.pdf', 'company_manual.pdf'}

--- Retrieved Contexts ---

Source: company_manual.pdf
Distance: 0.3566
Content: ApexTech Solutions — Employee Handbook & IT Security Policy 
1. Working Hours: Standard office hours are Monday through Friday, 9:30 AM 
to 6:30 PM IST, with a 45-minute lunch break. 
2. Remote Work Policy: Full-time employees are permitted up to two remote 
workdays per week with prior manager approval. 
3. Annual Leave: Each employee receives 24 days of paid annual leave and 10 
days of sick leave per calendar year. 
4. Leave Requests: All planned leave exceeding two consecutive days must be 
submitted on the HR portal at least seven days in advance. 
5. Password Security: Company accounts require passwords of at least 12 
characters, updated every 90 days with multi-factor authentication enabled. 
6. Data Confidentiality: Proprietary source code, client records, and internal

Source: apextech_company_manual.pdf
Distance: 0.3991
Content: members are expected to be reachable on Slack and company email for team syncs and client
calls.
2. Remote Work Policy
Full-time employees are permitted up to two remote workdays per week with prior manager
approval recorded on the HR portal. While working remotely, employees must maintain a reliable
high-speed internet connection, join video meetings from a quiet workspace, and adhere to
standard working hours.
3. Annual Leave
Each full-time employee receives 24 days of paid annual leave and 10 days of paid sick leave per
calendar year, accrued on a monthly basis. Unused annual leave of up to 10 days may be carried
forward into the first quarter of the following calendar year, after which unutilized carry-forward
days lapse automatically.
4. Leave Requests
All planned leave exceeding two consecutive working days must be submitted on the HR portal at
least seven calendar days in advance so project handovers can be scheduled. For unplanned sick

Source: apextech_company_manual.pdf
Distance: 0.4915
Content: days lapse automatically.
4. Leave Requests
All planned leave exceeding two consecutive working days must be submitted on the HR portal at
least seven calendar days in advance so project handovers can be scheduled. For unplanned sick
leave, employees must notify their reporting manager before 10:00 AM IST on the day of absence
and submit a medical certificate for absences lasting three or more consecutive days.
5. Password Security
All company email, cloud, and internal tool accounts require strong passwords of at least 12
characters containing uppercase letters, lowercase letters, numbers, and special symbols.
Passwords must be rotated every 90 days, and hardware or authenticator-app multi-factor
authentication (MFA) must remain enabled on every corporate account at all times.
Page 1 of 2

--- Expected Answer ---
Employees can work remotely up to two days per week, with prior approval through the HR portal.

--- Generated Answer ---
**Answer:**  
Employees are allowed to work remotely **up to two days per week** (with prior manager approval).

**Sources that contain this information**

| Source | Relevant excerpt |
|--------|------------------|
| **company_manual.pdf** | “Remote Work Policy: Full-time employees are permitted up to two remote workdays per week with prior manager approval.” |
| **apextech_company_manual.pdf** (Remote Work Policy section) | “Full-time employees are permitted up to two remote workdays per week with prior manager approval recorded on the HR portal.” |

Both sources provide the same limit, so there is no conflict.

======================================================================


========== TEST 3 ==========
Question: How many annual paid leave days are available?

Expected sources: ['employee_policy.txt', 'apextech_company_manual.pdf']
Retrieved sources: {'apextech_company_manual.pdf', 'employee_policy.txt'}

--- Retrieved Contexts ---

Source: employee_policy.txt
Distance: 0.3568
Content: Employee Leave Policy

Employees are entitled to 20 days of paid leave per year.

Employees must submit leave requests at least three working days in advance.

Emergency leave may be approved by the reporting manager.

Unused leave may be carried forward according to company policy.

Employees should contact the HR department for leave-related queries.

Source: apextech_company_manual.pdf
Distance: 0.4009
Content: members are expected to be reachable on Slack and company email for team syncs and client
calls.
2. Remote Work Policy
Full-time employees are permitted up to two remote workdays per week with prior manager
approval recorded on the HR portal. While working remotely, employees must maintain a reliable
high-speed internet connection, join video meetings from a quiet workspace, and adhere to
standard working hours.
3. Annual Leave
Each full-time employee receives 24 days of paid annual leave and 10 days of paid sick leave per
calendar year, accrued on a monthly basis. Unused annual leave of up to 10 days may be carried
forward into the first quarter of the following calendar year, after which unutilized carry-forward
days lapse automatically.
4. Leave Requests
All planned leave exceeding two consecutive working days must be submitted on the HR portal at
least seven calendar days in advance so project handovers can be scheduled. For unplanned sick

Source: apextech_company_manual.pdf
Distance: 0.4517
Content: days lapse automatically.
4. Leave Requests
All planned leave exceeding two consecutive working days must be submitted on the HR portal at
least seven calendar days in advance so project handovers can be scheduled. For unplanned sick
leave, employees must notify their reporting manager before 10:00 AM IST on the day of absence
and submit a medical certificate for absences lasting three or more consecutive days.
5. Password Security
All company email, cloud, and internal tool accounts require strong passwords of at least 12
characters containing uppercase letters, lowercase letters, numbers, and special symbols.
Passwords must be rotated every 90 days, and hardware or authenticator-app multi-factor
authentication (MFA) must remain enabled on every corporate account at all times.
Page 1 of 2

--- Expected Answer ---
There is conflicting information. The employee policy mentions 20 days, while the ApexTech company manual mentions 24 days of annual leave.

--- Generated Answer ---
**Relevant sources**

| Source | Information about annual paid leave |
|--------|--------------------------------------|
| **employee_policy.txt** | “Employees are entitled to **20 days of paid leave per year**.” |
| **apextech_company_manual.pdf** (Annual Leave section) | “Each full‑time employee receives **24 days of paid annual leave** (plus 10 days of paid sick leave) per calendar year.” |

**Answer**

The two documents give different figures for the amount of annual paid leave:

* **20 days per year** – as stated in *employee_policy.txt*.
* **24 days per year** – as stated in the *apextech_company_manual.pdf*.

Both values are present in the provided policy materials, and they conflict with each other. No additional information is available to resolve the discrepancy.

======================================================================


========== TEST 4 ==========
Question: When should business travel receipts be submitted?
No sufficiently relevant documents found.

Expected sources: ['apextech_company_manual.pdf']
Retrieved sources: set()

--- Retrieved Contexts ---

--- Expected Answer ---
Business travel receipts must be submitted within 15 days.

--- Generated Answer ---
The available documents do not contain sufficient information to answer this question.

======================================================================


========== TEST 5 ==========
Question: What is the maternity leave policy?
No sufficiently relevant documents found.

Expected sources: []
Retrieved sources: set()

--- Retrieved Contexts ---

--- Expected Answer ---
The available documents do not contain sufficient information about the maternity leave policy.

--- Generated Answer ---
The available documents do not contain sufficient information to answer this question.

======================================================================

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>

"""

r"""
Good. This is a useful result because we've found **two important retrieval problems and one successful RAG behaviour**. Let's analyse the five tests before moving to automated scoring.

## **1. Results analysis**

**Test 1 — Password policy**

Pass

- Correct source retrieved.
- Answer correctly states 90 days.
- MFA is present in the context but omitted from the generated answer.

**Verdict:** Mostly correct, but the answer is incomplete.

**Test 2 — Remote working**

Pass

- Correct policy retrieved.
- Two sources provide consistent information.
- Answer correctly identifies both sources.

**Verdict:** Good answer.

**Test 3 — Annual leave**

Pass

- Both expected sources retrieved.
- The LLM identifies the 20-day versus 24-day conflict.
- It does not arbitrarily choose one policy.

**Verdict:** Excellent RAG behaviour.

**Test 4 — Travel receipts**

Fail

- Expected source was not retrieved.
- The LLM correctly abstained because it received no context.

**Verdict:** Retrieval failure, not a generation failure.

**Test 5 — Maternity leave**

Pass

- No relevant source retrieved.
- LLM correctly abstained.

**Verdict:** Correct abstention.

## **2. Important observations**

### **A. Retrieval threshold is too restrictive for Test 4**

Your Project 37 configuration is:

```
DISTANCE_THRESHOLD = 0.50
```

Test 4 was rejected because no retrieved chunk met this threshold.

This is particularly important because Project 38 used a different retrieval implementation and threshold. We should not assume the same threshold will work across both implementations.

### **B. Test 1 reveals an answer completeness issue**

The retrieved context contains both:

- Password rotation every 90 days.
- MFA must remain enabled.

But the LLM mentioned only password rotation.

This is a generation-quality issue: the answer is factually correct but incomplete.

### **C. Test 3 demonstrates why RAG needs multiple sources**

Your prompt correctly instructs the LLM not to ignore conflicting sources.

This is a good example to discuss in an interview: a RAG system should not silently resolve conflicting documents without an explicit rule.

## **3. Before automated scoring: fix Test 4**

Let's investigate the retrieval failure rather than immediately lowering the threshold.

In `37_langchain_rag_pipeline.py`, temporarily modify `retrieve_documents()` as follows:

```
def retrieve_documents(vector_store, query):    DISTANCE_THRESHOLD = 0.70    results = vector_store.similarity_search_with_score(        query,        k=3    )    print("\n--- Retrieval Debug ---")    for document, distance in results:        print(            "Source:",            Path(document.metadata.get("source", "Unknown")).name        )        print("Distance:", round(distance, 4))    accepted_results = [        (document, distance)        for document, distance in results        if distance <= DISTANCE_THRESHOLD    ]    if not accepted_results:        print("No sufficiently relevant documents found.")        return []    return accepted_results
```

Run Project 39 again.

We are temporarily increasing the threshold to 0.70 to diagnose whether the expected document is being retrieved but rejected.

**Important:** This is a diagnostic change, not a recommendation to use 0.70 permanently. A higher threshold may admit irrelevant documents and cause false acceptance.

## **4. One more thing: Hugging Face warning**

This warning is not an error:

```
Warning: You are sending unauthenticated requests to the HF Hub.
```

Your embedding model loaded successfully. You can ignore this for now; a Hugging Face token is not necessary for our current exercise.

**Your next task:** Run Project 39 with the diagnostic retrieval function and share the output for Test 4, particularly the retrieved sources and distances.

After that, we'll implement the automated generation metrics:

1. Faithfulness
2. Answer relevance
3. Context relevance

We should fix retrieval issues before interpreting generation scores, otherwise we risk blaming the LLM for missing context.
"""

r"""
This second run gives us a much better picture. Test 4 is now fixed, but Test 5 reveals an important problem.

Let's analyse the results.
1. Results at threshold 0.70
Test	Expected behaviour	Actual behaviour	Result
1. Password	Retrieve correct policy	Correct source and answer	Pass
2. Remote work	Retrieve correct policy	Both relevant sources retrieved	Pass
3. Annual leave	Identify conflict	Correctly identifies 20 vs 24 days	Pass
4. Travel receipts	Retrieve expense policy	Correct source and 15-day answer	Pass
5. Maternity	Abstain	Retrieves unrelated leave documents	Fail

4 / 5
Expected behaviours achieved

80% on this small demonstration dataset; not a production performance estimate.

2. What have we learned?
Problem A: Threshold trade-off
At 0.50, Test 4 was rejected because its best distance was 0.5944.

At 0.70, it was accepted.

This demonstrates the threshold trade-off:
- Lower threshold → stricter retrieval, but more false abstentions.
- Higher threshold → more retrieval, but more irrelevant documents.
Problem B: Similarity is not relevance
Look at Test 5:
Retrieved source	Distance
employee_policy.txt	0.5437
apextech_company_manual.pdf	0.5803
company_manual.pdf	0.5803

These documents discuss general leave policies, so they are semantically similar to maternity leave. But they contain no maternity leave information.

This is a classic RAG problem:

Semantic similarity does not guarantee that a document contains the answer.

Your LLM handled this correctly by examining the context and abstaining. However, the retrieval layer admitted irrelevant documents.
Problem C: Top-K returns chunks, not unique documents
Notice that Test 1 and Test 2 retrieve multiple chunks from the same document.

Your current retrieval function uses:
results = vector_store.similarity_search_with_score(    query,    k=3)



Here, k=3 means three chunks, not three unique source documents.

This distinction is important when evaluating retrieval quality.

3. Next: Automated generation evaluation
We can now proceed with the three core metrics.
Our evaluation framework
1. Faithfulness

Is every factual claim in the generated answer supported by retrieved context?

Detects unsupported claims and hallucinations.


2. Answer relevance

Does the answer address what the user actually asked?

Detects irrelevant or incomplete responses.


3. Context relevance

Does the retrieved context contain information useful for answering the question?

Detects irrelevant retrieved chunks.


Step 3 — Understand how we will calculate faithfulness
Suppose the retrieved context says:
Passwords must be rotated every 90 days, and MFA must remain enabled.

Generated answer:
Passwords must be changed every 90 days and MFA must remain enabled.

Both claims are supported.

Faithfulness = 2 supported claims / 2 total claims = 100%

Now suppose the generated answer says:
Passwords must be changed every 60 days and MFA must remain enabled.

Only one of the two claims is supported.

Faithfulness = 1 / 2 = 50%

This is a simplified claim-based evaluation. We will implement it in Python first, 
then discuss how LLM-as-a-judge and RAGAS automate more nuanced evaluations.

Before coding: One important distinction—faithfulness measures support from the retrieved context, 
not whether the retrieved context itself is factually correct.

Next, we'll implement a claim-based faithfulness evaluator using your existing Groq model.
"""
r"""
Let's implement Project 39 — Step 3: Claim-Based Faithfulness Evaluation using your existing Groq model, openai/gpt-oss-120b.

We'll use an LLM-as-a-judge approach.

The evaluator will:
1. Break the generated answer into individual factual claims.
2. Compare each claim against the retrieved context.
3. Mark each claim as supported or unsupported.
4. Provide evidence from the retrieved context.
5. Calculate the faithfulness score.
The formula is:
\[
\text{Faithfulness} =
\frac{\text{Supported claims}}{\text{Total factual claims}}
\]

For example, if an answer contains four factual claims and three are supported, faithfulness is 75%.

Important: An answer with no factual claims, such as an abstention, should receive N/A, not 100%.
1. Add the evaluator to Project 39
Open 39_rag_generation_evaluation.py.

Add these imports at the top:

"""

r"""
My recommendation: **we can move to another topic.** You have already covered the most important parts of RAG, including retrieval, generation, evaluation, and handling conflicting information.

The faithfulness evaluator is useful, but it is an **advanced enhancement, not essential at this stage**.

### **What you have learned so far**

| Area                                  | Status        | Importance |
| ------------------------------------- | ------------- | ---------- |
| Document loading and PDF extraction   | Completed     | Essential  |
| Chunking and overlap                  | Completed     | Essential  |
| Embeddings and vector databases       | Completed     | Essential  |
| Semantic search and similarity scores | Completed     | Essential  |
| ChromaDB retrieval and filtering      | Completed     | Essential  |
| LangChain RAG pipeline                | Completed     | Essential  |
| Retrieval evaluation                  | Completed     | Important  |
| Generation evaluation                 | In progress   | Important  |
| Claim-based faithfulness evaluator    | Not completed | Advanced   |

### **One thing I would do before moving on**

Your current Project 39 code displays the expected answer, generated answer, retrieved sources and contexts. That is sufficient for a basic manual evaluation.

I would **not spend more time implementing the LLM-as-a-judge evaluator right now**. We can revisit it later.

### **What should we study next?**

I recommend this sequence:

1. **RAG optimization** – retrieval latency, top-K selection, similarity thresholds, caching and reranking.
2. **Advanced RAG** – query rewriting, multi-query retrieval, hybrid search, metadata filtering and contextual compression.
3. **RAG with FastAPI** – expose your RAG pipeline through APIs.
4. **Agentic RAG** – use LangGraph to decide when to retrieve, search again, or answer.
5. **Production considerations** – logging, observability, evaluation, security and deployment.

My suggestion is to start with **RAG optimization**. It directly addresses the retrieval latency and reranking problems you encountered in your Corporate Memory project, and it is valuable interview preparation for an Applied AI / GenAI Engineer role.

"""
r"""
Let's begin RAG Optimization.

We'll work step by step, with practical code changes to your existing Corporate Memory RAG project. I'll explain each concept, give you a small task, and wait for your output before moving forward.

First topic: Understanding where RAG latency comes from.

A typical RAG query has these stages:
1. Query embedding
2. Vector database search
3. Retrieval and filtering
4. Reranking (if used)
5. Context construction
6. LLM generation
The first principle of optimization is: measure each stage separately before trying to optimize it.

Next, we'll add timing measurements to your existing run_rag_query() pipeline so we can identify the actual bottleneck.
"""

r"""
Good. Your output confirms that Project 39 is working correctly as a basic generation evaluation exercise. We can close this project without implementing the faithfulness evaluator.

And yes, I understand your concern about Groq API usage. We should avoid unnecessary LLM calls from now on.
1. What your results tell us
Test	Result	Observation
Password policy	Pass	Correct 90-day frequency; MFA included in cited sources, though omitted from the answer.
Remote work	Pass	Correct two days/week and approval requirement.
Annual leave	Pass	Correctly identified the 20 vs 24-day conflict.
Travel receipts	Pass	Correctly retrieved the 15-calendar-day requirement.
Maternity leave	Pass	Correctly abstained instead of inventing a policy.
These are functional passes, not proof of perfect answer quality.
2. One important issue we discovered
Look at Test 5:
- The question concerns maternity leave.
- The retriever returned three documents.
- None actually contained maternity leave information.
- The generator correctly abstained.
This demonstrates an important RAG concept:

Retrieving relevant-looking documents is not the same as retrieving relevant evidence.

Your similarity threshold of 0.70 allows irrelevant chunks through. We will address this during optimization.
3. What we will do next
We will now move to RAG optimization, without making unnecessary Groq calls.
Next: Project 40
Measure RAG pipeline latency

We will measure:
1. Query embedding time
2. Vector search time
3. Retrieval/filtering time
4. Context preparation time
5. LLM generation time
For the first exercise, we will use Python's built-in time.perf_counter().

No additional Groq calls are needed for this measurement exercise.


"""

"""
Project 40 — Measuring RAG Pipeline Latency.

The objective is to identify which stage of your RAG pipeline takes the most time before attempting any optimization.

We will use time.perf_counter(). It is a high-resolution timer suitable for measuring execution durations.
Step 1 — Understand what we are measuring
Your existing pipeline has these stages:
1. Query embedding
   
   Converts the user's question into a numerical vector.
2. Vector search
   
   Searches ChromaDB for similar document chunks.
3. Retrieval and filtering
   
   Applies your top-K and similarity threshold logic.
4. Context preparation
   
   Combines retrieved chunks into the LLM prompt.
5. LLM generation
   
   Sends the prompt to Groq and receives the answer.

We will measure each stage separately. For now, we will not change your retrieval strategy or make any additional Groq calls.
Step 2 — Create a new Python file
Inside 04_python_engineering, create:

40_rag_latency_measurement.py

Add this code:
"""