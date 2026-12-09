import time

from pathlib import Path
import hashlib

import os
from dotenv import load_dotenv
from groq import Groq

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

load_dotenv(override=True)

# 1. Paths and configuration

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS_FOLDER = PROJECT_ROOT / "documents"
CHROMA_FOLDER = PROJECT_ROOT / "chroma_db"

COLLECTION_NAME = "hr_policies_v2"


# 2. Load documents

def load_documents():

    documents = []

    for file_path in DOCUMENTS_FOLDER.iterdir():

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() == ".txt":

            loader = TextLoader(
                str(file_path),
                encoding="utf-8"
            )

        elif file_path.suffix.lower() == ".pdf":

            loader = PyPDFLoader(str(file_path))

        else:
            continue

        documents.extend(loader.load())

    return documents


# 3. Split documents into chunks

def split_documents(documents):

    splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        encoding_name="cl100k_base",
        chunk_size=200,
        chunk_overlap=50
    )

    return splitter.split_documents(documents)


# 4. Generate embeddings and store in ChromaDB

def create_vector_store(chunks, embeddings):

    # Generate repeatable IDs for each source/page/chunk.
    ids = []

    for index, chunk in enumerate(chunks):

        source = chunk.metadata.get("source", "")
        page = chunk.metadata.get("page", "")

        unique_text = (
            f"{source}|{page}|{index}|{chunk.page_content}"
        )

        chunk_id = hashlib.sha256(
            unique_text.encode("utf-8")
        ).hexdigest()

        ids.append(chunk_id)

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        ids=ids,
        collection_name=COLLECTION_NAME,
        persist_directory=str(CHROMA_FOLDER),
        collection_metadata={"hnsw:space": "cosine"}
    )

    return vector_store


def initialize_vector_store():

    print("Loading documents...")

    documents = load_documents()

    if not documents:
        raise ValueError("No documents found.")

    print("Total loaded documents:", len(documents))

    chunks = split_documents(documents)

    print("Total chunks:", len(chunks))

    print("Loading embedding model...")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    print("Creating vector store...")

    vector_store = create_vector_store(chunks, embeddings)

    print(
        "Total records in ChromaDB:",
        vector_store._collection.count()
    )

    return vector_store


# 5. Retrieve documents based on user query


def retrieve_documents(vector_store, query):

    DISTANCE_THRESHOLD = 0.70

    start_time = time.perf_counter()

    results = vector_store.similarity_search_with_score(
        query,
        k=3
    )

    end_time = time.perf_counter()

    retrieval_time = end_time - start_time

    print("\n--- Retrieval Debug ---")

    for document, distance in results:
        print(
            "Source:",
            Path(document.metadata.get("source", "Unknown")).name
        )
        print("Distance:", round(distance, 4))

    print(f"Retrieval time: {retrieval_time:.6f} seconds")

    accepted_results = [
        (document, distance)
        for document, distance in results
        if distance <= DISTANCE_THRESHOLD
    ]

    if not accepted_results:
        print("No sufficiently relevant documents found.")
        return []

    return accepted_results



def build_prompt(query, retrieved_results):

    start_time = time.perf_counter()

    context_parts = []

    for document, distance in retrieved_results:

        source = Path(
            document.metadata.get("source", "Unknown")
        ).name

        context_parts.append(
            f"""
                Source: {source}
                Content:
                {document.page_content}
                """
        )

    context = "\n".join(context_parts)

    prompt = f"""
        You are an assistant answering questions about company policies.

        IMPORTANT RULES:

        1. Read ALL the retrieved context before answering.
        2. Identify every source that contains information relevant
        to the user's question.
        3. Do not ignore relevant information from any source.
        4. If sources provide different answers, explicitly report
        every conflicting value and its source.
        5. Never choose one conflicting source over another.
        6. Do not make assumptions or use outside knowledge.
        7. If no relevant information exists, say so.

        Context:
        {context}

        User Question:
        {query}

        Answer:
        """

    end_time = time.perf_counter()

    context_preparation_time = end_time - start_time

    print(
        f"Context preparation time: "
        f"{context_preparation_time:.6f} seconds"
    )

    return prompt


def generate_answer(prompt):

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY not found in environment.")

    client = Groq(api_key=api_key)

    start_time = time.perf_counter()

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        max_completion_tokens=500
    )

    end_time = time.perf_counter()

    generation_time = end_time - start_time

    print(f"LLM generation time: {generation_time:.6f} seconds")

    return response.choices[0].message.content


def run_rag_query(vector_store, query):

    retrieved_results = retrieve_documents(
        vector_store,
        query
    )

    if not retrieved_results:
        return {
            "retrieved_results": [],
            "answer": (
                "The available documents do not contain "
                "sufficient information to answer this question."
            )
        }

    prompt = build_prompt(query, retrieved_results)

    answer = generate_answer(prompt)

    return {
        "retrieved_results": retrieved_results,
        "answer": answer
    }


def main():

    print("Loading documents...")

    documents = load_documents()

    if not documents:
        print("No documents found.")
        return

    print("Total loaded documents:", len(documents))

    print("\nSplitting documents...")

    chunks = split_documents(documents)

    print("Total chunks:", len(chunks))

    print("\nLoading embedding model...")

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    print("\nStoring chunks in ChromaDB...")

    vector_store = create_vector_store(chunks, embeddings)

    print(
        "Total records in ChromaDB:",
        vector_store._collection.count()
    )

    # Ask a question
  
    query = input("\nEnter your question: ")

    retrieved_results = retrieve_documents(vector_store, query)

    print("\n--- DEBUG: Retrieved documents ---")

    for document, distance in retrieved_results:
        print("\nSource:", document.metadata.get("source"))
        print("Distance:", distance)
        print("Content:", document.page_content)
        print("-" * 60)

    

    if retrieved_results:

        prompt = build_prompt(query, retrieved_results)

        print("\n--- DEBUG: FINAL PROMPT ---")
        print(prompt)

        print("Prompt type:", type(prompt))

        print("Prompt is None:", prompt is None)

        if not prompt:
            print("Error: Prompt is empty. Skipping Groq API call.")
            return

        print("\nGenerating answer using Groq...")

        answer = generate_answer(prompt)

        print("\nRAG Answer:\n")
        print(answer)

        # 1. Display the question
        print("\n========== QUESTION ==========")
        print(query)

        # 2. Display retrieved contexts
        print("\n========== RETRIEVED CONTEXTS ==========")

        for index, (document, distance) in enumerate(retrieved_results, start=1):
            print(f"\nContext {index}")
            print("Source:", Path(document.metadata.get("source", "Unknown")).name)
            print("Distance:", round(distance, 4))
            print("Content:", document.page_content)

        # 3. Display generated answer
        print("\n========== GENERATED ANSWER ==========")
        print(answer)


