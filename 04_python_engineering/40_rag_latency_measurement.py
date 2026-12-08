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

import tiktoken

from importlib import import_module
import time


def count_tokens(text):
    encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(text))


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

def measure_prompt_tokens(query, retrieved_results):

    prompt = rag_pipeline.build_prompt(
        query,
        retrieved_results
    )

    prompt_tokens = count_tokens(prompt)

    return prompt_tokens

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

    answer = result["answer"]

    prompt_tokens = measure_prompt_tokens(
        query,
        result["retrieved_results"]
    )

    print("Complete prompt tokens:", prompt_tokens)

    # Count generated answer tokens
    answer_tokens = count_tokens(answer)

    print("\nQuery:", query)
    print("Generated answer:", answer)

    print("\n--- Token Usage ---")
    print("Query tokens:", count_tokens(query))
    print("Generated answer tokens:", answer_tokens)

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

2. What exactly are we measuring?
The timer covers:
- Extracting source names from metadata.
- Reading retrieved document content.
- Combining document chunks into context.
- Formatting the final LLM prompt.
It does not include retrieval or LLM generation.
"""

r"""
Actual output-- 

Creating vector store...
Total records in ChromaDB: 9

Vector store initialization time: 9.9677 seconds

--- Retrieval Debug ---
Source: apextech_company_manual.pdf
Distance: 0.4893
Source: company_manual.pdf
Distance: 0.5375
Source: company_manual.pdf
Distance: 0.5758
Retrieval time: 0.011412 seconds
Context preparation time: 0.000048 seconds
LLM generation time: 4.964358 seconds

Query: How often should employees change their passwords?
Generated answer: **Answer:** Employees must change (rotate) their passwords **every 90 days**.

**Sources containing this information**

| Source | Relevant excerpt |
|--------|------------------|
| **apextech_company_manual.pdf** | “Passwords must be rotated every 90 days …” |
| **company_manual.pdf** (first excerpt) | “… passwords of at least 12 characters, updated every 90 days …” |
| **company_manual.pdf** (second excerpt) | “… Password Security: Company accounts require passwords of at least 12 characters, updated every 90 days …” |

All three sources agree on a 90‑day password rotation interval, and no conflicting information is present.

