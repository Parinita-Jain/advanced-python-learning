r"""
I recommend adding this as a separate file and testing it, rather than replacing 37_langchain_rag_pipeline.py immediately.

Your version is a good next step: it is more concise and uses LangChain's built-in retriever and prompt-chain abstractions. However, there are a few important technical differences we should address before treating it as a better version.
What is better in your version
1. DirectoryLoader – loads multiple PDFs and text files without manually looping through files.
2. as_retriever() – uses LangChain's retriever interface instead of manually calling Chroma search.
3. similarity_score_threshold – delegates threshold filtering to the retriever.
4. ChatGroq – integrates Groq as a LangChain chat model.
5. ChatPromptTemplate and chain.invoke() – creates a cleaner, composable RAG chain.
These are useful patterns to learn. But there are some issues.
Four things to correct
1. The threshold is not a distance threshold.

Your existing code uses Chroma cosine distance, where lower is better. But LangChain's similarity_score_threshold expects a similarity score, where higher is better.

For Chroma's cosine metric:
\[
\text{Similarity}=1-\text{Cosine Distance}
\]

So a score_threshold of 0.50 is conceptually equivalent to a cosine distance of 0.50 or lower. The comment is reasonable, but the actual score conversion depends on the vector-store implementation. We should verify the returned scores rather than assume.

2. Checking whether the folder exists is not enough.

The folder may exist but contain an empty or incomplete database. It may also contain another collection. We should check whether the specific collection has records.

3. The database can become stale.

If you add or modify a policy document after the first run, your code will load the old database and won't re-ingest the changes. We'll address document synchronisation later.

4. The LLM is initialised even when no relevant documents are found.

This doesn't necessarily make an API call, but we can initialise it only when needed. That keeps the code cleaner and avoids unnecessary setup.
My recommendation: create a second implementation
Let's call it:

04_python_engineering/37_langchain_rag_retriever.py

We'll use a separate Chroma collection so this experiment doesn't interfere with your existing hr_policies_v2 collection.

One important improvement: instead of checking whether the database folder exists, we'll connect to the specific collection and check whether it contains records. If it is empty, we'll ingest the documents.
Step 1 — Install the Groq integration
Run this from the project root:
uv add langchain-groq


Step 2 — Create the new file
Use this version:
"""


import os
from pathlib import Path

from dotenv import load_dotenv

from langchain_community.document_loaders import (
    DirectoryLoader,
    PyPDFLoader,
    TextLoader,
)
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

load_dotenv(override=True)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS_FOLDER = PROJECT_ROOT / "documents"
CHROMA_FOLDER = PROJECT_ROOT / "chroma_db"

COLLECTION_NAME = "hr_policies_langchain_retriever_v1"


def load_and_split_documents():
    pdf_loader = DirectoryLoader(
        str(DOCUMENTS_FOLDER),
        glob="**/*.pdf",
        loader_cls=PyPDFLoader,
    )

    txt_loader = DirectoryLoader(
        str(DOCUMENTS_FOLDER),
        glob="**/*.txt",
        loader_cls=TextLoader,
    )

    documents = pdf_loader.load() + txt_loader.load()

    if not documents:
        raise ValueError("No PDF or TXT documents found.")

    splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        encoding_name="cl100k_base",
        chunk_size=200,
        chunk_overlap=50,
    )

    return splitter.split_documents(documents)


def create_or_load_vector_store():
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vector_store = Chroma(
        persist_directory=str(CHROMA_FOLDER),
        embedding_function=embeddings,
        collection_name=COLLECTION_NAME,
        collection_metadata={"hnsw:space": "cosine"},
    )

    existing_records = vector_store.get()

    if existing_records["ids"]:
        print("Loading existing vector database...")
        print("Existing records:", len(existing_records["ids"]))
    else:
        print("Creating vector database from documents...")

        chunks = load_and_split_documents()
        vector_store.add_documents(chunks)

        print("Documents added:", len(chunks))

    return vector_store


def create_retriever(vector_store):
    return vector_store.as_retriever(
        search_type="similarity_score_threshold",
        search_kwargs={
            "k": 3,
            "score_threshold": 0.50,
        },
    )


