
import chromadb
from sentence_transformers import SentenceTransformer


CHROMA_FOLDER = "./chroma_db"
COLLECTION_NAME = "company_policy_chunks"

def main():

    print("Loading embedding model...")

    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    client = chromadb.PersistentClient(
        path=CHROMA_FOLDER
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    #query = "How many annual paid leave days are available?"
    query = "What is the maternity leave policy?"

    print("\nUser query:", query)

    # Convert query into an embedding
    query_embedding = model.encode([query])

    DISTANCE_THRESHOLD = 0.50

    '''
    # Search ChromaDB
    results = collection.query(
        query_embeddings=query_embedding.tolist(),
        n_results=3,
        where={
                "source": "apextech_company_manual.pdf"
            }
    )

    print("\nRetrieved documents:\n")

    for i in range(len(results["ids"][0])):

        print("Document ID:", results["ids"][0][i])
        print("Source:", results["metadatas"][0][i]["source"])
        print("Page:", results["metadatas"][0][i].get("page"))
        print("Chunk ID:", results["metadatas"][0][i]["chunk_id"])
        print("Distance:", results["distances"][0][i])
        print("Text:")
        print(results["documents"][0][i])
        print("-" * 60)
    
    '''

    results = collection.query(
        query_embeddings=query_embedding.tolist(),
        n_results=3,
        where={
            "source": "apextech_company_manual.pdf"
        }
    )

    print("\nRetrieved relevant documents:\n")

    found_relevant_document = False

    for i in range(len(results["ids"][0])):

        distance = results["distances"][0][i]

        if distance <= DISTANCE_THRESHOLD:

            found_relevant_document = True

            print("Document ID:", results["ids"][0][i])
            print("Source:", results["metadatas"][0][i]["source"])
            print("Page:", results["metadatas"][0][i].get("page"))
            print("Distance:", distance)
            print("Text:")
            print(results["documents"][0][i])
            print("-" * 60)

    if not found_relevant_document:
        print("No sufficiently relevant documents found.")

if __name__ == "__main__":
    main()

r"""
Step 2: Run it
python .\04_python_engineering\36_query_policy_documents.py
Step 3: What we are testing
Your documents contain different leave policies:
- employee_policy.txt: 20 paid annual leave days.
- apextech_company_manual.pdf: 24 paid annual leave days.
We want to see whether semantic retrieval finds the relevant chunks from both documents.

Don't change the query or code yet. Run it and share the complete output.

Then we'll examine:
1. Which document ranked first?
2. Did ChromaDB retrieve both conflicting policies?
3. Why retrieval ranking does not automatically establish which policy is authoritative?
This is an important practical RAG engineering lesson.
"""

r"""

User query: How many annual paid leave days are available?

Retrieved documents:

Document ID: chunk_7
Source: employee_policy.txt
Page: None
Chunk ID: 0
Distance: 0.3567793369293213
Text:
Employee Leave Policy

Employees are entitled to 20 days of paid leave per year.

Employees must submit leave requests at least three working days in advance.

Emergency leave may be approved by the reporting manager.

Unused leave may be carried forward according to company policy.

Employees should contact the HR department for leave-related queries.
------------------------------------------------------------
Document ID: chunk_1
Source: apextech_company_manual.pdf
Page: 1
Chunk ID: 1
Distance: 0.3746829032897949
Text:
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
------------------------------------------------------------
Document ID: chunk_2
Source: apextech_company_manual.pdf
Page: 1
Chunk ID: 2
Distance: 0.45793837308883667
Text:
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
Your semantic search is working, and this output demonstrates an important RAG problem: retrieval relevance and answer correctness are not the same thing.

Let's examine it.
1. Understanding your results
Correct retrieval
 employee_policy.txt ranked first.
Rank	Source	Retrieved content	Distance
1	employee_policy.txt	20 paid leave days	0.357
2	apextech_company_manual.pdf	24 paid leave days	0.375
3	apextech_company_manual.pdf	Leave request rules and password security	0.458

Lower distance means greater similarity.

Notice that the first two distances are quite close. ChromaDB considers both documents relevant to the question.
2. Why did the third chunk appear?
The third chunk contains leave-request rules, but also password security information.

It is less relevant to the actual question, but still appears because we requested:
n_results=3



ChromaDB returns the three nearest results. It does not guarantee that all three are sufficiently relevant.

This reinforces why we discussed top-k and similarity thresholds earlier.
3. The important problem: conflicting information
Your two documents say:
Source 1: employee_policy.txt
20 days
Paid annual leave per year.


Source 2: apextech_company_manual.pdf
24 days
Paid annual leave per calendar year, plus 10 sick leave days.


Which one should the LLM answer?

It cannot decide merely from similarity scores.

The vector database ranks documents based on semantic relevance, not:
- Document authority.
- Effective date.
- Version number.
- Whether a document supersedes another.
- Whether a policy is current.
The ApexTech manual has an effective date of January 1, 2026 and version 2.1, but we haven't established the status or effective date of employee_policy.txt.

A proper RAG system should preserve this distinction rather than inventing a definitive answer.
4. What we should improve
We'll eventually introduce source-aware retrieval using metadata such as:
Metadata	Purpose
source	Original filename
page	PDF page
chunk_id	Chunk identification
effective_date	Policy validity
version	Document version
document_type	Handbook, policy, procedure, etc.

This will help us implement document prioritisation and conflict handling.

Exercise 13 — Metadata filtering
Before introducing more complex logic, let's understand how to restrict retrieval to a particular source.

Suppose HR tells us that apextech_company_manual.pdf is the authoritative document.

We can filter the search using:

results = collection.query(
    query_embeddings=query_embedding.tolist(),
    n_results=3,
    where={
        "source": "apextech_company_manual.pdf"
    }
)

This tells ChromaDB to search only records whose metadata has that source filename.

Your task: In your existing query script, add this where filter and run the same question again.

Expected behaviour:
- employee_policy.txt should no longer appear.
- Results should come only from apextech_company_manual.pdf.
Share your output. Then we'll move towards combining metadata filtering, relevance thresholds and LLM answer generation.
"""

r"""

User query: How many annual paid leave days are available?

Retrieved documents:

Document ID: chunk_1
Source: apextech_company_manual.pdf
Page: 1
Chunk ID: 1
Distance: 0.3746829032897949
Text:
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
------------------------------------------------------------
Document ID: chunk_2
Source: apextech_company_manual.pdf
Page: 1
Chunk ID: 2
Distance: 0.45793837308883667
Text:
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
Document ID: chunk_0
Source: apextech_company_manual.pdf
Page: 1
Chunk ID: 0
Distance: 0.7589690685272217
Text:
ApexTech Solutions
Employee Handbook & IT Security Policy
Document ID: ATX-HR-IT-2026  |  Effective Date: January 1, 2026  |  Version 2.1
Welcome to ApexTech Solutions. This handbook outlines core workplace standards, leave
entitlements, information security rules, and operational procedures applicable to all full-time and
contract team members. Please review each numbered section carefully and reach out to Human
Resources or IT Support if you need clarification.

1. Working Hours
Standard office hours are Monday through Friday, 9:30 AM to 6:30 PM IST, including a 45-minute
lunch break. Core collaboration hours run from 11:00 AM to 4:00 PM IST, during which all team
members are expected to be reachable on Slack and company email for team syncs and client
calls.
------------------------------------------------------------
(advanced-python-learning) PS C:\Users\sagar\Documents\advanced-python-learning> 
"""

r"""
Perfect. Your metadata filter is working exactly as expected.
1. What changed?
Previously, the search returned documents from both sources:
- employee_policy.txt
- apextech_company_manual.pdf
Now, because you added:
where={    "source": "apextech_company_manual.pdf"}



ChromaDB searched only within the ApexTech manual.

Notice that all three results have the same source, but their relevance differs:
Rank	Chunk	Distance	Relevance
1	1	0.375	Highly relevant
2	2	0.458	Partially relevant
3	0	0.759	Less relevant

This demonstrates an important distinction:
- Metadata filtering determines which records are eligible for retrieval.
- Semantic search ranks eligible records by relevance.
Metadata filtering does not guarantee that every returned record is relevant.
Exercise 14 — Combine metadata filtering with a distance threshold
Let's now add a relevance threshold.

In your query script, define:

DISTANCE_THRESHOLD = 0.50
"""

"""
Expected result for your current query:
- Chunk 1: accepted (0.375).
- Chunk 2: accepted (0.458).
- Chunk 0: rejected (0.759).
The threshold of 0.50 is illustrative, not a universal value. We will eventually learn how to calibrate it.
Knowledge check
Suppose you set the threshold to 0.30, and all retrieved documents have distances above 0.30.

What should your RAG application do?

A. Select the document with the lowest distance anyway.

B. Generate an answer using all retrieved documents.

C. Abstain from answering because no document met the relevance threshold.
"""
"""
Exactly. If no retrieved document meets the relevance threshold, the system should abstain rather than generate an unsupported answer.

This is called retrieval-based abstention. It helps reduce hallucinations.

One important distinction: a threshold is not a guarantee that an answer is correct. Even a relevant-looking document can be outdated, incomplete or contradictory.
Next: Project 36 — Exercise 15: Test different queries
Before connecting an LLM, let's test retrieval with different questions.

In your existing script, change only the query variable and test these questions individually:
Query	Expected relevant information
How many annual paid leave days are available?	24 days in ApexTech manual
How many sick leave days are provided?	10 days
How often must passwords be changed?	Every 90 days
How many days can employees work remotely?	Up to 2 days per week
What is the maternity leave policy?	No supporting information

Keep:
- n_results=3
- Source filter: apextech_company_manual.pdf
- Distance threshold: 0.50
For each query, observe which chunks are accepted or rejected. The maternity leave query is particularly important: the system should ideally abstain.

Send me the results for the maternity leave query first. We'll examine whether the threshold behaves as expected before moving to LLM-based answer generation.

"""

r"""
Query: What is the maternity leave policy?

Result: No sufficiently relevant documents found.

This means:
1. The query was converted into an embedding.
2. ChromaDB searched the ApexTech manual.
3. It returned the nearest matching chunks.
4. None met the distance threshold of 0.50.
5. Your application abstained instead of presenting unrelated information as an answer.
One important observation
The Hugging Face warning is harmless. Your model loaded and the search completed successfully.
What we have completed in Project 36
Capability	Status
Document ingestion	Done
Chunking with overlap	Done
Embedding generation	Done
Persistent ChromaDB storage	Done
Semantic search	Done
Distance metrics	Done
Metadata filtering	Done
Threshold-based retrieval	Done
Abstention	Done
"""

"""
Next: Project 37 — RAG with an LLM
Now we move from retrieving documents to generating answers.

Our next pipeline will be:
User question
Embedding and retrieval
Relevant document chunks
Prompt construction
LLM (Groq)
Grounded answer
We'll use your existing Groq setup and openai/gpt-oss-120b model.

The first exercise will focus on one fundamental concept: how retrieved document chunks 
are inserted into an LLM prompt to generate an answer grounded in the source documents.

"""

"""
But before that, I recommend that we now learn the LangChain approach before moving to LLM answer generation.

You've already implemented ingestion, chunking, embeddings, storage and retrieval using individual libraries. Now we'll implement the same pipeline using LangChain components.

This is valuable because LangChain is widely used in practical RAG applications, and you should understand both approaches:
- Manual approach: You control each step using pypdf, tiktoken, sentence-transformers and chromadb.
- LangChain approach: You use ready-made components that simplify the same workflow.
My recommendation is to use your proposed code, with a few small improvements.
1. Install dependencies
Since you're using uv, use this instead of pip install:

uv add langchain-community langchain-text-splitters langchain-huggingface langchain-chroma pypdf tiktoken
"""

r"""
You already have pypdf and tiktoken, so uv will handle the dependencies.
2. Create one integrated LangChain script
Create:

04_python_engineering/37_langchain_rag_pipeline.py

We'll keep ingestion and retrieval in the same file initially. This is the easiest way to understand the complete flow without creating too many files.

"""