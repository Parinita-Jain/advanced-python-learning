r'''

import time


def measure_time(function, *args, **kwargs):
    """
    Execute a function and measure its execution time.
    """

    start_time = time.perf_counter()

    result = function(*args, **kwargs)

    end_time = time.perf_counter()

    execution_time = end_time - start_time

    return result, execution_time


def sample_task():
    total = 0

    for number in range(1_000_000):
        total += number

    return total


if __name__ == "__main__":

    result, duration = measure_time(sample_task)

    print("Result:", result)
    print(f"Execution time: {duration:.6f} seconds")
'''
r"""
Understand the code
- time.perf_counter() records a high-resolution timestamp.
- We record the time immediately before execution.
- We record it again after execution.
- Subtracting the two gives the execution duration in seconds.
- We return both the function's result and its execution time.
For example:

result, duration = measure_time(my_function, "Hello")

print("Result:", result)
print("Execution time:", duration)

test the timer independently before connecting it to your RAG pipeline by sample_task():

Connect the timer to your RAG pipeline
Now we will measure the time taken to initialize your vector store and execute a RAG query.

Replace the contents of 40_rag_latency_measurement.py with the following:
"""

from importlib import import_module
import time


# Import reusable functions from Project 37
rag_pipeline = import_module("37_langchain_rag_pipeline")

initialize_vector_store = rag_pipeline.initialize_vector_store
run_rag_query = rag_pipeline.run_rag_query


def measure_time(function, *args, **kwargs):

    start_time = time.perf_counter()

    result = function(*args, **kwargs)

    end_time = time.perf_counter()

    execution_time = end_time - start_time

    return result, execution_time


def main():

    # Measure vector store initialization
    vector_store, initialization_time = measure_time(
        initialize_vector_store
    )

    print("\nVector store initialization time:",
          f"{initialization_time:.4f} seconds")

    # Execute a sample query
    query = "How often should employees change their passwords?"

    result, query_time = measure_time(
        run_rag_query,
        vector_store,
        query
    )

    print("\nQuery:", query)
    print("Generated answer:", result["answer"])

    print("\nTotal RAG query time:",
          f"{query_time:.4f} seconds")


if __name__ == "__main__":
    main()

r"""

Important distinction
We are measuring two different things:
Measurement	What it includes
Initialization time	Document loading, chunking, embedding and vector-store creation
Query time	Retrieval, prompt construction and Groq generation

The query measurement includes the external Groq API response time. It does not yet separate embedding, retrieval and generation.

Groq API calls: This exercise makes one generation call.

Run:
"""
r"""

Creating vector store...
Total records in ChromaDB: 9

Vector store initialization time: 12.6923 seconds

--- Retrieval Debug ---
Source: apextech_company_manual.pdf
Distance: 0.4893
Source: company_manual.pdf
Distance: 0.5375
Source: company_manual.pdf
Distance: 0.5758

Query: How often should employees change their passwords?
Generated answer: **Answer:**  
Employees are required to change (rotate) their passwords **every 90 days**.

**Sources**

- **apextech_company_manual.pdf** – “Passwords must be rotated every 90 days…”  
- **company_manual.pdf** (Password Security section) – “updated every 90 days with multi‑factor authentication enabled.”  
- **company_manual.pdf** (Employee Handbook & IT Security Policy) – “Password Security: Company accounts require passwords… updated every 90 days…”  

All three sources agree on a 90‑day password rotation interval.

Total RAG query time: 1.6828 seconds

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""

r"""
Excellent. Your first actual RAG latency measurement is complete.
Measurement successful
1. Your baseline measurements
VECTOR STORE INITIALIZATION
12.69 s
Document loading, chunking, embedding and indexing


TOTAL QUERY TIME
1.68 s
Retrieval + prompt construction + Groq generation



Your answer is also correct: it identifies the 90-day password rotation requirement and cites the supporting documents.
2. What do these numbers tell us?
Initialization: 12.69 seconds

This is relatively expensive compared with query execution. However, remember that initialization generally happens once when the application starts, not for every user query.