if __name__ == "__main__":
    main()


r"""

3. Run the script
python .\04_python_engineering\37_langchain_rag_pipeline.py
Try these questions individually:
1. How many annual paid leave days are available?
2. How often should employees change their passwords?
3. Can employees work remotely?
4. What is the maternity leave policy?
You can type a different question each time the script runs.
4. Understand the complete pipeline
Here's how the LangChain components map to the work you've already done:
Stage	LangChain component	What it does
Ingest	PyPDFLoader, TextLoader	Reads documents
Chunk	RecursiveCharacterTextSplitter	Splits documents
Embed	HuggingFaceEmbeddings	Converts text into vectors
Store	Chroma	Stores vectors and metadata
Retrieve	similarity_search_with_score()	Finds relevant chunks
Three important notes
1. similarity_search_with_score() returns a document and its distance. Lower distance means closer under our configured cosine metric.
2. We use repeatable IDs so rerunning ingestion updates matching records instead of blindly creating new IDs. If a document is shortened or chunks are removed, old unmatched chunks can still remain. We'll implement proper synchronisation later.
3. This version retrieves documents but does not yet generate an LLM answer. That's our next step.
5. What I want you to do
First, install the packages, create the script and run it.

Don't worry about memorising the code. Pay attention to how LangChain replaces the individual functions we previously wrote ourselves.

Share the output for the annual leave question first. We'll verify the retrieval results and then build the LLM answer-generation stage.

"""
r"""
Actual output--
(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> python .\04_python_engineering\37_langchain_rag_pipeline.py
C:\Users\sagar\Documents\advanced-python-learning\04_python_engineering\37_langchain_rag_pipeline.py:5: DeprecationWarning: `langchain-community` is being sunset and is no longer actively maintained. See https://github.com/langchain-ai/langchain-community/issues/674 for details and migration guidance toward standalone integration packages.
  from langchain_community.document_loaders import PyPDFLoader, TextLoader
Loading documents...
Total loaded documents: 4

Splitting documents...
Total chunks: 9

Loading embedding model...
Loading weights: 100%|████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 2864.79it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.

Storing chunks in ChromaDB...
Total records in ChromaDB: 9

Enter your question: What is the maternity leave policy?

Retrieved documents:

Source: C:\Users\sagar\Documents\advanced-python-learning\documents\employee_policy.txt
Page: N/A
Distance: 0.5437464118003845
Text:
Employee Leave Policy

Employees are entitled to 20 days of paid leave per year.

Employees must submit leave requests at least three working days in advance.

Emergency leave may be approved by the reporting manager.

Unused leave may be carried forward according to company policy.

Employees should contact the HR department for leave-related queries.
------------------------------------------------------------
Source: C:\Users\sagar\Documents\advanced-python-learning\documents\apextech_company_manual.pdf
Page: 0
Distance: 0.5802626013755798
Text:
days lapse automatically.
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
------------------------------------------------------------
Source: C:\Users\sagar\Documents\advanced-python-learning\documents\company_manual.pdf
Page: 0
Distance: 0.5802959203720093
Text:
ApexTech Solutions — Employee Handbook & IT Security Policy 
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
------------------------------------------------------------
(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> python .\04_python_engineering\37_langchain_rag_pipeline.py
C:\Users\sagar\Documents\advanced-python-learning\04_python_engineering\37_langchain_rag_pipeline.py:5: DeprecationWarning: `langchain-community` is being sunset and is no longer actively maintained. See https://github.com/langchain-ai/langchain-community/issues/674 for details and migration guidance toward standalone integration packages.
  from langchain_community.document_loaders import PyPDFLoader, TextLoader
Loading documents...
Total loaded documents: 4

Splitting documents...
Total chunks: 9

Loading embedding model...
Loading weights: 100%|████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 3095.18it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.

Storing chunks in ChromaDB...
Total records in ChromaDB: 9

Enter your question: How many annual paid leave days are available?

Retrieved documents:

Source: C:\Users\sagar\Documents\advanced-python-learning\documents\employee_policy.txt
Page: N/A
Distance: 0.3567793369293213
Text:
Employee Leave Policy

Employees are entitled to 20 days of paid leave per year.

Employees must submit leave requests at least three working days in advance.

Emergency leave may be approved by the reporting manager.

Unused leave may be carried forward according to company policy.

Employees should contact the HR department for leave-related queries.
------------------------------------------------------------
Source: C:\Users\sagar\Documents\advanced-python-learning\documents\apextech_company_manual.pdf
Page: 0
Distance: 0.40087902545928955
Text:
members are expected to be reachable on Slack and company email for team syncs and client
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
------------------------------------------------------------
Source: C:\Users\sagar\Documents\advanced-python-learning\documents\apextech_company_manual.pdf
Page: 0
Distance: 0.45168423652648926
Text:
days lapse automatically.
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
------------------------------------------------------------
(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning>
"""
r"""
Excellent! Your LangChain pipeline is working on your home laptop. Both tests completed successfully.

Let's understand the output and address two important implementation details.
1. Your results
Query: Maternity leave policy
Rank	Source	Distance
1	employee_policy.txt	0.544
2	apextech_company_manual.pdf	0.580
3	company_manual.pdf	0.580

None of these chunks actually provides a maternity leave policy.

This is an important observation: your current LangChain script has no distance threshold or abstention logic. It returns the three nearest chunks even when they are irrelevant.
Query: Annual paid leave
Rank	Source	Retrieved information	Distance
1	employee_policy.txt	20 days	0.357
2	apextech_company_manual.pdf	24 days	0.401
3	apextech_company_manual.pdf	24 days and related leave rules	0.452

The retrieval is successful, but the conflicting policies remain.

Notice that the distances differ slightly from your earlier manual ChromaDB implementation. This is expected because your LangChain splitter creates different chunks.
2. Understanding the LangChain deprecation warning
You received:

DeprecationWarning: langchain-community is being sunset

This is a warning, not an execution failure.

Your current code imports:
from langchain_community.document_loaders import PyPDFLoader, TextLoader



We can migrate to the newer standalone loader package later. For now, your code works, so I recommend not changing several things simultaneously.

The Hugging Face authentication warning is also harmless.
3. One important issue: repeated ingestion
Your output says:
Total records in ChromaDB: 9


Your script calls:
Chroma.from_documents(...)



This is convenient, but it does not provide a clean replacement strategy for an existing collection. Repeated ingestion can leave old or duplicate records depending on IDs and the contents of the source documents.

We'll implement proper synchronisation later, just as we discussed for the manual ChromaDB pipeline.

4. What you have learned so far
You now have two implementations of the same architecture:
Manual implementation

You control the individual steps.

pypdf → tiktoken → SentenceTransformer → ChromaDB

LangChain implementation

Framework components simplify the workflow.

Document Loaders → Text Splitters → HuggingFaceEmbeddings → Chroma

This distinction is worth remembering for interviews: LangChain does not replace the underlying embedding model or vector database. It provides abstractions and integrations around them.
5. Next exercise: Add a relevance threshold
Let's make your LangChain retrieval safer before introducing the LLM.

In 37_langchain_rag_pipeline.py, find:
"""
r"""

This uses the same illustrative threshold we used in the manual implementation. It is not a universally valid cutoff.
Test these two questions
1. How many annual paid leave days are available?
2. What is the maternity leave policy?
Expected behaviour:
- Annual leave: relevant chunks should be returned.
- Maternity leave: ideally no chunks should pass the threshold.
One question before we proceed: Do you understand why LangChain's similarity_search_with_score() returns a distance score rather than a percentage of relevance?
 

"""

