
r"""
import chromadb


def main():

    # Create an in-memory ChromaDB client
    client = chromadb.Client()

    # Create a collection
    collection = client.create_collection(
        name="employee_policies"
    )

    # Add sample documents
    collection.add(
        ids=["doc1", "doc2", "doc3"],

        documents=[
            "Employees can work from home two days a week.",
            "Employees must change their passwords every 90 days.",
            "The company provides medical insurance to employees."
        ],

        metadatas=[
            {"category": "remote_work"},
            {"category": "security"},
            {"category": "benefits"}
        ]
    )

    # Display number of stored records
    print("Total records:", collection.count())

    # Retrieve all stored records
    results = collection.get()

    print("\nStored documents:")
    for document in results["documents"]:
        print("-", document)


if __name__ == "__main__":
    main()
"""
r"""
python .\04_python_engineering\36_chromadb_basics.py

Expected output (format may vary):
Total records: 3

Stored documents:
- Employees can work from home two days a week.
- Employees must change their passwords every 90 days.
- The company provides medical insurance to employees.


Important: We're using an in-memory client for this first experiment. The data is temporary and will disappear when the program ends. We'll implement persistent storage in the next exercise.

Your task
1. Install ChromaDB.
2. Create the Python file.
3. Run the script.
4. Share your output.
Once this works, we'll examine collections, IDs, documents and metadata individually, then connect ChromaDB to the embedding model from Project 35.
"""
r"""
just the document is getting stored in chromadb here right and no embeddings?

Actually, ChromaDB IS automatically generating and storing 384-dimensional embeddings behind the scenes in this code!
Even though you didn't pass an embeddings=[...] argument to collection.add(), ChromaDB comes with a built-in default embedding model (all-MiniLM-L6-v2 via ONNX) that runs automatically whenever you pass documents=[...].

What Happens Automatically Inside collection.add()

1. You pass raw text (documents=[...]):
You give ChromaDB your 3 sentences, their ids, and their metadatas.
2. ChromaDB runs its built-in embedding model:
Behind the scenes, ChromaDB feeds your 3 sentences through all-MiniLM-L6-v2 and generates three 384-number embedding vectors.
3. ChromaDB stores everything together:
In the database, each record now holds 4 pieces of data:
	• id ("doc1")
	• document ("Employees can work from home...")
	• metadata ({"category": "remote_work"})
	• embedding ([0.012, -0.045, ...], 384 floats)

Why You Didn't See the Embeddings in collection.get()

By default, collection.get() hides the embeddings field in its output so your terminal doesn't get flooded with 384 floating-point numbers per record.
If you want to prove to yourself that they are really stored in there, pass include=["documents", "embeddings"]:
python

results = collection.get(include=["documents", "embeddings"])
print("Embedding length for doc1:", len(results["embeddings"][0]))  # Prints: 384
print("First 5 numbers:", results["embeddings"][0][:5])

(Note: That's also why the very first time you run this script, ChromaDB might pause for a few seconds to download the ~80 MB default ONNX embedding model!)

"""
"""
Yes—each item in your collection is stored as an individual record linking its id, 
document, metadata, and embedding together by list position.
Think of a ChromaDB collection like a 4-column spreadsheet where each index (0, 1, 2) 
forms one complete row:

Index	ids (Required)	documents (Optional)	metadatas (Optional)	embeddings (Auto-generated or Manual)
0	"doc1"	"Employees can work from home two days a week."	{"category": "remote_work"}	[0.012, -0.045, ...] (384 floats)
1	"doc2"	"Employees must change their passwords every 90 days."	{"category": "security"}	[0.088, 0.019, ...] (384 floats)
2	"doc3"	"The company provides medical insurance to employees."	{"category": "benefits"}	[-0.031, 0.074, ...] (384 floats)


Key Rules to Remember About collection.add()

1. Matching by Position (1-to-1 Alignment):
	• Item 0 in ids, item 0 in documents, and item 0 in metadatas all belong to Record #1 ("doc1").
	• Because they match by index, all lists you pass into collection.add() must have the exact same length (e.g., 3 IDs, 3 documents, 3 metadatas)—otherwise ChromaDB will raise an error.
2. What is Required vs. Optional:
	• ids (Required): Every single chunk/document must have a unique string ID (like "doc1" or "manual_p1_chunk0"). If you add a duplicate ID, ChromaDB skips it or warns you.
	• documents & embeddings: You must provide at least one of these. If you pass documents, ChromaDB auto-generates embeddings. If you generate your own embeddings first, you can pass both documents and embeddings together.
	• metadatas (Optional): Not strictly required, but almost always included in RAG so you can filter searches (e.g., where={"category": "security"}) and cite page numbers/sources.
	• uris (Rare/Optional): ChromaDB also supports a uris parameter for multimodal files (like image paths), though for text RAG you will only ever use ids, documents, metadatas, and embeddings.

"""
r"""
Actual output-

C:\Users\hp\.cache\chroma\onnx_models\all-MiniLM-L6-v2\onnx.tar.gz: 100%|█████████████████████████████████████████████████████████████| 79.3M/79.3M [10:21<00:00, 134kiB/s]
Total records: 3

Stored documents:
- Employees can work from home two days a week.
- Employees must change their passwords every 90 days.
- The company provides medical insurance to employees.

"""
r"""
Your output confirms that:
- ChromaDB installed successfully.
- The ONNX model (all-MiniLM-L6-v2) was downloaded automatically.
- A collection named employee_policies was created.
- Three documents were stored successfully.
- ChromaDB retrieved all three documents.
1. An important observation
You might have noticed this path in your output:
C:\Users\hp\.cache\chroma\onnx_models\all-MiniLM-L6-v2\
ChromaDB automatically downloaded an embedding model.

This is important because ChromaDB can generate embeddings automatically when you add documents without explicitly supplying embeddings, provided its default embedding function is available.

So, in our first experiment, we did not explicitly call:
model.encode(sentences)
ChromaDB handled the embedding generation internally.

We'll explore this behaviour shortly and compare it with explicitly supplying embeddings from our Project 35 model.
2. Understand what we stored
Your collection contains three records:
ID	Document	Metadata category
doc1	Remote work policy	remote_work
doc2	Password policy	security
doc3	Medical insurance	benefits
Each record has:
- A unique ID.
- Document text.
- Metadata.
- An internally generated embedding.
3. One important distinction
You used:
client = chromadb.Client()
This creates an in-memory database.

For now, the records exist only while the Python process is running. They won't survive restarting the program.

We'll address persistence shortly.
4. Knowledge check
Suppose you add 1,000 document chunks to a ChromaDB collection.

Why is it useful to store metadata such as source, page and chunk_id alongside each document?

Explain in your own words. After that, we'll explore ChromaDB collections and metadata filtering.
"""
"""
Metadata helps us trace a retrieved answer back to its original source.

For example, suppose ChromaDB retrieves this chunk:
Employees must change their passwords every 90 days.

Its metadata might contain:
{
    "source": "apextech_company_manual.pdf",
    "page": 1,
    "chunk_id": 2
}
"""