def create_rag_chain():
    llm = ChatGroq(
        model="openai/gpt-oss-120b",
        max_tokens=500,
    )

    prompt = ChatPromptTemplate.from_template("""
You are an assistant answering questions about company policies.

Rules:
- Answer only using the supplied context.
- Consider all relevant sources.
- Report conflicting policy information and identify its sources.
- Do not silently choose one source over another.
- Do not make assumptions.
- If the context does not contain the answer, say so.

Context:
{context}

Question:
{question}

Answer:
""")

    return prompt | llm


def main():
    vector_store = create_or_load_vector_store()
    retriever = create_retriever(vector_store)

    query = input("\nEnter your question: ")

    relevant_docs = retriever.invoke(query)

    if not relevant_docs:
        print("\nNo sufficiently relevant documents found.")
        return

    context = "\n\n".join(
        f"Source: {Path(doc.metadata.get('source', 'Unknown')).name}\n"
        f"Page: {doc.metadata.get('page', 'N/A')}\n"
        f"{doc.page_content}"
        for doc in relevant_docs
    )

    print("\nRetrieved documents:", len(relevant_docs))

    rag_chain = create_rag_chain()

    response = rag_chain.invoke({
        "context": context,
        "question": query,
    })

    print("\nRAG Answer:\n")
    print(response.content)


if __name__ == "__main__":
    main()


r"""
A few things to understand
- vector_store.get() checks whether the collection already has records.
- add_documents() embeds the chunks and stores them in Chroma.
- as_retriever() converts the vector store into LangChain's standard retriever interface.
- similarity_score_threshold filters by relevance score, where higher is better. For Chroma cosine distance, the usual conversion is 1 - distance; therefore, 0.50 corresponds to a distance of 0.50 or less.
- prompt | llm creates a LangChain runnable chain. The | operator connects the prompt to the language model.
One limitation remains: this version does not synchronise changes to existing documents. It only ingests documents when the collection is empty. We'll tackle that separately rather than complicate this exercise.
Step 3 — Test it
Run:
python .\04_python_engineering\37_langchain_rag_retriever.py
For the first test, use:
How many annual paid leave days are available?
You should see both conflicting sources if retrieval finds them:
- employee_policy.txt — 20 days.
- apextech_company_manual.pdf — 24 days.
This will require one Groq call. We won't make additional calls unless needed.

One important distinction: this is a second implementation of the same RAG pipeline, not necessarily a universally better one. The purpose is to understand how LangChain's retriever and runnable abstractions simplify the code while preserving the underlying RAG stages.

Run it and share the output. We'll compare it with your previous implementation.

"""

"""

is this important from interview point of view or i can skip this and move ahead?

move ahead?
You can skip this implementation and move ahead. From an interview point of view, understanding the concepts is much more important than writing two versions of the same RAG pipeline.

I would rate the importance as follows:

Topic

Interview importance

RAG architecture and end-to-end flow

Very high

Document loading and chunking

Very high

Embeddings and vector databases

Very high

Similarity search, top-k and distance metrics

Very high

Retrieval thresholds and relevance

High

Prompt construction and context management

Very high

LangChain retrievers

High

ChatPromptTemplate and LCEL (prompt \| llm)

High

DirectoryLoader versus manually loading documents

Low

Rewriting the same pipeline using another coding style

Low

What you should know for interviews
Be comfortable explaining these three things:

1. What is a LangChain Retriever?

A retriever takes a query and returns relevant documents. It provides a standard interface, typically through invoke(), regardless of the underlying retrieval mechanism.

2. What is the difference between a Vector Store and a Retriever?

Vector store: stores embeddings and performs similarity searches.

Retriever: provides an interface for fetching relevant documents. It can use a vector store internally.

3. What is LCEL?

LangChain Expression Language allows components to be connected using the pipe operator.

For example:

chain = prompt | llm
response = chain.invoke({
    "context": context,
    "question": query
})

You should understand what happens, but you don't need to memorise the syntax.
My recommendation
Let's consider Project 37 complete. Keep your existing working implementation as your reference and skip creating the second file.

Move to Project 38 — RAG Evaluation and Retrieval Optimization.

This is more valuable for your Applied AI / GenAI Engineer interviews because you need to demonstrate that you can identify why a RAG system retrieves incorrect documents, misses relevant information, or produces unreliable answers.

We'll cover retrieval precision, recall, MRR, context relevance, answer faithfulness, and practical optimization.

That is a better use of your preparation time.
"""

