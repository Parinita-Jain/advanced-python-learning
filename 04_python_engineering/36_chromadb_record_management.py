
import chromadb
from sentence_transformers import SentenceTransformer


def main():
    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    client = chromadb.PersistentClient(
        path="./chroma_db"
    )

    collection = client.get_or_create_collection(
        name="employee_policies_cosine",
        metadata={"hnsw:space": "cosine"}
    )

    # New policy document
    document = "Employees are entitled to 20 days of paid annual leave."

    embedding = model.encode([document]).tolist()

    collection.add(
        ids=["doc4"],
        documents=[document],
        embeddings=embedding,
        metadatas=[{"category": "leave"}]
    )

    print("Total records:", collection.count())

    result = collection.get(
        ids=["doc4"],
        include=["documents", "metadatas"]
    )

    print("\nNewly added document:")
    print("ID:", result["ids"][0])
    print("Document:", result["documents"][0])
    print("Metadata:", result["metadatas"][0])

    updated_document = "Employees are entitled to 24 days of paid annual leave."

    updated_embedding = model.encode(
        [updated_document]
    ).tolist()

    collection.update(
        ids=["doc4"],
        documents=[updated_document],
        embeddings=updated_embedding,
        metadatas=[{"category": "leave"}]
    )

    print("\nNewly added document:")
    print("ID:", result["ids"][0])
    print("Document:", result["documents"][0])
    print("Metadata:", result["metadatas"][0])

    new_document = "Employees receive 10 sick leave days annually."

    new_embedding = model.encode(
        [new_document]
    ).tolist()

    collection.upsert(
        ids=["doc5"],
        documents=[new_document],
        embeddings=new_embedding,
        metadatas=[{"category": "leave"}]
    )

    print("Total records after upsert:", collection.count())

    collection.delete(
        ids=["doc5"]
    )

    print("Total records after deletion:", collection.count())

    #Also verify that the document no longer exists:

    result = collection.get(
        ids=["doc5"]
    )

    print("Remaining records for doc5:", result["ids"])


if __name__ == "__main__":
    main()

r"""
Run:
python .\04_python_engineering\36_chromadb_record_management.py
Expected result:
Total records: 4

Newly added document:
ID: doc4
Document: Employees are entitled to 20 days of paid annual leave.
Metadata: {'category': 'leave'}
Important: This exercise uses the existing cosine collection. If you run the script a second time, add() will raise an error because doc4 already exists. That's intentional for now; we'll learn how to handle existing records with upsert().
Knowledge check
Suppose the company changes its annual leave policy from 20 days to 24 days.

Which ChromaDB method would you normally use to modify the existing doc4 record without creating a duplicate?

A. add()

B. update()

C. query()

D. delete()

Run the exercise and tell me your output and answer.
"""

"""
Total records: 4

Newly added document:
ID: doc4
Document: Employees are entitled to 20 days of paid annual leave.
Metadata: {'category': 'leave'}
"""
"""
Correct — B
Exactly. update() modifies an existing record without creating a duplicate.

For example, to change the annual leave policy from 20 to 24 days:
updated_document = "Employees are entitled to 24 days of paid annual leave."

updated_embedding = model.encode(
    [updated_document]
).tolist()

collection.update(
    ids=["doc4"],
    documents=[updated_document],
    embeddings=updated_embedding,
    metadatas=[{"category": "leave"}]
)
"""
"""
Notice something important: we regenerate the embedding whenever the document text changes.

Otherwise, ChromaDB could retain an embedding representing the old 20-day policy while storing the new 24-day text. That would produce incorrect semantic retrieval.
Exercise 11.2 — Update the record
Add the update code above immediately after your collection.add() operation.

Then retrieve the record again:

result = collection.get(
    ids=["doc4"],
    include=["documents", "metadatas"]
)

print("Updated document:", result["documents"][0])
"""

"""
Exactly right!
- update() — modifies an existing record. If the ID doesn't exist, it does not insert it.
- upsert() — updates an existing record or inserts it if the ID doesn't exist.
1. Your output is correct
You have successfully updated doc4:
Total records: 4

Document: Employees are entitled to 24 days of paid annual leave.
Metadata: {'category': 'leave'}


The record count remains 4, confirming that you updated the existing record rather than creating another one.

The repeated output for doc4 simply means your script is printing the same record twice. You can remove one of the duplicate print sections.
2. Exercise 11.3 — Understand upsert()
Let's test upsert().

Add this code after your existing update operation:
"""
"""
3. One important distinction
Method	ID exists	ID doesn't exist
add()	Error	Insert
update()	Update	No insertion
upsert()	Update	Insert

Your next task: Run the experiment twice and confirm that the record count remains 5.

Then we'll cover deleting records and finish Project 36 by integrating the actual policy-document chunks into ChromaDB.

"""