"""
Now we know:
- Source: Which document contains the information.
- Page: Where to find it in the original document.
- Chunk ID: Which extracted section was retrieved.
This is particularly useful when building RAG applications because the LLM can provide answers with document references rather than simply generating an unsupported response.

One additional point: metadata can also help us filter searches. For example, we could search only documents belonging to the security category.
Correct understanding
Next exercise: Collections and metadata filtering
We'll modify your existing script to:
1. Display document IDs and metadata.
2. Retrieve only documents belonging to the security category.
3. Understand how ChromaDB filters records.
Let's proceed one step at a time.
"""

"""

Let's continue with Project 36 — Exercise 2: Collections and Metadata Filtering.
1. Understand the collection
In ChromaDB, a collection is similar to a table in a relational database.

For example:
- MySQL → Database → Table → Rows
- ChromaDB → Client → Collection → Records
Our collection is named employee_policies.

Each record has an ID, document, embedding and metadata.
2. Modify your existing Python file
Open:

04_python_engineering/36_chromadb_basics.py

Replace the existing code with this:
"""
r"""
import chromadb


def main():

    client = chromadb.Client()

    collection = client.create_collection(
        name="employee_policies"
    )

    collection.add(
        ids=["doc1", "doc2", "doc3"],

        documents=[
            "Employees can work from home two days a week.",
            "Employees must change their passwords every 90 days.",
            "The company provides medical insurance to employees."
        ],

        metadatas=[
            {
                "source": "employee_policy.pdf",
                "page": 1,
                "category": "remote_work"
            },
            {
                "source": "employee_policy.pdf",
                "page": 2,
                "category": "security"
            },
            {
                "source": "employee_policy.pdf",
                "page": 3,
                "category": "benefits"
            }
        ]
    )

    print("Total records:", collection.count())

    # Retrieve all records
    results = collection.get()

    print("results")
    print(results)

    results1 = collection.get(    include=["documents", "metadatas", "embeddings"])

    print("\nStored embeddings:")
    print(results1["embeddings"])

    print("\nEmbedding shape:", results1["embeddings"].shape)

    print("\nAll stored records:\n")

    for i in range(len(results["ids"])):
        print("ID:", results["ids"][i])
        print("Document:", results["documents"][i])
        print("Metadata:", results["metadatas"][i])
        print("-" * 50)

    # Filter records using metadata
    print("\nSecurity policy records:\n")

    security_results = collection.get(
        where={"category": "security"}
    )

    for i in range(len(security_results["ids"])):
        print("ID:", security_results["ids"][i])
        print("Document:", security_results["documents"][i])
        print("Metadata:", security_results["metadatas"][i])


if __name__ == "__main__":
    main()
"""
r"""

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python .\04_python_engineering\36_chromadb_basics.py
Total records: 3
results
{'ids': ['doc1', 'doc2', 'doc3'], 
'embeddings': None, 
'documents': ['Employees can work from home two days a week.', 
              'Employees must change their passwords every 90 days.', 
              'The company provides medical insurance to employees.'], 
'uris': None, 
'included': ['metadatas', 'documents'], 
'data': None, 
'metadatas': [{'category': 'remote_work', 'source': 'employee_policy.pdf', 'page': 1}, 
              {'page': 2, 'category': 'security', 'source': 'employee_policy.pdf'}, 
              {'page': 3, 'category': 'benefits', 'source': 'employee_policy.pdf'}
             ]
}

All stored records:

ID: doc1
Document: Employees can work from home two days a week.
Metadata: {'category': 'remote_work', 'source': 'employee_policy.pdf', 'page': 1}
--------------------------------------------------
ID: doc2
Document: Employees must change their passwords every 90 days.
Metadata: {'page': 2, 'category': 'security', 'source': 'employee_policy.pdf'}
--------------------------------------------------
ID: doc3
Document: The company provides medical insurance to employees.
Metadata: {'page': 3, 'category': 'benefits', 'source': 'employee_policy.pdf'}
--------------------------------------------------

Security policy records:

ID: doc2
Document: Employees must change their passwords every 90 days.
Metadata: {'category': 'security', 'page': 2, 'source': 'employee_policy.pdf'}

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""
r"""
Good question! This is an important detail about how ChromaDB works.

