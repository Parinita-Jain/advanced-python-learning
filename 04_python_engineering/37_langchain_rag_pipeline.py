
from pathlib import Path
import hashlib

from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma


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


# 5. Retrieve documents based on user query

def retrieve_documents(vector_store, query):

    results = vector_store.similarity_search_with_score(
        query,
        k=3
    )

    DISTANCE_THRESHOLD = 0.50

    results = [
        (document, distance)
        for document, distance in results
        if distance <= DISTANCE_THRESHOLD
    ]

    print("\nRetrieved documents:\n")

    if not results:
        print("No documents found.")
        return

    if not results:
        print("No sufficiently relevant documents found.")
        return

    for document, distance in results:

        print("Source:", document.metadata.get("source"))
        print("Page:", document.metadata.get("page", "N/A"))
        print("Distance:", distance)
        print("Text:")
        print(document.page_content)
        print("-" * 60)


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

    retrieve_documents(vector_store, query)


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