Your code currently rebuilds the vector store during initialization. In a production application, we would normally separate document ingestion from application startup and reuse the persisted vector store.

Query: 1.68 seconds

This is the more important measurement for interactive RAG applications.

However, we don't yet know how much time is spent on:
- Embedding the question.
- Searching ChromaDB.
- Preparing the prompt.
- Waiting for Groq to generate the answer.
We need to measure those independently.
3. Next: Measure individual stages
Before changing anything, let's understand one important distinction.

Your current run_rag_query() function combines retrieval and generation. We will instrument the existing Project 37 functions to measure each stage separately.

Step 5 — Open Project 37

Open:

04_python_engineering/37_langchain_rag_pipeline.py

make changes

Step 6 — Run the measurement again
Run your existing Project 40:
python 04_python_engineering/40_rag_latency_measurement.py


One Groq API call
This time, we should see:
- Vector store initialization time
- Retrieval time
- LLM generation time
- Total RAG query time
"""
r"""
Actual output--

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python 04_python_engineering/40_rag_latency_measurement.py
Loading documents...
Total loaded documents: 4
Total chunks: 9
Loading embedding model...
Loading weights: 100%|█████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 1606.45it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Creating vector store...
Total records in ChromaDB: 9

Vector store initialization time: 12.8982 seconds

--- Retrieval Debug ---
Source: apextech_company_manual.pdf
Distance: 0.4893
Source: company_manual.pdf
Distance: 0.5375
Source: company_manual.pdf
Distance: 0.5758
Retrieval time: 0.024125 seconds
LLM generation time: 1.300243 seconds

Query: How often should employees change their passwords?
Generated answer: **Answer:** Employees must change (rotate) their passwords **every 90 days**.

**Sources containing this information**

| Source | Relevant excerpt |
|--------|------------------|
| **apextech_company_manual.pdf** | “Passwords must be rotated every 90 days, and hardware or authenticator‑app multi‑factor authentication (MFA) must remain enabled on every corporate account at all times.” |
| **company_manual.pdf** (first excerpt) | “Password Security: Company accounts require passwords of at least 12 characters, updated every 90 days with multi‑factor authentication enabled.” |
| **company_manual.pdf** (second excerpt) | “5. Password Security: Company accounts require passwords of at least 12 characters, updated every 90 days with multi‑factor authentication enabled.” |

All three sources agree that the required password rotation interval is 90 days. No conflicting information is present.

Total RAG query time: 1.7952 seconds

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""

r"""
1. Actual measurements
RAG query latency
0.024 s
Retrieval

1.300 s
LLM generation

1.795 s
Total query time

12.898 s
Vector store initialization



2. Where is the bottleneck?
Let's calculate the proportion of query time spent on retrieval and generation.
Stage	Time	Share of total
Retrieval	0.0241 s	1.34%
LLM generation	1.3002 s	72.43%
Other operations	0.4709 s	26.23%
Total	1.7952 s	100%

Distribution of measured RAG query time.
"""
r"""

Our first finding: Retrieval is extremely fast in this small dataset. LLM generation is the largest measured component, taking approximately 72% of total query time.

However, don't conclude that retrieval will always be this fast. You currently have only nine records in ChromaDB.
3. What about the remaining 0.47 seconds?
Your total query time includes operations that we haven't individually measured:
- Context construction.
- Prompt formatting.
- Python execution overhead.
- Other pipeline operations.
We'll investigate these separately.
4. Important engineering lesson
Suppose we somehow make retrieval twice as fast:
- Original retrieval: 0.0241 seconds.
- Optimized retrieval: 0.0121 seconds.
- Time saved: approximately 0.012 seconds.
That would barely affect the overall query time.

This illustrates an important principle:

Optimize the actual bottleneck, not the component that looks technically interesting.
Step 7 — Next measurement: Context preparation
Open 37_langchain_rag_pipeline.py and share your existing build_prompt() and run_rag_query() functions.

We'll measure context preparation separately and then have a complete breakdown of your pipeline.

No additional Groq call is needed for this next step.
"""