The embeddings were generated and stored, but collection.get() does not return them by default.

Let's understand why.
1. Why does embeddings show None?
Your output contains:

{
    'ids': ['doc1', 'doc2', 'doc3'],
    'embeddings': None,
    'documents': [...],
    'metadatas': [...]
}

When you added documents:

collection.add(
    ids=["doc1", "doc2", "doc3"],
    documents=[...],
    metadatas=[...]
)

You did not explicitly supply embeddings.

ChromaDB automatically generated embeddings using its default embedding function and stored them internally.

However, collection.get() returns only metadata and documents by default, not embeddings.
2. How do we retrieve the embeddings?
Modify your retrieval statement:

Previously:
results = collection.get()



Change to:
results = collection.get(    include=["documents", "metadatas", "embeddings"])



Now print:

Now print:
print("\nStored embeddings:")print(results["embeddings"])



You should see three vectors, each containing 384 numerical values.

You can also check their dimensions:
print("\nEmbedding shape:", results["embeddings"].shape)



Expected:
Embedding shape: (3, 384)

3. Important distinction
Operation	What happens
collection.add()	Stores documents and generates embeddings if not supplied
collection.get()	Retrieves records; embeddings excluded by default
collection.get(include=["embeddings"])	Retrieves stored embeddings too
collection.query()	Performs similarity search

One more thing: ChromaDB's default embedding model is not necessarily the same execution setup as our Project 35 model, even though both use the all-MiniLM-L6-v2 model family.