"""
Great. We'll move to **Project 38 — RAG Evaluation and Retrieval Optimization**.

We'll work practically, using your existing ChromaDB policy documents and LangChain pipeline. We'll start with **Exercise 1: Why does a RAG system need evaluation?**

The key distinction to understand:

- **Retrieval evaluation:** Did the system fetch the right documents?
- **Generation evaluation:** Did the LLM produce a correct, grounded answer using those documents?

A RAG system can fail at either stage. A fluent answer doesn't necessarily mean retrieval was good.

We'll build this step by step, with minimal Groq API calls.

**Exercise 1 — Knowledge check**

Suppose a user asks:

*"How many annual paid leave days are available?"*

The retriever returns:

- Document A: 20 days of annual leave.
- Document B: 24 days of annual leave.
- Document C: Password security policy.

The LLM answers: "Employees receive 20 days of annual leave."

Where is the potential problem?

A. Only the LLM\
B. Only the retriever\
C. Both retrieval and generation may need evaluation\
D. The embedding model is necessarily incorrect

What is your answer?
"""

"""

Correct — C

Both retrieval and generation need evaluation. Let's examine why.

- **Retrieval issue:** Document C (password security) is irrelevant and should ideally not have been retrieved. Documents A and B are relevant, but they contain conflicting information.
- **Generation issue:** The LLM selected 20 days without acknowledging the conflicting 24-day policy. It should have reported both figures and identified their sources.

This illustrates an important principle:

**Good retrieval does not automatically guarantee a good answer, and a fluent answer does not guarantee good retrieval.**

## **Exercise 2 — Retrieval evaluation**

Suppose the actual relevant documents for a query are A, B and C.

Your retriever returns A, B, D and E.

Which metric tells us what proportion of the retrieved documents are actually relevant?

A. Recall\
B. Precision\
C. MRR\
D. Faithfulness

What's your answer?
"""

r"""

Let's understand these two metrics first. They are fundamental to RAG interviews.
1. Precision vs Recall
Suppose the retriever returns four documents:
- A — Relevant
- B — Relevant
- D — Irrelevant
- E — Irrelevant
There are actually three relevant documents in the entire knowledge base: A, B and C.

Precision — How many retrieved documents are relevant?
\[
Precision = {Relevant  Retrieved}/{Total Retrieved}
\]

\[
= \frac{2}{4}=0.50
\]

50% Precision

Recall — How many of all relevant documents did we retrieve?
\[
Recall = \frac{Relevant\ Retrieved}{Total\ Relevant}
\]

\[
= \frac{2}{3}=0.667
\]

66.7% Recall

2. Easy way to remember
- Precision: Of what I retrieved, how much was correct?
- Recall: Of what I should have retrieved, how much did I find?
how many relevant documents exist in the entire knowledge base.
Your instinct about Recall was understandable because it deals with finding relevant information. 
But the question specifically asked about the proportion of retrieved documents that are relevant — that's Precision.
"""

"""
One more important concept
Situation	What it means
High Precision	Very few irrelevant documents retrieved
Low Precision	Too many irrelevant documents retrieved
High Recall	Most relevant documents successfully retrieved
Low Recall	Many relevant documents are missed
"""

"""
Next question: Suppose a RAG system retrieves all 10 relevant documents, but also retrieves 90 irrelevant documents.

What is its Recall?

A. 10%

B. 50%

C. 90%

D. 100%
"""