r"""
Your experiment confirms that upsert() works correctly.
Run	Operation	Total records
First	Inserts doc5	5
Second	Updates existing doc5	5

This demonstrates why upsert() is useful when synchronising documents from external sources. You can run the ingestion process repeatedly without accidentally creating duplicate IDs.
Exercise 11.4 — Delete a document
Now let's learn how to remove obsolete documents.

Suppose the company discontinues its sick leave policy document (doc5).

Add this code:
"""

r"""

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python .\04_python_engineering\36_chromadb_record_management.py
Loading weights: 100%|█████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 1693.02it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Total records: 5

Newly added document:
ID: doc4
Document: Employees are entitled to 24 days of paid annual leave.
Metadata: {'category': 'leave'}

Newly added document:
ID: doc4
Document: Employees are entitled to 24 days of paid annual leave.
Metadata: {'category': 'leave'}
Total records after upsert: 5

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python .\04_python_engineering\36_chromadb_record_management.py
Loading weights: 100%|█████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 1959.73it/s]
Total records: 5

Newly added document:
ID: doc4
Document: Employees are entitled to 24 days of paid annual leave.
Metadata: {'category': 'leave'}

Newly added document:
ID: doc4
Document: Employees are entitled to 24 days of paid annual leave.
Metadata: {'category': 'leave'}
Total records after upsert: 5
Total records after deletion: 4
Remaining records for doc5: []

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>

"""

"""
Which method would you use to delete all documents belonging to the leave category?

A. collection.delete(ids=["leave"])

B. collection.delete(where={"category": "leave"})

C. collection.update(where={"category": "leave"})

D. collection.get(where={"category": "leave"})

Try this one before answering.
"""
"""
Exactly! ChromaDB supports deleting records using metadata filters.
collection.delete(    where={"category": "leave"})
This deletes all records whose category is leave, not just one particular ID.

In our collection, that would delete:
- doc4 — Annual leave policy
- doc5 — Sick leave policy, if it still exists
You can also combine conditions using $and and $or, just as we did with metadata filtering during retrieval.
Project 36 — Exercise 12: Integrate actual policy documents
This is our final major exercise. Instead of storing three manually written sample documents, we'll store the actual chunks produced in Project 34.

Our pipeline will be:
PDF / TXT policy documents
Document ingestion (Project 33)
Paragraph chunking (Project 34)
Sentence Transformer embeddings (Project 35)
ChromaDB storage (Project 36)
Our completed retrieval foundation
We'll use the existing files:
- documents/employee_policy.txt
- documents/company_manual.pdf
- documents/apextech_company_manual.pdf
One important consideration: These documents contain different annual leave policies. We will preserve their original sources and metadata rather than merging or silently reconciling conflicting information.
First, one small task
Before building the integration, please confirm:

Did you successfully run the deletion experiment, and did it return the expected remaining record count?

I want to make sure our record-management exercises are complete before we build the final integrated ChromaDB pipeline.
"""

r"""
Excellent! Record management is complete.
Project 36 — Exercises 1–11 completed
Your results confirm:
- add() — inserts new records.
- update() — modifies existing records.
- upsert() — inserts or updates.
- delete() — removes records by ID or metadata filter.
- get() — retrieves stored records.
Final exercise — Integrate actual policy documents into ChromaDB
Now we'll build a proper ingestion pipeline using your existing Project 33, 34 and 35 work.
Our plan
Stage	Existing project	What we'll reuse
Ingestion	33	PDF and TXT extraction
Chunking	34	Paragraph chunking with overlap
Embeddings	35	MiniLM-L6-v2
Storage	36	Persistent ChromaDB

We'll create a new file rather than modifying your earlier exercises:

04_python_engineering/36_policy_ingestion_to_chroma.py
Before writing the code
I want to preserve the exact chunking implementation you already developed, including its metadata and overlap behaviour. Rather than accidentally introducing a different implementation, let's inspect your existing file.

Please open:

04_python_engineering/34_paragraph_chunking_overlap.py

Copy its complete contents here.

I'll use that implementation to build the final integration, retaining source filenames, page numbers, chunk IDs and metadata. We'll also handle the conflicting leave policies by keeping each document's source identifiable.


"""

"""
Perfect. I've reviewed your 34_paragraph_chunking_overlap.py implementation. We'll reuse its logic rather than rewriting the chunking process.

Your implementation preserves:
- Original source filename.
- File type (PDF/TXT).
- PDF page number.
- Chunk ID.
- Paragraph-aware chunking with 50-token overlap.
One technical limitation to remember: oversized paragraphs are split into 200-token pieces without overlap. We'll retain this behaviour for now rather than changing your completed exercise.
Project 36 — Final integration
Create a new file:

04_python_engineering/36_policy_ingestion_to_chroma.py

We'll implement the complete pipeline:
1
Read PDF and TXT files

2
Split documents into chunks

3
Generate embeddings using MiniLM

4
Store chunks, embeddings and metadata in ChromaDB

5
Verify stored records


Step 1 — Complete code in 36_policy_ingestion_to_chroma.py

"""