"""
r"""
(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python .\04_python_engineering\36_chromadb_basics.py
Total records: 3
results
{'ids': ['doc1', 'doc2', 'doc3'], 'embeddings': None, 'documents': ['Employees can work from home two days a week.', 'Employees must change their passwords every 90 days.', 'The company provides medical insurance to employees.'], 'uris': None, 'included': ['metadatas', 'documents'], 'data': None, 'metadatas': [{'source': 'employee_policy.pdf', 'category': 'remote_work', 'page': 1}, {'page': 2, 'category': 'security', 'source': 'employee_policy.pdf'}, {'page': 3, 'source': 'employee_policy.pdf', 'category': 'benefits'}]}

Stored embeddings:
[[ 0.01483523 -0.00125295  0.05740958 ...  0.03066166  0.04430337
   0.07534036]
 [-0.04222796  0.04475543  0.00307317 ...  0.04385531  0.04038728
  -0.05511497]
 [-0.04515181  0.12753592 -0.01131853 ... -0.01648326  0.15140419
   0.04154899]]

Embedding shape: (3, 384)

All stored records:

ID: doc1
Document: Employees can work from home two days a week.
Metadata: {'source': 'employee_policy.pdf', 'category': 'remote_work', 'page': 1}
--------------------------------------------------
ID: doc2
Document: Employees must change their passwords every 90 days.
Metadata: {'page': 2, 'category': 'security', 'source': 'employee_policy.pdf'}
--------------------------------------------------
ID: doc3
Document: The company provides medical insurance to employees.
Metadata: {'page': 3, 'source': 'employee_policy.pdf', 'category': 'benefits'}
--------------------------------------------------

Security policy records:

ID: doc2
Document: Employees must change their passwords every 90 days.
Metadata: {'page': 2, 'source': 'employee_policy.pdf', 'category': 'security'}

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""
"""
ChromaDB uses its configured default embedding function to convert the document text into a numerical vector.

You don't need to call model.encode() separately in this case.
One important distinction
There are two ways to add documents to ChromaDB:

Approach 1 — Automatic embeddings

collection.add(
    ids=["doc1"],
    documents=["Employees can work remotely."]
)

ChromaDB generates the embeddings automatically.

Approach 2 — Explicit embeddings

embeddings = model.encode(
    ["Employees can work remotely."]
)

collection.add(
    ids=["doc1"],
    documents=["Employees can work remotely."],
    embeddings=embeddings.tolist()
)

Here, you generate embeddings yourself and pass them to ChromaDB.

We'll learn the second approach because it gives us control over the embedding model and allows us to use the same model for document ingestion and user queries.

Next exercise: Persistent storage
So far, we've used:
client = chromadb.Client()



This is an in-memory database. When the program terminates, the data disappears.

Next, we'll use:

client = chromadb.PersistentClient(
    path="./chroma_db"
)

This stores the database locally, allowing records to survive program restarts.

We'll also learn why persistence is essential for a practical RAG application.

"""

r"""
1. Why do we need persistent storage?
Until now, we have used:
client = chromadb.Client()



This creates an in-memory database.

Imagine adding 10,000 document chunks. You close Python and run the application again. The records are gone.

We don't want to regenerate and reinsert all those embeddings every time the application starts.

Instead, we'll store the database on disk.
2. Understand PersistentClient
ChromaDB provides:
client = chromadb.PersistentClient(    path="./chroma_db")



This creates a local database directory named chroma_db.
Your project structure after running the script
advanced-python-learning/

04_python_engineering/

36_chromadb_basics.py


chroma_db/
Created automatically



The database files are managed by ChromaDB. Don't manually edit them.
3. Modify your Python file
Open:

04_python_engineering/36_chromadb_basics.py

Replace the code with:
"""
r"""

import chromadb


def main():

    # Create a persistent ChromaDB client
    client = chromadb.PersistentClient(
        path="./chroma_db"
    )

    # Get existing collection or create it
    collection = client.get_or_create_collection(
        name="employee_policies"
    )

    # Add records only if the collection is empty
    if collection.count() == 0:

        collection.add(
            ids=["doc1", "doc2", "doc3"],

            documents=[
                "Employees can work from home two days a week.",
                "Employees must change their passwords every 90 days.",
                "The company provides medical insurance to employees."
            ],

            metadatas=[
                {"category": "remote_work"},
                {"category": "security"},
                {"category": "benefits"}
            ]
        )

        print("Documents inserted successfully.")

    else:
        print("Existing documents found. Skipping insertion.")

    print("\nTotal records:", collection.count())

    results = collection.get()

    print("\nStored documents:")

    for document in results["documents"]:
        print("-", document)


if __name__ == "__main__":
    main()

"""
    
r"""
4. Run the script
python .\04_python_engineering\36_chromadb_basics.py


First execution should show:
Documents inserted successfully.
Total records: 3


Now execute the same command again.

This time, you should see:
Existing documents found. Skipping insertion.
Total records: 3

ChromaDB is created just outside 04_python_engineering folder.

Why is chroma_db outside 04_python_engineering?
This is because we used:
client = chromadb.PersistentClient(    path="./chroma_db")



The path ./chroma_db is relative to your current working directory, not the location of the Python script.

You execute the script from:
C:\Users\hp\Documents\Austria\Advanced_python_learning


Therefore, ChromaDB creates:
advanced-python-learning/
├── 04_python_engineering/
│   └── 36_chromadb_basics.py
│
├── chroma_db/
│   └── ... database files

In fact, I recommend keeping the database outside the Python code folder, 
at the project root. This keeps your source code and database storage separate.


Notice what happened: ChromaDB retained the records even though the first Python process had terminated.
5. Why did we use get_or_create_collection()?
Compare these two methods:
Method	Behaviour
create_collection()	Creates a new collection; fails if that name already exists.
get_or_create_collection()	Retrieves an existing collection or creates it if absent.

For applications that restart frequently, get_or_create_collection() is particularly useful.

Your task
1. Run the script once.
2. Run it again.
3. Confirm that the second execution skips insertion and still shows three records.
4. Check whether the chroma_db folder has appeared in your project root.
We'll then connect our own embedding model from Project 35 to ChromaDB, rather than relying on ChromaDB's default embedding function.
"""
r"""
One important GitHub consideration
Add the following to your .gitignore:
chroma_db/
We generally don't want to push generated database files to GitHub. We'll recreate the database when needed.
Next: Use our own embedding model
Now comes an important step.

Until now, ChromaDB has generated embeddings automatically using its default embedding function.

But in Project 35, we used:

sentence-transformers/all-MiniLM-L6-v2

We'll explicitly generate embeddings with that model and pass them to ChromaDB.

This will teach you how to control the embedding model used by a RAG application.

Next exercise: Project 36 — Exercise 4: Integrating Sentence Transformers with ChromaDB.
"""
"""

Let's move to Project 36 — Exercise 4: Integrating Sentence Transformers with ChromaDB.

This is an important step because we'll now control the embedding model instead of relying on ChromaDB's default model.
1. Understand the architecture
Previously:

Document
   ↓
ChromaDB
   ↓
Default embedding function
   ↓
Stored embedding

Now:

Document
   ↓
Sentence Transformer
   ↓
384-dimensional embedding
   ↓
ChromaDB
   ↓
Stored embedding

Why is this useful?

In a real RAG application, we want to use the same embedding model for:
- Converting document chunks into vectors.
- Converting user questions into vectors.
This ensures that both are represented in the same vector space.
2. Modify your Python file
Open:

04_python_engineering/36_chromadb_basics.py

Replace its contents with:
"""
r"""
import chromadb
from sentence_transformers import SentenceTransformer


def main():

    # Load our embedding model
    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    # Create persistent ChromaDB client
    client = chromadb.PersistentClient(
        path="./chroma_db"
    )

    # Use a new collection for this experiment
    collection = client.get_or_create_collection(
        name="employee_policies_custom"
    )

    documents = [
        "Employees can work from home two days a week.",
        "Employees must change their passwords every 90 days.",
        "The company provides medical insurance to employees."
    ]

    ids = ["doc1", "doc2", "doc3"]

    metadatas = [
        {"category": "remote_work"},
        {"category": "security"},
        {"category": "benefits"}
    ]

    # Generate embeddings ourselves
    embeddings = model.encode(documents)

    # Add documents and explicit embeddings to ChromaDB
    if collection.count() == 0:

        collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings.tolist(),
            metadatas=metadatas
        )

        print("Documents and embeddings stored successfully.")

    else:
        print("Existing records found. Skipping insertion.")

    print("\nTotal records:", collection.count())

    # Retrieve stored embeddings
    results = collection.get(
        include=["documents", "embeddings", "metadatas"]
    )

    print("\nEmbedding shape:", results["embeddings"].shape)

    print("\nStored records:")

    for i in range(len(results["ids"])):

        print("\nID:", results["ids"][i])
        print("Document:", results["documents"][i])
        print("Metadata:", results["metadatas"][i])
        print("First 5 embedding values:")
        print(results["embeddings"][i][:5])


if __name__ == "__main__":
    main()
"""
r"""
3. Important: Why did we create a new collection?
Notice this:
collection = client.get_or_create_collection(    name="employee_policies_custom")



Earlier, we created:
employee_policies


That collection contains embeddings generated automatically by ChromaDB.

Our new collection contains embeddings generated explicitly by our Sentence Transformer.

We are keeping them separate to avoid mixing the two experiments.
4. Run the program
python .\04_python_engineering\36_chromadb_basics.py


Expected output:
Documents and embeddings stored successfully.

Total records: 3

Embedding shape: (3, 384)

Stored records:
...
First 5 embedding values:
[...]


The exact numerical values will depend on the model output, but the shape should be (3, 384).

Run the program a second time too. It should detect existing records and skip insertion.

Your task
Run the script and share:
1. Whether insertion succeeded.
2. The embedding shape.
3. The first five embedding values for any one document.
After that, we'll implement semantic search ourselves: a user asks a question, we generate its embedding, and ChromaDB retrieves the closest document chunks.

"""
r"""
Actual output-
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Documents and embeddings stored successfully.

Total records: 3

Embedding shape: (3, 384)

Stored records:

ID: doc1
Document: Employees can work from home two days a week.
Metadata: {'category': 'remote_work'}
First 5 embedding values:
[ 0.01483524 -0.00125294  0.05740957 -0.00528518 -0.02180762]

ID: doc2
Document: Employees must change their passwords every 90 days.
Metadata: {'category': 'security'}
First 5 embedding values:
[-0.04222794  0.04475545  0.0030732  -0.07008088 -0.08585643]

ID: doc3
Document: The company provides medical insurance to employees.
Metadata: {'category': 'benefits'}
First 5 embedding values:
[-0.04515184  0.12753592 -0.01131862 -0.02138043 -0.02913799]

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""

r"""
Excellent! Your integration is working perfectly.
Exercise 4 completed
You've now successfully connected Sentence Transformers with ChromaDB.
1. What your output confirms
Check	Result
Sentence Transformer loaded	Successful
Embeddings generated	3
Embedding dimensions	384
ChromaDB insertion	Successful
Stored embeddings retrieved	Successful

Your embedding shape:
(3, 384)


This confirms that three document vectors, each containing 384 numerical values, were stored.
2. Notice something interesting
Compare the first five values of document 1 with your Project 35 output:

Project 35:
[ 0.01483524 -0.00125294  0.05740957 -0.00528518 -0.02180762]


Project 36:
[ 0.01483524 -0.00125294  0.05740957 -0.00528518 -0.02180762]


They match!

This confirms that we're using the same embedding model and generating consistent embeddings for the same input.
3. About the Hugging Face warning
You can ignore it for now. Your model loaded successfully. A Hugging Face token is optional for this public model; it mainly helps with download limits.

Next: Exercise 5 — Semantic Search using ChromaDB
This is where everything comes together.

Imagine asking:
How often should I update my password?

Our stored document says:
Employees must change their passwords every 90 days.

The wording differs, but ChromaDB should retrieve the relevant document.

We'll implement:
1. Accept a user query.
2. Generate its embedding using Sentence Transformers.
3. Pass that embedding to ChromaDB.
4. Retrieve the closest matching document.
5. Display its similarity/distance score.
One important concept: ChromaDB returns distances by default, not cosine similarity scores. We'll learn how to interpret those correctly.

Next, we'll modify 36_chromadb_basics.py to build this semantic search experiment.
"""

"""
Let's build Project 36 — Exercise 5: Semantic Search using ChromaDB.

This is one of the most important exercises in our RAG learning journey. We'll make ChromaDB retrieve relevant documents based on meaning rather than exact keyword matches.
1. Understand the search process
Suppose our database contains:
Employees must change their passwords every 90 days.

The user asks:
How often should I update my login password?

The process:
User query

"How often should I update my login password?"


Sentence Transformer

Converts the query into a 384-dimensional vector


ChromaDB

Compares the query vector with stored document vectors


Retrieved document

"Employees must change their passwords every 90 days."


2. Modify your Python file
Open:

04_python_engineering/36_chromadb_basics.py

Replace the existing code with:
"""


import chromadb
from sentence_transformers import SentenceTransformer


def main():

    # Load embedding model
    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    # Connect to persistent database
    client = chromadb.PersistentClient(
        path="./chroma_db"
    )

    # Get existing collection
    collection = client.get_collection(
        name="employee_policies_custom"
    )

    # User query
    query = "How often should I update my login password?"

    # Generate query embedding
    query_embedding = model.encode([query])
    
    '''
    # Search ChromaDB
    results = collection.query(
        query_embeddings=query_embedding.tolist(),
        n_results=2
    )
    '''
    '''
    results = collection.query(
        query_embeddings=query_embedding.tolist(),
        n_results=2,
        where={"category": "security"}
    )
    '''

    results = collection.query(
        query_embeddings=query_embedding.tolist(),
        n_results=3,
        where={
            "$or": [
                {"category": "security"},
                {"category": "benefits"}
            ]
        }
    )

    print("Collection metadata:", collection.metadata)

    print("User query:", query)

    print("\nRetrieved documents:\n")

    for i in range(len(results["ids"][0])):

        print("Document ID:", results["ids"][0][i])

        print("Document:", results["documents"][0][i])

        print("Distance:", results["distances"][0][i])

        print("-" * 50)


if __name__ == "__main__":
    main()

r"""
3. Run the script
python .\04_python_engineering\36_chromadb_basics.py
You should get two retrieved documents.

The password policy should ideally rank first.

The exact distances may vary slightly depending on the model and environment.
4. Understand the distance score
This is particularly important.

ChromaDB's default distance metric is squared L2 distance unless the collection was created with another metric.

For this collection, a lower distance means the vectors are closer.
Distance	Interpretation
0.0	Identical vectors
0.2	Relatively close
0.8	More distant
1.5	Even more distant
These are illustrative values, not universal similarity thresholds.

Remember:
- Lower distance = more similar.
- Higher distance = less similar.
Don't confuse distance with cosine similarity. We'll explore the difference separately.
Your task
Run the program and share the output.

I particularly want to see:
1. Which document was ranked first?
2. What distance did ChromaDB return for it?
3. Which document was ranked second?
Then we'll examine how ChromaDB ranks results and how to retrieve only the top 1 or top 3 relevant chunks.
"""

"""
1. Why did we use get_collection() instead of get_or_create_collection()?
In our previous exercise, we used:
collection = client.get_or_create_collection(    name="employee_policies_custom")
In the current exercise, we used:
collection = client.get_collection(    name="employee_policies_custom")
The difference is:
Method	Behaviour
create_collection()	Creates a new collection. Fails if it already exists.
get_collection()	Retrieves an existing collection. Fails if it doesn't exist.
get_or_create_collection()	Retrieves an existing collection or creates it if missing.
Why did we choose get_collection()?
Because our objective in Exercise 5 was to search an already populated collection.

We had created employee_policies_custom in Exercise 4.

We didn't want to create another collection or insert documents again. We simply wanted to retrieve the existing collection and search it.

Think of it this way:
- Document ingestion process → get_or_create_collection()
- Search process → get_collection()
This separation is useful in real RAG applications.
2. Why does it load model weights every time?
Your output:
Loading weights: 100% ... 103/103
This happens because of this statement:
model = SentenceTransformer(    "sentence-transformers/all-MiniLM-L6-v2")
Every time you execute the Python script, a new Python process starts.

That process:
1. Imports Sentence Transformers.
2. Loads the model configuration.
3. Loads model weights into memory.
4. Makes the model ready for embedding generation.
The model files are downloaded only when needed, not on every execution. They are cached locally.

However, the model must still be loaded into memory when a new process starts.
3. What are the drawbacks?
Consider that your RAG application has 100 users.

Suppose each user sends a question and your application launches a new Python process for every question.
Inefficient approach: Load model for every request
Request 1

Load model
Request 2

Load model again
Request 3

Load model again
Request 100

Load model again
Repeated initialization wastes time and memory.
The main drawbacks are:
Drawback	What happens
Startup latency	Every new process needs to load model weights.
Memory consumption	Each process may maintain its own model copy in RAM.
Resource wastage	Repeated model initialization consumes CPU and memory bandwidth.
Poor response time	Users may wait longer before their queries are processed.
Scalability	More concurrent processes can consume substantial RAM.
One clarification: in a normal persistent application, we don't necessarily create a new process for every user request. That is exactly what we'll learn to avoid.
4. What should we do instead?
We should load the embedding model once when the application starts and reuse it for subsequent queries.

For example:
import chromadb
from sentence_transformers import SentenceTransformer
# Load 
# model once
# model = SentenceTransformer(    "sentence-transformers/all-MiniLM-L6-v2")
# # Connect to ChromaDB once
# client = chromadb.PersistentClient(    path="./chroma_db")
# collection = client.get_collection(    
# name="employee_policies_custom")
# def search_documents(query):    
# # Reuse the already-loaded model    
# query_embedding = model.encode([query])    
# results = collection.query(        
# query_embeddings=query_embedding.tolist(),       
#  n_results=2    )   
#  return results
# # Multiple queries reuse the same model
# result1 = search_documents(    "How often should I update my password?")
Notice where the model is loaded: outside the function.

It is loaded once, and both searches reuse it.
More efficient approach: Reuse one loaded model
Application startup

Load embedding model once
Keep model in memory
Query 1

Reuse model
Query 2

Reuse model
Query 100

Reuse model
This is the basic principle used when deploying embedding models in FastAPI applications and RAG services.

It doesn't mean the model can never be reloaded. It means we avoid unnecessary reloads for every request.
5. One more important observation about your search results
Your results:
Rank	Document	Distance
1	Password policy	0.8188
2	Remote work policy	1.7651
The password policy was correctly ranked first.

However, remember that these are squared L2 distances, not cosine similarity scores. Lower is closer.

We should not assume that a distance of 0.8188 means the document is 81.88% relevant.
Knowledge check
Suppose you develop a FastAPI-based RAG application.

You load the embedding model at the beginning of the application, outside the API endpoint function.

A user sends 50 different questions, one after another.

How many times should the embedding model normally be loaded?

A. 50 times

B. Once, when the application starts

C. Every time ChromaDB retrieves a document

D. Every time the user changes the question

Think about it before answering.
"""
"""
The embedding model should normally be loaded once when the application starts, not every time a user sends a query.

For example, in a FastAPI application:
1. Application starts.
2. Embedding model loads into memory.
3. User sends a query.
4. The existing model generates the query embedding.
5. ChromaDB retrieves relevant documents.
6. The same model is reused for subsequent queries.
This avoids repeatedly loading the model and reduces latency.
Project 36 — Next: Understanding top-k retrieval
In our current code, we have:
"""
"""
n_results=3 asks ChromaDB to return the three nearest documents, ordered from closest to farthest according to the collection's distance metric.

Let's understand this with our current results:
Rank	Document	Distance
1	Password change every 90 days	0.819
2	Work from home two days a week	1.765

Important: Lower distance means a closer match. Distance is not a percentage or confidence score.
Next exercise: Metadata filtering during semantic search
Suppose the company database contains hundreds of documents, including HR, IT, Finance and Security policies.

A user asks:

"How often should I update my password?"

We may want ChromaDB to search only within the security category.

Modify your existing collection.query() call:

results = collection.query(
    query_embeddings=query_embedding.tolist(),
    n_results=2,
    where={"category": "security"}
)
"""
"""
This combines two operations:
- Semantic search: finds documents relevant to the query.
- Metadata filtering: considers only documents whose category is security.
"""
"""
Good question. Conceptually, metadata filtering is applied first, and semantic search is then performed on the filtered set of documents.

For example, suppose ChromaDB contains 100 documents:
- 30 HR documents
- 25 IT documents
- 20 Security documents
- 25 Finance documents
Your query is:

"How often should I update my password?"

And you specify:
where={"category": "security"}
The logical process is:
100 documents in ChromaDB
Metadata filter: category = security
20 Security documents
Semantic similarity search
Top 2 most relevant documents
One technical clarification: this is the logical filtering/search behaviour. ChromaDB's internal query engine may optimize how it executes these operations.

Why is this useful in RAG?

Imagine a company has separate HR, Finance and IT policies. Metadata filtering lets you restrict retrieval to the appropriate department before selecting relevant chunks. This can improve retrieval precision and reduce irrelevant context.
Next question
Suppose the user asks about password security, but you accidentally specify:
where={"category": "benefits"}
What would you expect?

A. ChromaDB ignores the filter and retrieves security documents.

B. ChromaDB searches only benefits documents, even if they are irrelevant to the query.

C. ChromaDB automatically changes the filter to security.
"""
"""
Exactly. ChromaDB does not understand that your filter is logically inconsistent with the query. It follows the filter you provide.

In this case:
- Query: password security
- Filter: category = benefits
- Search scope: benefits documents only
- Result: potentially irrelevant benefits documents.
This is an important RAG engineering lesson: retrieval quality depends not only on embeddings but also on selecting the correct metadata filters.
Project 36 — Next: Combining metadata filters
ChromaDB supports multiple metadata conditions.

For example, suppose you want documents that satisfy both conditions:

where={
    "$and": [
        {"category": "security"},
        {"page": {"$gte": 2}}
    ]
}

This means:
- Category must be security.
- Page number must be greater than or equal to 2.
$and means both conditions must be true.

Knowledge check: If you use $or instead of $and, what happens?

A. Both conditions must be true.

B. At least one condition must be true.

C. Neither condition must be true.
"""
"""
Exactly!
- $and: All conditions must be true.
- $or: At least one condition must be true.
For example:

where={
    "$or": [
        {"category": "security"},
        {"category": "benefits"}
    ]
}

This retrieves documents belonging to either category.
Project 36 — Practical exercise
Let's test this in your existing 36_chromadb_basics.py.

Replace your current collection.query() call with:

results = collection.query(
    query_embeddings=query_embedding.tolist(),
    n_results=3,
    where={
        "$or": [
            {"category": "security"},
            {"category": "benefits"}
        ]
    }
)
"""
"""
Run the script.

You should get results only from the security and benefits categories, ranked by semantic relevance.

One important distinction: Metadata filtering determines which documents are eligible. Semantic search determines which eligible documents are most relevant.

Once you confirm the output, we'll move to the next important topic: ChromaDB distance metrics and cosine similarity.

"""

"""
What we are building is the retrieval component of a RAG (Retrieval-Augmented Generation) system.

However, there is an important distinction: we have not yet completed RAG. We have implemented document ingestion, chunking, embedding generation, storage and semantic retrieval. The LLM-based answer generation is still pending.
Where we are in the RAG pipeline
Our current RAG architecture
Completed
1. Document ingestion

Read PDF and TXT files.


Completed
2. Chunking

Divide documents into smaller, meaningful pieces.


Completed
3. Embeddings

Convert text into 384-dimensional vectors using Sentence Transformers.


Completed
4. Vector database

Store documents, embeddings and metadata in ChromaDB.


Completed
5. Retrieval

Convert the user's query into an embedding and retrieve relevant documents using semantic search and metadata filters.


Pending
6. Context construction

Prepare the retrieved documents as context for the LLM.


Pending
7. LLM answer generation

Send the question and retrieved context to an LLM, which generates a natural-language answer.


What happened in your latest experiment?
Your query:

"How often should I update my login password?"

ChromaDB applied the metadata filter:

where={
    "$or": [
        {"category": "security"},
        {"category": "benefits"}
    ]
}

It then retrieved:
Document	Distance
Password change every 90 days	0.819
Medical insurance benefits	2.041
This demonstrates something important: semantic search ranks documents by relevance, but it does not guarantee that every retrieved document is useful.

The first document is relevant. The second is not, even though it satisfies the metadata filter.
What will happen when we complete RAG?
Imagine the user asks:

"How often should I update my login password?"

Our application will:
1. Retrieve the relevant password policy.
2. Pass that document and the user's question to Groq's LLM.
3. Ask the LLM to answer using the supplied context.
Expected answer:
According to the company policy, employees must change their passwords every 90 days.

That final step is what makes the system a complete RAG question-answering application.

My recommendation: Let's finish Project 36 properly, including distance metrics and retrieval quality, before moving to Project 37. 
I want you to understand why ChromaDB selected a document, not just how to execute the query.

"""
"""
Project 36 — ChromaDB: remaining topics
We've already covered persistence, collections, metadata, explicit embeddings, 
semantic search, top-k and metadata filtering.

Here is what remains:
Exercise	Topic	What you'll learn
6	Distance metrics	L2, cosine and inner product
7	Distance interpretation	How to interpret retrieval scores
8	Retrieval quality	Relevant vs irrelevant results
9	Similarity thresholds	When to reject weak matches
10	Query testing	Test different questions systematically
11	Database management	Add, update, delete and inspect records
12	Project integration	Ingest our actual policy documents into ChromaDB

Let's start with distance metrics.
"""
r"""
Exercise 6 — Understanding distance metrics
When ChromaDB retrieves documents, it needs a mathematical method to determine how close two embeddings are.

Three commonly used distance metrics are:
1. Squared L2 (Euclidean) distance
2. Cosine distance
3. Inner product distance
1. Squared L2 distance
This measures the straight-line distance between two vectors in vector space, using squared differences.

For two vectors:
\[
A=[1,2], \quad B=[4,6]
\]

Squared L2 distance:
\[
(4-1)^2+(6-2)^2=25
\]

A smaller distance means the vectors are closer.
2. Cosine distance
This measures the difference in direction between two vectors rather than their absolute magnitudes.
\[
\text{Cosine Distance}=1-\text{Cosine Similarity}
\]

Cosine similarity	Cosine distance
1.0	0.0
0.8	0.2
0.5	0.5
0.0	1.0
-1.0	2.0

A smaller cosine distance means greater directional similarity.
3. Inner product distance
This is based on the dot product of two vectors. ChromaDB's inner-product space uses:
\[
\text{Distance}=1-(A\cdot B)
\]

Unlike cosine distance, inner product is affected by vector magnitude as well as direction.
Comparison
Metric	What it measures	Better result
L2	Squared straight-line distance	Lower
Cosine	Difference in vector direction	Lower
Inner product	Difference based on dot product	Lower

Note: The formulas above describe ChromaDB's distance conventions. The numerical values from different metrics are not directly comparable.
Exercise 6.1 — Check the metric of our collection
Our existing collection was created without specifying a distance metric:

collection = client.get_or_create_collection(
    name="employee_policies_custom"
)

Therefore, ChromaDB uses its default metric: L2.

Let's verify this rather than simply assuming it.

In 36_chromadb_basics.py, immediately after retrieving the collection, add:
print("Collection metadata:", collection.metadata)
"""

r"""
Actual output --
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.
Collection metadata: None
User query: How often should I update my login password?

Retrieved documents:

Document ID: doc2
Document: Employees must change their passwords every 90 days.
Distance: 0.818774938583374
--------------------------------------------------
Document ID: doc3
Document: The company provides medical insurance to employees.
Distance: 2.041492462158203
--------------------------------------------------

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""
"""
That's expected. Your output tells us two useful things.
1. Why is collection metadata None?
Your existing collection was created without explicitly setting metadata.
collection = client.get_or_create_collection(    name="employee_policies_custom")



Therefore:
Collection metadata: None


This is perfectly normal. It does not mean that your documents or their individual metadata are missing.
2. Which distance metric is being used?
Your collection uses ChromaDB's default squared L2 distance.

The output:
Retrieved document	L2 distance
Password policy	0.819
Medical insurance	2.041

The password policy is closer to the query embedding.
Exercise 6.2 — Create a cosine-distance collection
Now let's compare L2 and cosine using the same embedding model and documents.

Important: We will create a separate collection so your existing data remains untouched.

Create a new file:

04_python_engineering/36_chromadb_distance_metrics.py

Use this complete code:
"""