Total RAG query time: 6.4943 seconds
(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> 


"""
r"""
See
1. Retrieval time
2. Context preparation time
3. LLM generation time
4. Total RAG query time
Then we'll calculate the complete latency breakdown and identify the next optimization opportunity.
"""

r"""
Excellent. We now have all three major stages measured. And this run reveals something important: **LLM response time varies significantly between calls.**

## **1. Updated latency measurements**

## **RAG query latency — latest run**

# **6.4943 seconds**

Total end-to-end query time

**Retrieval**

0.0114 s

0.18% of total

**Context preparation**

0.00005 s

0.00% of total

**LLM generation**

4.9644 s

76.44% of total

**Other overhead**

1.5185 s

23.38% of total

The percentages are approximate because of rounding.

## **2. Compare your two query runs**

| Measurement         | First run    | Latest run |
| ------------------- | ------------ | ---------- |
| Retrieval           | 0.0241 s     | 0.0114 s   |
| Context preparation | Not measured | 0.00005 s  |
| LLM generation      | 1.3002 s     | 4.9644 s   |
| Total query         | 1.7952 s     | 6.4943 s   |

Notice that LLM generation increased from 1.30 to 4.96 seconds.

This is normal. LLM response time can vary because of:

- Server load and queueing.
- Network latency.
- Number of generated tokens.
- Model processing time.

One query is not enough to establish a reliable performance baseline. We should eventually run multiple queries and compare median latency.

## **3. Our findings so far**

1. **Retrieval is fast:** Approximately 11 milliseconds in this run.
2. **Context preparation is negligible:** Approximately 0.05 milliseconds.
3. **LLM generation dominates:** Approximately 76% of total query time.
4. **Initialization is separate:** Your vector store took 9.97 seconds to initialize, but that is not part of each query.

The remaining 1.52 seconds is currently unmeasured overhead. It includes operations such as function calls, timing boundaries and other execution overhead; we should not assume it is all Python processing.

## **4. Next topic: Optimizing LLM generation**

Before that, one question:

**Why do you think reducing retrieval time from 0.011 seconds to 0.005 seconds will have almost no noticeable effect on the user's overall response time?**

Explain in your own words. Then we'll move to practical optimization techniques, including reducing prompt tokens, controlling output length, streaming and caching—without making unnecessary API calls.

"""

"""

Exactly. Your reasoning is correct: **the user cannot see the final answer until the generation step is complete**, so retrieval time is part of the total waiting time.

However, there's one important distinction:

- Retrieval: 0.011 seconds
- Context preparation: 0.000048 seconds
- LLM generation: 4.964 seconds
- Other overhead: approximately 1.519 seconds
- Total: 6.494 seconds

If we reduce retrieval from 0.011 to 0.005 seconds, we save just **0.006 seconds** out of 6.494 seconds. The user is unlikely to notice that improvement.

But if we reduce LLM generation from 4.96 to 3 seconds, we save almost **2 seconds**.

This is the key principle: **optimise the component that contributes most to total execution time.**

One more distinction for later: streaming can make the response *appear* faster by showing the first tokens earlier, even if the total generation time remains similar.

**Next question:** Which would you prioritise to reduce LLM generation time: reducing input prompt tokens, reducing output tokens, or changing to a faster model? Why?


"""

"""

Good answer. You've understood the trade-offs correctly. Let's clarify the output-token part.

### **1. Reducing input prompt tokens**

You're right that we shouldn't blindly shorten the prompt.

A good RAG system needs sufficient context and clear instructions. However, we can remove:

- Duplicate or overlapping chunks.
- Irrelevant retrieved content.
- Repeated instructions.
- Unnecessary metadata.

The objective is to reduce tokens **without sacrificing answer quality**.

### **2. Switching to a faster model**

Correct. A smaller or faster model may reduce generation latency.

But we must evaluate whether it maintains acceptable:

- Accuracy
- Reasoning ability
- Instruction following
- Faithfulness to retrieved context

Faster isn't automatically better if answer quality deteriorates.

### **3. Reducing output tokens**

This is an important factor.

The LLM generates output sequentially, token by token. Generally, generating fewer tokens means less generation time.

For example:

| Response                                                       | Approx. output tokens |
| -------------------------------------------------------------- | --------------------- |
| "Employees must change passwords every 90 days."               | 9                     |
| A detailed explanation with policy context and recommendations | 70–100                |

The second response generally takes longer to generate.

We can control this through:

- `max_completion_tokens`
- Clear instructions to keep answers concise.
- Asking for structured, focused responses rather than unnecessary explanations.

Remember: `max_completion_tokens` sets an upper limit; it doesn't force the model to generate that many tokens.

### **Project 40 — What we've learned**

You now understand the main latency optimisation techniques:

1. Reduce unnecessary input tokens while preserving useful context.
2. Choose a faster model without compromising quality.
3. Control output length.
4. Use streaming to improve perceived response speed.
5. Use caching to avoid repeated generation.

**Next, let's implement token counting locally using `tiktoken`.
** This won't require a Groq API call. We'll measure the input prompt and generated answer 
token counts in your existing RAG pipeline.

"""

"""
Let's add token counting to **Project 40** using `tiktoken`. This runs locally and makes no Groq API calls.

### **Step 1 — Install tiktoken**

From your project root, run:

```
uv add tiktoken
```

Then run:

```
uv sync
```

This installs the tokenizer we'll use to count tokens in the prompt and generated answer.

**Run these commands and share the output.** We'll then add the token-counting function to your existing Project 40 file.

"""

r"""
count_tokens function --

- get_encoding() loads the tokenizer.
- encode() converts text into tokens.
- len() counts the tokens.
We'll use the same cl100k_base encoding as your Project 37 chunking configuration.

Now let's use it to measure both the input prompt tokens and generated answer tokens.
Step 3 — Update main()
Replace your existing main() function with this:

Important: We are counting the query and answer tokens first. In the next step, we'll measure the complete input prompt, which includes the retrieved context and instructions. That's a much more useful measurement for understanding RAG token consumption.


"""

r"""
(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> python 04_python_engineering/40_rag_latency_measurement.py
Loading documents...
Total loaded documents: 4
Total chunks: 9
Loading embedding model...
Loading weights: 100%|████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 2262.39it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Creating vector store...
Total records in ChromaDB: 9

Vector store initialization time: 23.4296 seconds

--- Retrieval Debug ---
Source: apextech_company_manual.pdf
Distance: 0.4893
Source: company_manual.pdf
Distance: 0.5375
Source: company_manual.pdf
Distance: 0.5758
Retrieval time: 0.014754 seconds
Context preparation time: 0.000078 seconds
LLM generation time: 1.243910 seconds

Query: How often should employees change their passwords?
Generated answer: **Answer:**  
Employees are required to change (rotate) their passwords **every 90 days**.

**Sources that contain this information**

| Source | Relevant excerpt |
|--------|------------------|
| **apextech_company_manual.pdf** | “Passwords must be rotated every 90 days…” |
| **company_manual.pdf** (first excerpt) | “Password Security: Company accounts require passwords of at least 12 characters, updated every 90 days with multi-factor authentication enabled.” |
| **company_manual.pdf** (second excerpt) | Same statement as above – “updated every 90 days…” |

All three sources are consistent; there is no conflicting information.

--- Token Usage ---
Query tokens: 8
Generated answer tokens: 138

Total RAG query time: 1.5599 seconds
(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> 
"""

r"""
1. Understanding your results
Metric	Result
Vector store initialization	23.4296 sec
Retrieval	0.0148 sec
Context preparation	0.000078 sec
LLM generation	1.2439 sec
Total query time	1.5599 sec
Query tokens	8
Generated answer tokens	138

A few observations:
- Initialization: 23.43 seconds is relatively high, but this includes loading the embedding model and building the vector store. It isn't part of every query if the application keeps the vector store loaded.
- Retrieval: Extremely fast at approximately 15 milliseconds.
- Context preparation: Negligible.
- LLM generation: The largest measured component.
- Output: 138 tokens for a relatively straightforward question. We have an opportunity to reduce unnecessary verbosity.
One interesting issue: your answer cites the same information twice from company_manual.pdf. This is redundant context/output and something we can optimise.
2. One important distinction
Your current token count measures only:
- User query: 8 tokens.
- Generated answer: 138 tokens.
It does not measure the complete prompt sent to Groq.

The actual input includes:
1. System instructions.
2. User query.
3. Retrieved document chunks.
4. Source information and formatting.
We need to measure that complete prompt to understand the actual token consumption.
Step 4 — Next task
Open 40_rag_latency_measurement.py and add this function:
"""

r"""
Actual output--

(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> python 04_python_engineering/40_rag_latency_measurement.py
Loading documents...
Total loaded documents: 4
Total chunks: 9
Loading embedding model...
Loading weights: 100%|████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 2641.01it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Creating vector store...
Total records in ChromaDB: 9

Vector store initialization time: 12.0629 seconds

--- Retrieval Debug ---
Source: apextech_company_manual.pdf
Distance: 0.4893
Source: company_manual.pdf
Distance: 0.5375
Source: company_manual.pdf
Distance: 0.5758
Retrieval time: 0.011955 seconds
Context preparation time: 0.000041 seconds
LLM generation time: 1.363783 seconds
Context preparation time: 0.000068 seconds
Complete prompt tokens: 692

Query: How often should employees change their passwords?
Generated answer: **Answer:** Employees are required to change (rotate) their passwords **every 90 days**.

**Sources containing this information**

| Source | Relevant excerpt |
|--------|------------------|
| *apextech_company_manual.pdf* | “Passwords must be rotated every 90 days …” |
| *company_manual.pdf* (first excerpt) | “updated every 90 days with multi‑factor authentication enabled.” |
| *company_manual.pdf* (second excerpt) | “Password Security: Company accounts require passwords of at least 12 characters, updated every 90 days …” |

All three sources agree on a 90‑day password rotation interval, and there are no conflicting statements.

--- Token Usage ---
Query tokens: 8
Generated answer tokens: 143

Total RAG query time: 1.7020 seconds
(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> 
"""
r"""

Your complete prompt contains 692 tokens, while the generated answer contains 143 tokens.

This gives us a useful baseline for Project 40.
1. What the measurements tell us
Metric	Result
Query tokens	8
Complete prompt tokens	692
Generated answer tokens	143
Input-to-output token ratio	4.84:1
LLM generation time	1.364 sec
Total query time	1.702 sec

The prompt is much larger than the original question because it includes retrieved context and instructions.

Also, notice that your output contains three excerpts, including duplicated information from company_manual.pdf.

Potential optimisation: Remove redundant chunks before constructing the prompt. 
This could reduce input tokens without sacrificing useful information.
2. One small code improvement
You currently see:

Context preparation time: 0.000041 seconds
...
Context preparation time: 0.000068 seconds
"""

"""

That's because build_prompt() is called twice:
1. Once inside run_rag_query().
2. Again inside measure_prompt_tokens().
For now, this is acceptable for learning, but we'll eventually avoid duplicate prompt construction.
3. Next exercise — understand token optimisation
Consider this example:
- Original prompt: 692 tokens.
- Optimised prompt: 450 tokens.
- Generated answer: 143 tokens.
Question: Would reducing the prompt from 692 to 450 tokens guarantee a proportionate reduction in LLM generation time?

Explain why or why not.
"""
r"""
There are two important points here:
1. Reducing tokens doesn't guarantee a proportionate reduction in generation time. LLM latency depends on several factors, including input processing, model architecture, hardware, server load and output generation.
2. Reducing unnecessary tokens is still beneficial. Removing duplicate chunks, irrelevant context and verbose instructions can reduce processing overhead without compromising answer quality.
One refinement: the prompt doesn't just help the LLM generate a relevant answer; it also provides the evidence on which the answer should be based. We must preserve that evidence.
Project 40 — Key learning
Your optimisation objective should be:

Reduce unnecessary tokens, not useful information.
Next topic: Streaming
Imagine your RAG application takes 5 seconds to generate an answer.
- Without streaming: The user waits 5 seconds and then sees the complete answer.
- With streaming: The user starts seeing the answer after, say, 0.5 seconds, while the remaining response is still being generated.
Question: Does streaming necessarily reduce the actual time taken by the LLM to generate the complete answer, or does it primarily improve the user's perception of response speed?

"""

"""
Streaming improves perceived latency, not necessarily total generation time.

For example:
Without streaming
5 sec
Wait for complete answer
Answer appears
With streaming
0.5 sec
First tokens appear
5 sec
Complete answer
These are illustrative timings, not measured results.
Project 40 — Next topic: Caching
Suppose an employee asks:

"How many days of annual leave are available?"

Your RAG system retrieves documents and calls Groq to generate an answer.

Five minutes later, another employee asks exactly the same question.

Question: Could caching help avoid another LLM API call? If yes, what information would you store in the cache?
"""
r"""
A useful RAG cache should store:
- Query: The employee's question.
- Generated answer: The answer produced by the LLM.
- Retrieved context or document references: The evidence used to generate the answer.
- Metadata: Model version, prompt version and document version, where relevant.
How caching works
Employee asks a question
"How many days of annual leave?"
Check cache
Cache hit
Return stored answer. No new LLM call.
Cache miss
Retrieve documents → Call LLM → Store answer.
Important: If company policies change, cached answers may become outdated. We need cache expiry or invalidation when the underlying documents change.
One more concept
There are two useful caching approaches:
1. Exact-match caching: Same question returns the cached answer.
2. Semantic caching: A differently worded but sufficiently similar question may reuse a cached answer.
For example:
- "How many days of annual leave?"
- "What is the yearly leave entitlement?"
These may have the same meaning.

We'll cover both when we implement caching.

Next: Are you comfortable with the difference between exact-match caching and semantic caching?
"""

r"""
1. Exact-match caching
Imagine an employee asks:

Question 1: How many days of annual leave are available?

Your RAG application:
1. Retrieves relevant documents.
2. Sends the prompt to Groq.
3. Gets the answer: "Employees are entitled to 24 days of annual leave."
4. Stores the question and answer in a cache.
Five minutes later, another employee asks exactly the same question.

The application checks the cache, finds the question and returns the stored answer.
Exact-match caching
Question: How many days of annual leave?
Cache lookup
Cache hit
Stored answer: 24 days of annual leave.

No new Groq API call required.
But what happens if the employee asks:

"What's my yearly leave entitlement?"

The wording is different, even though the meaning is the same.

An exact-match cache may not recognise it.
2. Semantic caching
Semantic caching is more intelligent.

It compares the meaning of questions rather than just comparing their exact text.

For example:
Question	Meaning
How many days of annual leave?	Annual leave entitlement
What's my yearly leave entitlement?	Annual leave entitlement
How much paid vacation can I take?	Potentially the same intent
A semantic cache uses embeddings to represent questions as vectors and compares their semantic similarity.

If the new question is sufficiently similar to a previously stored question, the application can reuse the cached answer.
Semantic caching
New question: What's my yearly leave entitlement?
Convert question into an embedding
Compare with cached question embeddings
Similar meaning found
Reuse the cached answer, provided the match is sufficiently reliable.
3. Comparison
Feature	Exact-match	Semantic
Compares	Exact text	Meaning
Uses embeddings	No	Yes
Implementation	Simple	More complex
Handles rephrased questions	Usually no	Yes
Risk of incorrect match	Lower	Higher if threshold is poorly chosen
Important RAG consideration: Semantic similarity alone doesn't guarantee that two questions need the same answer. For example, "How many annual leave days?" and "How many sick leave days?" are similar in wording but require different answers.

We must also account for document updates and user-specific permissions before reusing cached answers.
4. Check your understanding
Let's do a simple question before implementing caching.

An employee asks:

"How often should employees change their passwords?"

The answer is generated and stored in the cache.

Later, another employee asks:

"What is the password rotation frequency?"

Which caching approach is more likely to recognise that these two questions mean the same thing?
A. Exact-match caching
B. Semantic caching
C. Neither
Submit answer
"""

"""
B. Semantic caching.

It recognises that "How often should employees change their passwords?" and "What is the password rotation frequency?" have similar meanings, even though the wording differs.
Next: How we'll implement caching
We'll build this in your Python RAG project in two stages:
1. Exact-match caching using Python dictionaries — understand the fundamentals without installing anything.
2. Semantic caching using embeddings — use your existing embedding model to identify similar questions.
We'll avoid Groq API calls during the basic implementation wherever possible.

One important concept before coding: A cache hit should return a stored answer only when the underlying policy documents and relevant permissions haven't changed. Otherwise, we risk returning outdated or inappropriate information.

"""

r"""
Stage 1: Exact-match caching using a Python dictionary.

We'll implement this independently first, so you understand the concept before integrating it into your RAG pipeline.
Step 1 — Create a new Python file
Create:

04_python_engineering/41_exact_match_caching.py

Add the following code:
"""