r"""
We've completed document loading, chunking, embedding, storage and semantic retrieval. Now let's add an important safeguard: similarity threshold and abstention.
Step 1: Add a distance threshold
Open:

04_python_engineering/37_langchain_rag_pipeline.py

Find the retrieve_documents() function and replace it with:

Step 2: Test two queries
Run the script:
python .\04_python_engineering\37_langchain_rag_pipeline.py
Test these separately:
1. How many annual paid leave days are available?
2. What is the maternity leave policy?
With the threshold set to 0.50, the first query should retrieve relevant leave information, while the second may return no sufficiently relevant documents.

Note: The threshold is illustrative. It must eventually be calibrated against real queries and known relevant documents.
Step 3: One knowledge-check question
Why does similarity_search_with_score() return a distance value rather than a percentage?

A. Because ChromaDB cannot calculate similarity.

B. Because the score represents the distance between the query embedding and document embeddings; lower means closer.

C. Because LangChain converts every score into a percentage only when an LLM is connected.

What is your answer?
"""
"""

Have we implemented a complete RAG system?
Not yet. We have implemented the retrieval part of RAG, but not the complete Retrieval-Augmented Generation pipeline.

Think of RAG as two major stages:
1. Indexing pipeline — implemented
1. Load documents (TXT/PDF)
2. Split documents into chunks
3. Generate embeddings
4. Store chunks and embeddings in ChromaDB
Completed
2. Question-answering pipeline — partially implemented
1. Accept a user question
2. Convert question into an embedding
3. Retrieve relevant chunks from ChromaDB
4. Apply distance threshold and reject weak matches
5. Construct a prompt using retrieved context
6. Send prompt to an LLM (Groq)
7. Generate an answer grounded in retrieved documents
Remaining: prompt construction and LLM generation
What is missing?
For example, suppose you ask:

"How many annual paid leave days do employees get?"

Our current system retrieves documents mentioning 20 days and 24 days. But it doesn't yet ask an LLM to interpret those documents and formulate an answer.

The next stage will be to:
1. Pass the retrieved chunks to Groq's LLM.
2. Instruct it to answer only from the supplied context.
3. Ask it to acknowledge conflicting information rather than inventing a resolution.
4. Return the answer along with its source documents.
What remains in our learning roadmap?
Project	Topic	Status
33–36	Ingestion, chunking, embeddings, ChromaDB	Completed
37	LangChain retrieval pipeline	In progress
38	Prompt construction and context management	Next
39	Connect Groq LLM and generate answers	Pending
40	Retrieval evaluation and optimization	Pending
41	Advanced RAG techniques	Pending
42	End-to-end RAG with FastAPI	Pending
My recommendation: Let's build the complete RAG pipeline using LangChain and Groq, rather than stopping at retrieval. We'll retain the existing ChromaDB implementation and add generation to it.

That will give you a working end-to-end RAG application, not just a vector search demonstration.
"""
"""
Step 2: Construct the RAG prompt
Our next task is to combine two things:
- User question: What the user wants to know.
- Retrieved context: Relevant passages found in ChromaDB.
The LLM will eventually receive both and generate an answer.
1. Modify retrieve_documents()
In 37_langchain_rag_pipeline.py, replace your existing function with this version. The important change is that it returns the retrieved documents instead of just printing them.

"""

r"""
2. Add a new function: build_prompt()
Add this function below retrieve_documents():
"""

r"""
3. Update main()
Find the existing code near the end of main():

query = input("\nEnter your question: ")

retrieve_documents(vector_store, query)

Replace it with:

query = input("\nEnter your question: ")

retrieved_results = retrieve_documents(vector_store, query)

if retrieved_results:

    prompt = build_prompt(query, retrieved_results)

    print("\nGenerated RAG Prompt:\n")
    print(prompt)
"""

r"""
4. Run and test
python .\04_python_engineering\37_langchain_rag_pipeline.py
Try:
How many annual paid leave days are available?
You should see a prompt containing the retrieved document passages, their sources, and your question.

What we've achieved

We now have the first three stages of the question-answering pipeline:
1. Retrieve relevant chunks.
2. Filter out weak matches.
3. Construct a prompt containing the context and question.
We have not connected the LLM yet. That is our next step, using your existing Groq API configuration.

Run this and share the output. We'll inspect the prompt before sending it to the LLM.
"""