r"""

Remember, Recall measures how many of the relevant documents we successfully retrieved.
\[
Recall = \frac{Relevant\ Retrieved}{Total\ Relevant}
\]

Here:
- Relevant documents retrieved = 10
- Total relevant documents available = 10
\[
Recall = \frac{10}{10}=100\%
\]

The 90 irrelevant documents do not affect Recall. They affect Precision.

Let's calculate both:
Metric	Calculation	Result
Precision	10 / 100	10%
Recall	10 / 10	100%

Remember this distinction:
- Precision penalises irrelevant documents.
- Recall penalises missed relevant documents.
This is a classic interview question.
Next question
A RAG system retrieves 8 relevant documents out of 10 relevant documents available, along with 2 irrelevant documents.

What are its Precision and Recall?
"""

r"""
Your Recall is correct, but your Precision needs correction.

Let's calculate both.

Given:
- Relevant documents retrieved = 8
- Total relevant documents available = 10
- Irrelevant documents retrieved = 2
- Total documents retrieved = 8 + 2 = 10
1. Recall
\[
Recall = \frac{8}{10}\times100 = 80\%
\]
Correct
2. Precision
\[
Precision = \frac{8}{10}\times100 = 80\%
\]
Corrected result: 80%
Your mistake was using the number of irrelevant documents (2) as the numerator.
Remember
- Precision = Relevant retrieved / All retrieved
- Recall = Relevant retrieved / All relevant available
Let's reinforce this with one more question.

A retriever returns 5 documents. All 5 are relevant, but 5 other relevant documents were missed.

What are Precision and Recall?

Take a shot at both.

Excellent. You've understood Precision and Recall.

Given:
- Relevant documents retrieved = 5
- Irrelevant documents retrieved = 0
- Total relevant documents available = 10
Metric	Calculation	Result
Precision	5 / 5	100%
Recall	5 / 10	50%
What does this tell us?
The retriever is very selective:
- Everything it retrieves is relevant.
- But it misses half of the relevant documents.
This is a classic trade-off:
- Increasing Recall may bring in more relevant documents but also introduce irrelevant ones.
- Increasing Precision may reduce irrelevant context but risk missing useful information.
In RAG, we want a good balance between the two.
Next concept: F1 Score
F1 Score combines Precision and Recall into a single metric using their harmonic mean:
\[
F1 = 2 \times \frac{Precision \times Recall}{Precision+Recall}
\]
For our example:
\[
F1=2\times\frac{1.0\times0.5}{1.0+0.5}=0.667
\]
F1 Score = 66.7%

We'll practise this with a couple of examples before moving to MRR (Mean Reciprocal Rank), another important retrieval metric.
"""

r"""
MRR (Mean Reciprocal Rank)
MRR evaluates how high the first relevant document appears in the retrieved results.

Suppose a user asks about the password policy, and the retriever returns:
Rank	Retrieved document	Relevant?
1	Remote work policy	No
2	Annual leave policy	No
3	Password security policy	Yes
4	Expense reimbursement	No
The first relevant document appears at rank 3.
\[
Reciprocal\ Rank = \frac{1}{3}=0.333
\]
If the first relevant document were at rank 1, the reciprocal rank would be 1. If at rank 2, it would be 0.5.

MRR is the average reciprocal rank across multiple queries.
Knowledge check
A retriever returns the first relevant document at rank 2 for a query.

What is its Reciprocal Rank?

A. 1.0

B. 0.5

C. 0.25

D. 2.0
"""
r"""
\[
Reciprocal\ Rank = \frac{1}{Rank}=\frac{1}{2}=0.5
\]

Quick MRR revision
First relevant result position	Reciprocal Rank
1	1.00
2	0.50
3	0.33
4	0.25
5	0.20

For multiple queries, calculate each Reciprocal Rank and take their average.

For example, if three queries have first relevant results at ranks 1, 2 and 4:
\[
MRR = \frac{1+0.5+0.25}{3}=0.583
\]

Interview takeaway: Precision and Recall measure retrieval relevance and coverage. MRR measures how early the first relevant result appears.
Next: RAG generation evaluation
We've covered three retrieval metrics:
1. Precision
2. Recall and F1 Score
3. MRR
Next we'll cover two important generation-evaluation concepts:
- Faithfulness: Is the answer supported by the retrieved context?
- Answer Relevance: Does the answer actually address the user's question?
"""
"""
1. Faithfulness
Faithfulness measures whether the LLM's answer is supported by the retrieved documents.

Consider this example from your company policy documents.

Retrieved context:
Employees must change their passwords every 90 days. Multi-factor authentication (MFA) must be enabled.

LLM answer A:
Employees must change their passwords every 90 days and enable MFA.

LLM answer B:
Employees must change their passwords every 60 days and enable MFA.

Answer A — Faithful
 

Answer B is not faithful because the retrieved context says 90 days, not 60 days.

Important: An answer can sound convincing and still be unfaithful.
2. Answer Relevance
Answer relevance measures whether the generated answer actually addresses the user's question.

User question:
How many days in advance should planned leave be requested?

Retrieved context:
Planned leave exceeding two consecutive days must be submitted through the HR portal at least seven days in advance.

LLM answer A:
Planned leave exceeding two consecutive days must be requested at least seven days in advance.

LLM answer B:
Employees must change their passwords every 90 days.

Answer A is relevant. Answer B may be factually correct according to another policy, but it doesn't answer the question.
"""