r"""
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.

Storing chunks in ChromaDB...
Total records in ChromaDB: 9

Enter your question: How many annual paid leave days are available?

Generated RAG Prompt:


You are an assistant answering questions about company policies.

Answer the user's question using ONLY the information
provided in the context below.

If the context does not contain the answer, say:
"I could not find this information in the available documents."

If the documents contain conflicting information,
clearly mention the conflict and identify the sources.

Context:

Source: C:\Users\hp\Documents\Austria\Advanced_python_learning\documents\employee_policy.txt
Content:
Employee Leave Policy

Employees are entitled to 20 days of paid leave per year.

Employees must submit leave requests at least three working days in advance.

Emergency leave may be approved by the reporting manager.

Unused leave may be carried forward according to company policy.

Employees should contact the HR department for leave-related queries.


Source: C:\Users\hp\Documents\Austria\Advanced_python_learning\documents\apextech_company_manual.pdf
Content:
members are expected to be reachable on Slack and company email for team syncs and client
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


Source: C:\Users\hp\Documents\Austria\Advanced_python_learning\documents\apextech_company_manual.pdf
Content:
days lapse automatically.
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



User Question:
How many annual paid leave days are available?

Answer:


(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""
"""
Excellent. Your prompt construction is working correctly, and the retrieved context demonstrates exactly why RAG needs source-aware answers.
1. What the retrieved context tells us
Your system retrieved two conflicting policies:
Source	Annual paid leave
employee_policy.txt	20 days
apextech_company_manual.pdf	24 days

The second source also specifies 10 days of paid sick leave.

Important observation: Your system has successfully retrieved both policies, but it should not automatically decide that 24 days is correct. It must report the conflict and identify the sources.
2. A small improvement to the prompt
Currently, your prompt asks the LLM to mention conflicts. Let's make that instruction more explicit.

In build_prompt(), replace the instruction section with:
"""

r"""
This is an example of prompt engineering for grounded generation.
3. Next: Connect Groq LLM
We'll now use your existing Groq API key from .env and the openai/gpt-oss-120b model.

Before proceeding, one question:

Have you already installed the Groq Python package in this office laptop's environment?

uv add groq python-dotenv

"""

"""

Great. Let's connect Groq to the RAG pipeline.
Step 3: Generate an answer using Groq
We'll use the Groq SDK directly for now. This makes it easier to understand what LangChain is doing behind the scenes.
1. Add imports
At the top of 37_langchain_rag_pipeline.py, add:
import os
from dotenv import load_dotenv
from groq import Groq



2. Load your environment variables
Add this immediately after the imports:
load_dotenv(override=True)
"""

r"""
(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python .\04_python_engineering\37_langchain_rag_pipeline.py
C:\Users\hp\Documents\Austria\Advanced_python_learning\04_python_engineering\37_langchain_rag_pipeline.py:9: DeprecationWarning: `langchain-community` is being sunset and is no longer actively maintained. See https://github.com/langchain-ai/langchain-community/issues/674 for details and migration guidance toward standalone integration packages.  from langchain_community.document_loaders import PyPDFLoader, TextLoader
Loading documents...
Total loaded documents: 4

Splitting documents...
Total chunks: 9

Loading embedding model...
Loading weights: 100%|██████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 2045.84it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.

Storing chunks in ChromaDB...
Total records in ChromaDB: 9

Enter your question: How many annual paid leave days are available?
Prompt type: <class 'str'>
Prompt is None: False

Generating answer using Groq...

RAG Answer:

According to the employee policy file (**C:\Users\hp\Documents\Austria\Advanced_python_learning\documents\employee_policy.txt**), employees are entitled to **20 days of paid leave per year**.

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""

r"""
the Groq connection is now working. Your first end-to-end generation call succeeded.

However, there is an important problem with the answer.
1. Did the RAG system answer correctly?
Partially correct
The retrieved context contained:
Source	Policy
employee_policy.txt	20 days
apextech_company_manual.pdf	24 days

But the LLM reported only 20 days and ignored the conflicting 24-day policy.

This is a useful finding: retrieval worked, but grounded answer generation did not follow our conflict-handling instruction properly.
2. Why did this happen?
Our prompt asks the LLM to identify conflicts, but it doesn't explicitly force it to examine every retrieved source before answering.

Let's strengthen it.

In build_prompt(), replace the instruction section with:

"""

"""
3. Do we need to call Groq again?
Yes, but only once for this test. The earlier request has already completed; we need a new generation to test the improved prompt.

Use the same annual leave question.
4. What I want to establish
Our target answer should be approximately:
- employee_policy.txt: 20 days.
- apextech_company_manual.pdf: 24 days.
- The available documents conflict; the system cannot determine which policy is authoritative.
This is an important RAG engineering principle: retrieving the right documents does not automatically guarantee a correct answer.

Let's see whether the improved prompt fixes it.
"""

r"""
(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python .\04_python_engineering\37_langchain_rag_pipeline.py
C:\Users\hp\Documents\Austria\Advanced_python_learning\04_python_engineering\37_langchain_rag_pipeline.py:9: DeprecationWarning: `langchain-community` is being sunset and is no longer actively maintained. See https://github.com/langchain-ai/langchain-community/issues/674 for details and migration guidance toward standalone integration packages.  from langchain_community.document_loaders import PyPDFLoader, TextLoader
Loading documents...
Total loaded documents: 4

Splitting documents...
Total chunks: 9

Loading embedding model...
Loading weights: 100%|██████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 4195.08it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.

Storing chunks in ChromaDB...
Total records in ChromaDB: 9

Enter your question: How many annual paid leave days are available?

--- DEBUG: Retrieved documents ---

Source: C:\Users\hp\Documents\Austria\Advanced_python_learning\documents\employee_policy.txt
Distance: 0.35677939653396606
Content: Employee Leave Policy

Employees are entitled to 20 days of paid leave per year.

Employees must submit leave requests at least three working days in advance.

Emergency leave may be approved by the reporting manager.

Unused leave may be carried forward according to company policy.

Employees should contact the HR department for leave-related queries.
------------------------------------------------------------

Source: C:\Users\hp\Documents\Austria\Advanced_python_learning\documents\apextech_company_manual.pdf
Distance: 0.4008790850639343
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
------------------------------------------------------------

Source: C:\Users\hp\Documents\Austria\Advanced_python_learning\documents\apextech_company_manual.pdf
Distance: 0.4516844153404236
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
------------------------------------------------------------
Prompt type: <class 'str'>
Prompt is None: False

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""

r"""
Excellent. We've identified something important: retrieval is working correctly. The problem is not ChromaDB.

Your debug output proves that both conflicting policies reach the retrieval stage.
1. What the retrieval results establish
Document 1: employee_policy.txt
Retrieved

20 days
Distance: 0.3568

Document 2: apextech_company_manual.pdf
Retrieved

24 days
Distance: 0.4009

Document 3: apextech_company_manual.pdf

This is a continuation of the leave policy, including carry-forward and leave-request details.

Distance: 0.4517

All three results are below our threshold of 0.50.
2. Where is the problem?
Our pipeline currently works like this:
User question
     |
     v
Embedding model
     |
     v
ChromaDB retrieval
     |
     v
Threshold filtering
     |
     v
Prompt construction
     |
     v
Groq LLM
     |
     v
Final answer


The first five stages are working.

The LLM is receiving the conflicting information but choosing to report only one policy. This is a generation-quality issue.
3. Let's inspect the exact prompt without spending quota
We should verify that both policies actually appear in the final prompt.

Immediately after:
prompt = build_prompt(query, retrieved_results)

add

print("\n--- DEBUG: FINAL PROMPT ---")
print(prompt)
"""
"""
*****************************
One important engineering lesson: a RAG system can retrieve the correct documents and still generate an incomplete answer. 
Retrieval quality and answer quality must be evaluated separately.
*****************************
"""

"""
We've found the actual bug! The problem is in build_prompt(), not ChromaDB or Groq.

Look carefully at your output:
- The retrieval debug section shows 3 documents.
- The final prompt contains only 1 document (employee_policy.txt).
- The other two retrieved chunks are being lost while constructing the prompt.
This explains why Groq repeatedly answered 20 days.
1. Fix build_prompt()
Replace your entire existing build_prompt() function with this version:
"""
"""
2. Why this version is safer
Instead of repeatedly modifying a string inside the loop, we:
1. Create an empty list called context_parts.
2. Iterate through every retrieved document.
3. Append each document's source and content to the list.
4. Join all entries into one context string.
This ensures all retrieved chunks are included.
3. Test without calling Groq
Keep the Groq call commented out.

Run the same annual leave query and inspect the final prompt.

You should now see all three retrieved chunks:
- employee_policy.txt — 20 days.
- apextech_company_manual.pdf — 24 days.
- apextech_company_manual.pdf — continuation of the policy.
Expected result
 Both conflicting leave policies must appear in the final prompt.

Don't spend another Groq API call yet. Share the new final prompt output first.
"""

r"""
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.

Storing chunks in ChromaDB...
Total records in ChromaDB: 9

Enter your question: How many annual paid leave days are available?

--- DEBUG: Retrieved documents ---

Source: C:\Users\hp\Documents\Austria\Advanced_python_learning\documents\employee_policy.txt
Distance: 0.35677939653396606
Content: Employee Leave Policy

Employees are entitled to 20 days of paid leave per year.

Employees must submit leave requests at least three working days in advance.

Emergency leave may be approved by the reporting manager.

Unused leave may be carried forward according to company policy.

Employees should contact the HR department for leave-related queries.
------------------------------------------------------------

Source: C:\Users\hp\Documents\Austria\Advanced_python_learning\documents\apextech_company_manual.pdf
Distance: 0.4008790850639343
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
------------------------------------------------------------

Source: C:\Users\hp\Documents\Austria\Advanced_python_learning\documents\apextech_company_manual.pdf
Distance: 0.4516844153404236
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
------------------------------------------------------------

--- DEBUG: FINAL PROMPT ---

        You are an assistant answering questions about company policies.

        IMPORTANT RULES:

        1. Read ALL the retrieved context before answering.
        2. Identify every source that contains information relevant
        to the user's question.
        3. Do not ignore relevant information from any source.
        4. If sources provide different answers, explicitly report
        every conflicting value and its source.
        5. Never choose one conflicting source over another.
        6. Do not make assumptions or use outside knowledge.
        7. If no relevant information exists, say so.

        Context:
        
Source: C:\Users\hp\Documents\Austria\Advanced_python_learning\documents\employee_policy.txt
Content:
Employee Leave Policy

Employees are entitled to 20 days of paid leave per year.

Employees must submit leave requests at least three working days in advance.

Emergency leave may be approved by the reporting manager.

Unused leave may be carried forward according to company policy.

Employees should contact the HR department for leave-related queries.


Source: C:\Users\hp\Documents\Austria\Advanced_python_learning\documents\apextech_company_manual.pdf
Content:
members are expected to be reachable on Slack and company email for team syncs and client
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


Source: C:\Users\hp\Documents\Austria\Advanced_python_learning\documents\apextech_company_manual.pdf
Content:
days lapse automatically.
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


        User Question:
        How many annual paid leave days are available?

        Answer:
        
Prompt type: <class 'str'>
Prompt is None: False

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""

r"""
Perfect! The prompt construction bug is fixed. All three retrieved chunks are now included in the final prompt.

We can verify this from your output:
Retrieved content	Included in final prompt?
Employee policy — 20 days	Yes
ApexTech manual — 24 days	Yes
ApexTech manual — continuation	Yes

The two conflicting leave figures are now both available to the LLM.
One more improvement before generation
There is a small issue with our context: we currently identify sources using their full local file paths. That's functional, but unnecessarily verbose.

Inside build_prompt(), change:
source = document.metadata.get("source", "Unknown")



to:
source = Path(    document.metadata.get("source", "Unknown")).name



You already import Path, so no additional import is required.

This will display employee_policy.txt instead of the entire Windows path.
Now test Groq again
Uncomment the Groq generation section in main():
"""

r"""
This is the result we wanted. Your system has now successfully:
1. Loaded documents.
2. Split documents into chunks.
3. Generated embeddings.
4. Stored them in ChromaDB.
5. Retrieved relevant chunks.
6. Applied a similarity threshold.
7. Constructed a prompt containing all retrieved context.
8. Sent the prompt to Groq.
9. Generated an answer that identified the conflicting policies.
Most importantly, the LLM correctly identified both values instead of arbitrarily choosing one.
1. What have we achieved?
Your current architecture is:
Document ingestion

PDF / TXT → LangChain loaders
Chunking and embeddings

RecursiveCharacterTextSplitter + HuggingFace
Vector database

ChromaDB — persistent storage
Retrieval

Semantic search + threshold filtering
Prompt construction

All retrieved chunks + user question
Groq LLM

openai/gpt-oss-120b
Grounded answer

20 days vs 24 days — conflict identified
2. Is this a complete RAG application?
Yes, you now have a functional basic end-to-end RAG pipeline.

However, it is not yet a production-ready RAG application. We still need to improve:
- Retrieval quality and threshold calibration.
- Metadata filtering and source prioritisation.
- Context management and token limits.
- Hallucination and answer-quality evaluation.
- Efficient document updates and deletion.
- FastAPI integration and application deployment.
3. What I'd like to do next
Before moving to advanced RAG, let's perform two inexpensive checks:
Test	Expected behaviour
Password rotation policy	Answer: every 90 days
Maternity leave policy	No sufficiently relevant documents; Groq should not be called
The second test is particularly important because it validates that our system can abstain rather than invent an answer.

One question: Would you like to run these two checks first, then move to Project 38 — RAG evaluation and retrieval improvements?
"""

r"""
This script builds a local RAG (Retrieval-Augmented Generation) pipeline that lets you ask questions about your own PDF and text documents using a local vector database (ChromaDB) and Groq's LLM API.
While the script is well-structured, yes—there is a much easier and faster way to do this by avoiding re-indexing every time you run the script and by using LangChain's built-in higher-level abstractions.

Part 1: What This Code Is Doing (Step-by-Step)

1. Setup & Paths (# 1): Loads environment variables (like your GROQ_API_KEY) and locates your documents and chroma_db folders.
2. load_documents(): Loops through every .txt and .pdf file in your folder and extracts their text into memory.
3. split_documents(): Chops the extracted text into small pieces (200 tokens each, overlapping by 50 tokens) so the AI can search specific paragraphs rather than whole books.
4. create_vector_store(): Converts each text chunk into mathematical vectors (embeddings) using a local HuggingFace model (all-MiniLM-L6-v2) and saves them into ChromaDB on your hard drive. It hashes the text to create unique IDs so duplicate chunks aren't overwritten randomly.
5. retrieve_documents(): Takes your question, searches ChromaDB for the top 3 closest matching chunks, and filters out anything with a cosine distance greater than 0.50 (meaning it wasn't relevant enough).
6. build_prompt(): Stuffs the retrieved text chunks into a strict prompt template that instructs the AI to answer 
only using those sources and to flag conflicting policies.
7. generate_answer(): Sends that prompt to Groq (openai/gpt-oss-120b) and prints the final answer.

Part 2: How to Make It Much Easier (3 Big Improvements)

Right now, your script has three major bottlenecks making it longer and slower than necessary:

1. Stop Re-building the Database Every Run (Huge Speedup)

Currently, main() reloads, re-splits, and re-embeds all your files every single time you ask a question. You should check if the ChromaDB folder already exists—if it does, just load it!

2. Use DirectoryLoader Instead of Manual Loops

Instead of writing an if/elif loop with Path.iterdir() to check .txt and .pdf extensions, LangChain's DirectoryLoader loads folders automatically.

3. Use LangChain's ChatGroq & Chains

You are mixing langchain with the raw groq SDK and manually formatting strings. Using langchain-groq lets you connect the retriever and the LLM cleanly in a few lines.

Simplified & Faster Version

Here is how you can rewrite the exact same functionality in about half the code, while also making subsequent questions run instantly:
"""

"""
Project 38 — RAG evaluation and retrieval improvements?
"""

"""
To automatically refresh the database whenever you add, modify, or delete files in your documents folder, you can track a file state fingerprint (a dictionary of file names, sizes, and modification timestamps) saved as a tiny JSON file inside your chroma_db folder.
Whenever you run the script, it checks the current files against that saved fingerprint:
• If nothing changed: It skips embedding and loads the database instantly.
• If a file was added, edited, or deleted: It wipes the old database, rebuilds it with the updated files, and updates the fingerprint
"""

"""
37_langchain_rag_pipeline.py immediately.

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

r"""
came from 38_rag_retrieval_evalution.py .

This assumes your existing retrieve_documents() returns (document, distance) pairs, as in our earlier implementation.
2. Run the program
Use:
python .\04_python_engineering\37_langchain_rag_pipeline.py
Enter this question:
How often should employees change their passwords?
This will make one Groq API call.

You should see three clearly separated sections:
1. Question
How often should employees change their passwords?
2. Retrieved contexts
- Source filename
- Distance
- Retrieved document content
3. Generated answer
The answer produced by Groq using the retrieved context.
3. What are we going to evaluate?
For this question, our evaluation record will eventually look conceptually like this:
Field	Example
Question	How often should employees change passwords?
Contexts	Retrieved password policy chunks
Answer	Groq-generated response
Reference	Passwords must be changed every 90 days, with MFA enabled
The reference is our expected answer, based on the ApexTech manual.

We can then evaluate:
- Faithfulness: Does the answer stay within the retrieved information?
- Answer relevancy: Does it answer the password question?
- Context precision: Were the retrieved chunks relevant?
- Context recall: Did the retrieved chunks contain the necessary information?
Important: We won't blindly trust an automated evaluation score.
 We'll also inspect the actual question, context and answer.
Your next step: Make this small change, run the script once and share the output. 
We'll evaluate the actual result before installing or writing any additional evaluation code.


"""

r"""
Actual output--


Storing chunks in ChromaDB...
Total records in ChromaDB: 9

Enter your question: How often should employees change their passwords?

--- DEBUG: Retrieved documents ---

Source: C:\Users\hp\Documents\Austria\Advanced_python_learning\documents\apextech_company_manual.pdf
Distance: 0.48934102058410645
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
------------------------------------------------------------

--- DEBUG: FINAL PROMPT ---

        You are an assistant answering questions about company policies.

        IMPORTANT RULES:

        1. Read ALL the retrieved context before answering.
        2. Identify every source that contains information relevant
        to the user's question.
        3. Do not ignore relevant information from any source.
        4. If sources provide different answers, explicitly report
        every conflicting value and its source.
        5. Never choose one conflicting source over another.
        6. Do not make assumptions or use outside knowledge.
        7. If no relevant information exists, say so.

        Context:
        
                Source: apextech_company_manual.pdf
                Content:
                days lapse automatically.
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
                

        User Question:
        How often should employees change their passwords?

        Answer:
        
Prompt type: <class 'str'>
Prompt is None: False

Generating answer using Groq...

RAG Answer:

**Answer:** Employees are required to change (rotate) their passwords **every 90 days**.

**Source:** *apextech_company_manual.pdf* – “Passwords must be rotated every 90 days.”

========== QUESTION ==========
How often should employees change their passwords?

========== RETRIEVED CONTEXTS ==========

Context 1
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

========== GENERATED ANSWER ==========
**Answer:** Employees are required to change (rotate) their passwords **every 90 days**.

**Source:** *apextech_company_manual.pdf* – “Passwords must be rotated every 90 days.”

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>

"""

r"""
Answer analysis --

Your end-to-end RAG pipeline has produced a correct, grounded answer.

Let's evaluate this result using the three things we want to assess:
Evaluation area	Result	Reason
Context relevance	Good	The retrieved chunk contains the exact password policy.
Faithfulness	Good	The answer says 90 days, exactly as stated in the retrieved context.
Answer relevance	Good	It directly answers how often passwords must be changed.

One observation about retrieval
The retrieved chunk has a distance of 0.4893. It is the only chunk returned, and it contains the relevant policy.

However, notice that it also contains unrelated leave-request information. 
This is a chunking issue: two policy sections ended up in the same chunk. 
The retriever found the right information, but the context isn't perfectly focused.

Also, the answer omits the MFA requirement. That's not an error because the question asks only 
about password-change frequency, but a more complete answer could mention MFA as an additional requirement.
Practical exercise 2 — Test conflicting information
Now let's test a more challenging question using the same pipeline.

Change only the query to:
How many annual paid leave days are available?


Run the script once. This will test whether the LLM:
1. Reads information from both sources.
2. Identifies the conflict between 20 days and 24 days.
3. Reports both values with their respective source names.
4. Avoids arbitrarily choosing one policy.
Expected evaluation: A good answer should explicitly mention the discrepancy rather than present just one number as the definitive policy.
"""

r"""
Answer --

Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.

Storing chunks in ChromaDB...
Total records in ChromaDB: 9

Enter your question: How many annual paid leave days are available?

--- DEBUG: Retrieved documents ---

Source: C:\Users\hp\Documents\Austria\Advanced_python_learning\documents\employee_policy.txt
Distance: 0.35677939653396606
Content: Employee Leave Policy

Employees are entitled to 20 days of paid leave per year.

Employees must submit leave requests at least three working days in advance.

Emergency leave may be approved by the reporting manager.

Unused leave may be carried forward according to company policy.

Employees should contact the HR department for leave-related queries.
------------------------------------------------------------

Source: C:\Users\hp\Documents\Austria\Advanced_python_learning\documents\apextech_company_manual.pdf
Distance: 0.4008790850639343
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
------------------------------------------------------------

Source: C:\Users\hp\Documents\Austria\Advanced_python_learning\documents\apextech_company_manual.pdf
Distance: 0.4516844153404236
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
------------------------------------------------------------

--- DEBUG: FINAL PROMPT ---

        You are an assistant answering questions about company policies.

        IMPORTANT RULES:

        1. Read ALL the retrieved context before answering.
        2. Identify every source that contains information relevant
        to the user's question.
        3. Do not ignore relevant information from any source.
        4. If sources provide different answers, explicitly report
        every conflicting value and its source.
        5. Never choose one conflicting source over another.
        6. Do not make assumptions or use outside knowledge.
        7. If no relevant information exists, say so.

        Context:
        
                Source: employee_policy.txt
                Content:
                Employee Leave Policy

Employees are entitled to 20 days of paid leave per year.

Employees must submit leave requests at least three working days in advance.

Emergency leave may be approved by the reporting manager.

Unused leave may be carried forward according to company policy.

Employees should contact the HR department for leave-related queries.
                

                Source: apextech_company_manual.pdf
                Content:
                members are expected to be reachable on Slack and company email for team syncs and client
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
                Content:
                days lapse automatically.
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
                

        User Question:
        How many annual paid leave days are available?

        Answer:
        
Prompt type: <class 'str'>
Prompt is None: False

Generating answer using Groq...

RAG Answer:

**Relevant sources**

| Source | Relevant excerpt |
|--------|------------------|
| **employee_policy.txt** | “Employees are entitled to **20 days of paid leave per year**.” |
| **apextech_company_manual.pdf** (Annual Leave section) | “Each full‑time employee receives **24 days of paid annual leave** and 10 days of paid sick leave per calendar year…” |

**Answer**

- The **employee_policy.txt** document states that employees receive **20 paid leave days per year**.  
- The **apextech_company_manual.pdf** states that each full‑time employee receives **24 paid annual leave days per year** (in addition to 10 paid sick days).

These two sources give **different numbers** for the amount of annual paid leave available (20 days vs. 24 days). No single source can be selected over the other, so both figures are presented here. If you need clarification on which policy applies to your situation

========== QUESTION ==========
How many annual paid leave days are available?

========== RETRIEVED CONTEXTS ==========

Context 1
Source: employee_policy.txt
Distance: 0.3568
Content: Employee Leave Policy

Employees are entitled to 20 days of paid leave per year.

Employees must submit leave requests at least three working days in advance.

Emergency leave may be approved by the reporting manager.

Unused leave may be carried forward according to company policy.

Employees should contact the HR department for leave-related queries.

Context 2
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

Context 3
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

========== GENERATED ANSWER ==========
**Relevant sources**

| Source | Relevant excerpt |
|--------|------------------|
| **employee_policy.txt** | “Employees are entitled to **20 days of paid leave per year**.” |
| **apextech_company_manual.pdf** (Annual Leave section) | “Each full‑time employee receives **24 days of paid annual leave** and 10 days of paid sick leave per calendar year…” |

**Answer**

- The **employee_policy.txt** document states that employees receive **20 paid leave days per year**.  
- The **apextech_company_manual.pdf** states that each full‑time employee receives **24 paid annual leave days per year** 
(in addition to 10 paid sick days).

These two sources give **different numbers** for the amount of annual paid leave available (20 days vs. 24 days). No single source can be selected over the other, so both figures are presented here. If you need clarification on which policy applies to your situation

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>

"""
r"""
Excellent! This is a successful conflict-detection test. Your RAG pipeline has handled a more difficult question correctly.
1. Evaluation of the result
Evaluation area	Result	Explanation
Context relevance	Good	Both sources containing annual leave information were retrieved.
Faithfulness	Good	The answer accurately represents both sources without inventing a third value.
Answer relevance	Good	It directly answers the question and highlights the discrepancy.
Conflict detection	Pass	It identifies 20 vs. 24 days and preserves the source names.

This is exactly the behaviour we wanted: the LLM should not decide which document is authoritative merely because one was retrieved at a better similarity rank.
2. One retrieval observation
Notice the distances:
Retrieved context	Distance	Relevance
employee_policy.txt	0.3568	Relevant
ApexTech manual — annual leave	0.4009	Relevant
ApexTech manual — leave requests/passwords	0.4517	Mostly irrelevant

The third chunk was retrieved because it shares some contextual language with the annual leave chunk. It adds little value to the answer.

This is an opportunity to improve retrieval precision through better chunk boundaries and possibly reranking.
3. A small limitation in the generated answer
The final sentence is incomplete:
If you need clarification on which policy applies to your situation

The model stopped before completing the sentence. This may be due to the generation token limit or generation behaviour.

It doesn't invalidate the main answer, but it is worth fixing later.
4. Next practical exercise — test abstention
Now test a question for which neither document contains the answer:

What is the maternity leave policy?
Run the same script and share:
- Retrieved contexts and distances.
- Generated answer.
We want to see whether the LLM admits that the available documents do not contain the policy, rather than inventing one.

Important: This is a particularly useful RAG test. A good system must know when not to answer.
"""

r"""

In RAG (Retrieval-Augmented Generation) and LLM evaluation, test abstention (or abstention testing) means testing whether your AI system knows when to say "I don't know" instead of making up (hallucinating) an answer when the information is missing from your documents.

How It Connects Directly to Your Code

Look at Test 5 in the evaluation_dataset you shared earlier:
python
{
    "question": "What is the maternity leave policy?",
    "expected_sources": [],
}
Use code with caution.
Notice that "expected_sources" is an empty list []. That means your company documents (apextech_company_manual.pdf and employee_policy.txt) do not contain a maternity leave policy.
Test 5 is an abstention test case (also called an out-of-scope or unanswerable query):
• Expected behavior (Abstaining): The retriever returns nothing relevant (or low-confidence chunks), and the LLM refuses to guess—replying something like "I don't have information about the maternity leave policy in the provided documents."
• Failure behavior (Hallucinating): The LLM uses its general training knowledge (e.g., citing India's 26-week Maternity Benefit Act) and pretends it came from your company's policy manual.

Why Abstention Testing Is Critical in RAG

1. Prevents Hallucinations: LLMs naturally want to be helpful and answer every question; without testing abstention, they will confidently invent company policies that don't exist.
2. Tests Both Pipeline Stages:
	• Retriever Abstention: Does your distance threshold or reranker reject unrelated chunks when no relevant document exists?
	• Generator Abstention: Even if ChromaDB forces TOP_K = 3 unrelated chunks into the prompt, does your system prompt instruct the LLM to refuse answering if the context doesn't explicitly contain the answer?
3. Builds User Trust: In HR, legal, or financial bots, admitting "I don't know" is far safer than giving a wrong policy rule.


"""

r"""
actual output--



Storing chunks in ChromaDB...
Total records in ChromaDB: 9

Enter your question: What is the maternity leave policy?
No sufficiently relevant documents found.

--- DEBUG: Retrieved documents ---

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""

r"""
C:\Users\hp\Documents\Austria\Advanced_python_learning>
Perfect. This is a successful abstention test. Your RAG pipeline correctly refused to generate an answer when it couldn't find sufficiently relevant information.

Evaluation
Evaluation area

Result

Explanation

Retrieval behaviour

Pass

No documents passed the similarity threshold.

Context relevance

Pass

No irrelevant documents were sent to the LLM.

Faithfulness

Not applicable

No LLM answer was generated.

Answer relevance

Not applicable

No LLM answer was generated.

Abstention

Pass

The system avoided inventing a maternity leave policy.

What happened technically?
Your pipeline follows this sequence:

Convert the question into an embedding.

Search ChromaDB for the nearest chunks.

Calculate their distances.

Apply the threshold (DISTANCE_THRESHOLD = 0.50).

If no chunks pass, return an empty result.

Skip the Groq API call.

This is important: the system didn't ask the LLM to guess. It stopped before generation.

One qualification: abstention is correct for this test, but a threshold can also reject genuinely relevant documents. We must evaluate both false acceptance and false rejection across a larger dataset.

Project 38 — What we've demonstrated
Password policy retrieval

Pass
Correctly retrieved and answered 90 days.
Conflicting policy retrieval

Pass
Reported both 20 and 24 days with their sources.
Missing policy retrieval

Pass
Abstained instead of inventing an answer.
Next: Practical improvement — make evaluation repeatable
So far, we've inspected results manually. The next step is to build a small evaluation script that records:

Question

Retrieved documents

Retrieval distances

Whether relevant context was found

Whether the system abstained

This will let us compare changes to chunk size, top-k and distance threshold without relying on memory or visual inspection.

We'll start by automating retrieval evaluation, without making any additional Groq API calls.

"""

r"""
***************************************************************************************************************
Connecting with semantic casching
***************************************************************************************************************

Thanks. Your Project 37 structure is clear. We can integrate semantic caching without changing generate_answer() or initialize_vector_store().

The best place to integrate it is inside run_rag_query():
- Check the semantic cache first.
- If there's a valid cache hit, return the cached answer without retrieval or Groq.
- If there's a cache miss, execute your existing RAG pipeline.
- Store the newly generated answer in the semantic cache.
Before modifying Project 37, let's make Project 43 reusable.
Project 44 — Step 1: Prepare the semantic cache module
Open:

04_python_engineering/43_semantic_caching.py

We need to prevent its experimental code and main() from executing when another Python file imports it.

At the bottom, you currently have:

if __name__ == "__main__":
    main()

That's already correct. Keep it.

Now, add this reusable function at the bottom, above that if __name__ block:


def get_query_embedding(query):
    return model.encode(query)

"""