r"""
3. Understand the difference
Metric	What does it evaluate?
Faithfulness	Is the answer supported by the context?
Answer relevance	Does the answer address the question?
Context relevance	Are the retrieved documents relevant to the question?
These are three distinct dimensions of RAG evaluation.
Knowledge check
A user asks:

"What is the company's remote work policy?"

Retrieved context says employees can work remotely up to two days per week with manager approval.

The LLM answers:

"Employees can work remotely up to three days per week with manager approval."

Which evaluation metric identifies the primary problem?

A. Answer relevance

B. Faithfulness

C. MRR

D. Recall

What's your answer?

Not quite. The correct answer is B. Faithfulness.

Here's the distinction:
- The answer is relevant because it addresses the remote-work question.
- But it is not faithful because the context says two days, while the LLM claims three days.
So the answer has:
- Answer relevance: High
- Faithfulness: Low
Remember this interview distinction
An answer can be relevant but factually unsupported by the retrieved context.
One more example
User asks: "How many annual paid leave days are available?"

Retrieved context says: "Employees receive 24 paid annual leave days."

LLM answers: "Employees receive 24 paid annual leave days, along with free health insurance."

The leave figure is supported, but the health insurance claim is not in the retrieved context.

Which metric identifies the problem?

A. Answer relevance
B. Faithfulness
C. MRR
D. Recall
"""

"""
The unsupported health-insurance claim is a faithfulness problem because the retrieved context doesn't support it.

The answer is still relevant to the leave question, but it introduces an unsupported additional claim.
Quick revision: RAG evaluation metrics
Metric	What it checks
Precision	How many retrieved documents are relevant?
Recall	How many relevant documents were retrieved?
F1 Score	Balance between precision and recall
MRR	How early does the first relevant document appear?
Context relevance	Is the retrieved context relevant to the question?
Faithfulness	Is the answer supported by the context?
Answer relevance	Does the answer address the question?
Next: Practical evaluation of your RAG pipeline
We'll now move from theory to practice.

I suggest three exercises:
1. Retrieval evaluation: Create test questions and identify expected relevant documents.
2. Retrieval optimization: Experiment with chunk size, overlap, top-k and similarity thresholds.
3. Answer evaluation: Assess faithfulness and answer relevance without repeatedly calling Groq.
Let's start with Exercise 1: building a small evaluation dataset using your existing company policy documents.
"""

"""
Project 38 — Exercise 1: Building a RAG Evaluation Dataset.

Before optimizing retrieval, we need a way to measure whether it is improving.
1. What is an evaluation dataset?
It is a collection of test questions for which we already know which documents should be retrieved.

We'll use your existing company policy documents.

For example:
Test question	Expected relevant content
How often should passwords be changed?	Password Security
How many remote workdays are allowed?	Remote Work
How many annual paid leave days are available?	Annual Leave
What is the expense reimbursement deadline?	Expense Reimbursement
What is the maternity leave policy?	No relevant information in the available policies

The last question is particularly useful for testing whether your system can abstain rather than retrieve unrelated information.
2. Create a new Python file
File:

04_python_engineering/38_rag_evaluation_dataset.py

Add this code:
"""