
from pathlib import Path
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
import chromadb
import tiktoken
import re


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS_FOLDER = PROJECT_ROOT / "documents"
CHROMA_FOLDER = PROJECT_ROOT / "chroma_db"

CHUNK_SIZE = 200
CHUNK_OVERLAP = 50

encoding = tiktoken.get_encoding("cl100k_base")


# -------------------------------
# 1. DOCUMENT INGESTION
# -------------------------------

def ingest_txt(file_path: Path) -> list[dict]:

    text = file_path.read_text(
        encoding="utf-8",
        errors="replace"
    )

    return [{
        "text": text,
        "metadata": {
            "source": file_path.name,
            "file_type": "txt",
            "page": None
        }
    }]


def ingest_pdf(file_path: Path) -> list[dict]:

    reader = PdfReader(file_path)
    documents = []

    for page_number, page in enumerate(reader.pages, start=1):

        text = page.extract_text() or ""

        if text.strip():
            documents.append({
                "text": text,
                "metadata": {
                    "source": file_path.name,
                    "file_type": "pdf",
                    "page": page_number
                }
            })

    return documents


# -------------------------------
# 2. CHUNKING
# -------------------------------

def split_into_paragraphs(text: str) -> list[str]:

    paragraphs = re.split(
        r"\n\s*\n|(?=^\s*\d+\.\s)",
        text,
        flags=re.MULTILINE
    )

    return [
        paragraph.strip()
        for paragraph in paragraphs
        if paragraph.strip()
    ]


def split_long_paragraph(paragraph: str) -> list[str]:

    token_ids = encoding.encode(paragraph)
    parts = []

    for start in range(0, len(token_ids), CHUNK_SIZE):

        end = start + CHUNK_SIZE
        parts.append(encoding.decode(token_ids[start:end]))

    return parts


def chunk_document(text: str) -> list[str]:

    paragraphs = split_into_paragraphs(text)

    chunks = []
    current_paragraphs = []
    current_token_count = 0

    for paragraph in paragraphs:

        paragraph_tokens = len(encoding.encode(paragraph))

        if paragraph_tokens > CHUNK_SIZE:

            if current_paragraphs:
                chunks.append("\n\n".join(current_paragraphs))
                current_paragraphs = []
                current_token_count = 0

            chunks.extend(split_long_paragraph(paragraph))
            continue

        if current_token_count + paragraph_tokens <= CHUNK_SIZE:

            current_paragraphs.append(paragraph)
            current_token_count += paragraph_tokens

        else:

            chunks.append("\n\n".join(current_paragraphs))

            overlap_paragraphs = []
            overlap_token_count = 0

            for previous_paragraph in reversed(current_paragraphs):

                previous_tokens = len(
                    encoding.encode(previous_paragraph)
                )

                if overlap_token_count + previous_tokens > CHUNK_OVERLAP:
                    break

                overlap_paragraphs.insert(0, previous_paragraph)
                overlap_token_count += previous_tokens

            current_paragraphs = overlap_paragraphs + [paragraph]

            current_token_count = (
                overlap_token_count + paragraph_tokens
            )

    if current_paragraphs:
        chunks.append("\n\n".join(current_paragraphs))

    return chunks


# -------------------------------
# 3. INGEST AND CHUNK ALL FILES
# -------------------------------

def prepare_chunks() -> list[dict]:

    all_documents = []

    for file_path in DOCUMENTS_FOLDER.iterdir():

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() == ".txt":
            documents = ingest_txt(file_path)

        elif file_path.suffix.lower() == ".pdf":
            documents = ingest_pdf(file_path)

        else:
            continue

        all_documents.extend(documents)

    all_chunks = []

    for document in all_documents:

        chunks = chunk_document(document["text"])

        for index, chunk in enumerate(chunks):

            all_chunks.append({
                "text": chunk,
                "metadata": {
                    **document["metadata"],
                    "chunk_id": index
                }
            })

    return all_chunks


# -------------------------------
# 4. GENERATE EMBEDDINGS
# -------------------------------

def generate_embeddings(chunks: list[dict], model):

    texts = [chunk["text"] for chunk in chunks]

    embeddings = model.encode(
        texts,
        show_progress_bar=True
    )

    return embeddings.tolist()


# -------------------------------
# 5. STORE IN CHROMADB
# -------------------------------

def store_in_chroma(chunks, embeddings):

    client = chromadb.PersistentClient(
        path=str(CHROMA_FOLDER)
    )

    collection = client.get_or_create_collection(
        name="company_policy_chunks",
        metadata={"hnsw:space": "cosine"}
    )

    ids = [
        f"chunk_{index}"
        for index in range(len(chunks))
    ]

    documents = [
        chunk["text"]
        for chunk in chunks
    ]

    metadatas = [
        chunk["metadata"]
        for chunk in chunks
    ]

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return collection


# -------------------------------
# 6. MAIN
# -------------------------------

def main():

    print("Loading embedding model...")

    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )

    print("\nPreparing document chunks...")

    chunks = prepare_chunks()

    print("Total chunks:", len(chunks))

    if not chunks:
        print("No document chunks found.")
        return

    print("\nGenerating embeddings...")

    embeddings = generate_embeddings(chunks, model)

    print("Embedding shape:", len(embeddings), "x", len(embeddings[0]))

    print("\nStoring documents in ChromaDB...")

    collection = store_in_chroma(chunks, embeddings)

    print("\nTotal records in ChromaDB:", collection.count())

    print("\nSample stored record:")

    result = collection.get(
        limit=1,
        include=["documents", "metadatas"]
    )

    if result["ids"]:
        print("ID:", result["ids"][0])
        print("Metadata:", result["metadatas"][0])
        print("Text:", result["documents"][0])


if __name__ == "__main__":
    main()


r"""
re.split(
        r"\n\s*\n|(?=^\s*\d+\.\s)",
        text,
        flags=re.MULTILINE

split a block of text into chunks whenever it sees either a blank line OR a numbered list item (like 1. , 2. , 10. ) at the start of a line.
In a RAG pipeline, this is a smart way to chunk policy documents by paragraphs and numbered rules/sections instead of cutting text blindly by character count.


Rule 1: \n\s*\n (Split on Blank Lines)

• \n — A newline character.
• \s* — Zero or more whitespace characters (spaces or tabs on an "empty" line).
• \n — Another newline character.
• Meaning: Whenever there is an empty line separating two paragraphs, split the text there (and remove the blank line).


Rule 2: (?=^\s*\d+\.\s) (Split Before Numbered Items)

• (?= ... ) — Positive Lookahead. This is the cleverest part: it tells Python "split right BEFORE this pattern, but keep the number attached to the next chunk" (so 1. Sick Leave stays together instead of deleting 1. ).
• ^ — Start of a line (enabled by flags=re.MULTILINE).
• \s* — Optional leading spaces/indentation.
• \d+ — One or more digits (1, 2, 15, etc.).
• \. — A literal period (.).
• \s — A space after the period.


Quick Example in Action

Suppose your policy text looks like this:
text
Company Leave Policy

1. Sick Leave: Employees get 10 days per year.
2. Casual Leave: Employees get 7 days per year.
Use code with caution.
Running re.split(r"\n\s*\n|(?=^\s*\d+\.\s)", text, flags=re.MULTILINE) produces:
python
[
    "Company Leave Policy",
    "1. Sick Leave: Employees get 10 days per year.\n",
    "2. Casual Leave: Employees get 7 days per year."
]
Use code with caution.
Notice how:
1. It split after "Company Leave Policy" because of the blank line (\n\s*\n).
2. It split right before "2. Casual Leave" even though there was no blank line between item 1 and item 2, while keeping "2. " intact at the beginning of that chunk!


"""

r"""

1. reader.pages Is Already Divided by Page

When PdfReader(file_path) opens a PDF, it parses the file's internal structure and exposes reader.pages—
an ordered list of individual page objects ([Page 1, Page 2, Page 3, ...]).

By the time the PDF is completely read and return documents runs, you don't have one giant string—you have a list 
of separate page dictionaries, where each entry already carries its own "page" tag.


"""
r"""
Step 2 — Run the script
python .\04_python_engineering\36_policy_ingestion_to_chroma.py


The first run may take some time because the model needs to generate embeddings for all chunks.

A note about repeatability: This script uses upsert() and stable chunk IDs. Re-running it updates matching IDs rather than adding duplicate records. If your source documents change their chunk ordering or count, old trailing chunk IDs could remain; we'll address robust document-level synchronisation in a later improvement.
Step 3 — Share your output
Please share:
1. Total chunks.
2. Embedding shape.
3. Total records in ChromaDB.
4. Sample stored record.
We'll verify the integration before testing semantic searches against your actual company policies
"""

r"""
Actual Output--

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python .\04_python_engineering\36_policy_ingestion_to_chroma.py
Loading embedding model...
Loading weights: 100%|█████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 103/103 [00:00<00:00, 1427.73it/s]
Warning: You are sending unauthenticated requests to the HF Hub. Please set a HF_TOKEN to enable higher rate limits and faster downloads.

Preparing document chunks...
Total chunks: 8

Generating embeddings...
Batches: 100%|███████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████| 1/1 [00:00<00:00,  1.13it/s]
Embedding shape: 8 x 384

Storing documents in ChromaDB...

Total records in ChromaDB: 8

Sample stored record:
ID: chunk_0
Metadata: {'page': 1, 'file_type': 'pdf', 'source': 'apextech_company_manual.pdf', 'chunk_id': 0}
Text: ApexTech Solutions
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

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""

"""
Excellent. The integration pipeline has worked correctly.
What the output confirms
Check	Result	Meaning
Document chunks	8	Your ingestion and paragraph-aware chunking worked
Embedding dimensions	384	Each chunk has a 384-dimensional vector
ChromaDB records	8	All eight chunks were stored
Sample metadata	Present	Source, PDF page and chunk ID were preserved
The Hugging Face warning is harmless. The model loaded successfully; authentication is optional for this public model.
What we have achieved
Your pipeline now connects the four stages:
1. Document ingestion

Read TXT and PDF files
2. Chunking

Paragraph-aware chunks with overlap
3. Embedding generation

SentenceTransformer · 384 dimensions
4. Vector storage

ChromaDB · persistent storage · cosine distance
One important detail for later: the current chunk_0, chunk_1 IDs are based on chunk order. If you modify or remove source documents, old chunks may remain in the collection. We'll improve document-level updates and deletion later.
Next: Project 36 — Query the actual policy documents
We'll now search company_policy_chunks using a natural-language question, retrieve the most relevant chunks, and display their source and page metadata.

This will also let us test an important RAG challenge: your documents contain conflicting leave policies. We should retrieve both sources rather than silently treating one as correct.

Knowledge check: When a user asks, "How many annual paid leave days are available?", why is preserving the source metadata important?

A. It makes embeddings more accurate.

B. It helps identify which document each retrieved answer came from.

C. It increases the number of stored vectors.
"""

"""

If you delete a source document from the documents folder, its previously stored chunks will not automatically disappear from ChromaDB. ChromaDB is independent of the original files.

We'll address this in the next stage by making the ingestion process synchronise the collection with the source documents:
- If a source document is removed, delete all its chunks from ChromaDB.
- If a source document is modified, replace its old chunks with newly generated chunks.
- If a source document is unchanged, avoid unnecessary reprocessing.
"""

"""
1. Must understand thoroughly
Topic	What you should understand
Document ingestion	How TXT/PDF documents are read
Chunking	Why documents are divided into chunks
Overlap	Why neighbouring chunks share some text
Embeddings	How text becomes numerical vectors
Vector database	Why ChromaDB stores vectors and metadata
Semantic search	How a query finds relevant chunks
Distance metrics	What cosine and L2 distances mean
Metadata filtering	How to filter by source, page or category
Retrieval quality	Why top-k and thresholds matter
RAG	How retrieved context is passed to an LLM

2. Must be able to write with reference
You should gradually become comfortable writing these without copying the entire previous script:
"""

r"""
You should understand what each argument does and when to use each method.
3. No need to memorise
- Every import statement.
- Exact regular expressions for paragraph splitting.
- Every line of PDF extraction code.
- Exact syntax of every ChromaDB method.
- Every parameter of SentenceTransformer.
You can refer to documentation for these.
What I expect you to be able to do eventually
For an interview or practical assignment, you should be able to build this flow without blindly copying code:
Build a basic RAG pipeline
1. Read a PDF document.
2. Split it into meaningful chunks.
3. Generate embeddings for each chunk.
4. Store embeddings, text and metadata in ChromaDB.
5. Convert a user's question into an embedding.
6. Retrieve the most relevant chunks.
7. Pass the retrieved context to an LLM.
8. Generate an answer grounded in the retrieved context.
My recommendation: 70% conceptual understanding, 30% hands-on coding practice. As we progress, I'll gradually reduce the amount of code I provide and ask you to implement small sections yourself.
Now let's continue: Project 36 — Query the actual policy documents
We'll create a separate file:

04_python_engineering/36_query_policy_documents.py

The first objective is simple: ask a natural-language question and retrieve the three most relevant chunks from your actual documents, displaying their source and page.

One important learning point: we will preserve the distinction between employee_policy.txt and apextech_company_manual.pdf, particularly when their leave policies conflict.

Before we start, one knowledge-check question:

Why do we generate an embedding for the user's question?

A. To convert the question into a format that can be compared with stored document embeddings.

B. To convert the question into a PDF.

C. To increase the number of chunks in ChromaDB.
"""

"""
Exactly. The user's question must be converted into an embedding so that ChromaDB can compare it with the stored document embeddings and retrieve semantically related content.

For example:
- Stored document: "Employees must change their passwords every 90 days."
- User query: "How often should I update my login password?"
The wording differs, but their meanings are closely related. That's the advantage of semantic search over simple keyword matching.
Project 36 — Exercise 12: Query actual policy documents
Create this new file:

04_python_engineering/36_query_policy_documents.py
Step 1: Complete code
"""

"""

You don't need to write this chunking logic from scratch—you can get pre-built, tested versions directly from open-source AI frameworks like LangChain or LlamaIndex.
The code you shared is a custom, manual implementation of Recursive Token-Based Text Splitting (commonly used in Retrieval-Augmented Generation, or RAG, pipelines).

1. Where to get this code (Pre-built References)

Instead of writing regex rules and token-counting loops manually, developers rely on established libraries that handle edge cases automatically:

• LangChain (RecursiveCharacterTextSplitter.from_tiktoken_encoder): This is the industry standard. It splits text by paragraphs (\n\n), then sentences, then words, using tiktoken to measure exact chunk sizes and overlaps.
	• Reference: Search "LangChain RecursiveCharacterTextSplitter tiktoken" in the official LangChain Python documentation.
• LlamaIndex (SentenceSplitter): Automatically breaks text into chunks while respecting sentence boundaries and token limits using tiktoken.
	• Reference: Search "LlamaIndex SentenceSplitter documentation".
• OpenAI Cookbook: OpenAI's official GitHub repository has copy-pasteable notebooks showing how to chunk long documents using tiktoken.
	• Reference: Search "OpenAI Cookbook embedding long inputs".

Example using LangChain (Replaces ~70 lines of your code):

from langchain_text_splitters import RecursiveCharacterTextSplitter

splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
    encoding_name="o200k_base",
    chunk_size=500,
    chunk_overlap=50
)

chunks = splitter.split_text(your_text)


2. Why does the script have "Ingest, then Chunk, then Ingest and Chunk"?

This comes down to how Python organizes code vs. how Python executes it:
1. Section 1 (Ingestion - not shown): Defines the helper functions (ingest_txt, ingest_pdf) that know how to read raw files into text. Nothing runs yet.
2. Section 2 (Chunking): Defines the helper functions (split_into_paragraphs, chunk_document) that know how to slice text into smaller pieces. Nothing runs yet.
3. Section 3 (Ingest and Chunk All Files): This is the orchestrator (prepare_chunks()). When you actually call this function, it loops through your folder and combines Section 1 and Section 2—first calling ingest_* to read every file, and then immediately passing that text into chunk_document to slice it up and attach metadata.
In short: Sections 1 and 2 build the tools, and Section 3 is the assembly line that actually uses both tools together on your files.
"""

"""
This code is written in a very clean, modular "from-scratch" style, which is great for learning and full control,
 though in real-world projects, developers usually use libraries like LangChain to cut the code length in half.
Your script is actually well-structured—breaking a RAG (Retrieval-Augmented Generation) pipeline into clear stages 
(Ingest → Chunk → Embed → Store) is standard best practice. 
However, writing custom regex and token-splitting loops manually is usually avoided when frameworks can 
do it cleanly in a few lines.

Complete Easier Version (Using LangChain)

Here is the exact same pipeline using langchain packages. It removes all the manual regex, tiktoken loops, and explicit embedding calls, reducing ~250 lines of code to ~60 lines.
Prerequisites (install once):
"""
"""
pip install langchain-community langchain-text-splitters langchain-huggingface langchain-chroma pypdf tiktoken

from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

# 1. Setup Paths & Config
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS_FOLDER = PROJECT_ROOT / "documents"
CHROMA_FOLDER = PROJECT_ROOT / "chroma_db"
COLLECTION_NAME = "hr_policies_v2"  # <-- Changed collection name

def main():
    # 2. Load (Ingest) all TXT and PDF files
    raw_docs = []
    for file_path in DOCUMENTS_FOLDER.iterdir():
        if file_path.suffix.lower() == ".txt":
            loader = TextLoader(str(file_path), encoding="utf-8")
            raw_docs.extend(loader.load())
        elif file_path.suffix.lower() == ".pdf":
            loader = PyPDFLoader(str(file_path))
            raw_docs.extend(loader.load())

    if not raw_docs:
        print("No documents found.")
        return

    # 3. Chunk Documents using tiktoken
    splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        encoding_name="cl100k_base",
        chunk_size=200,
        chunk_overlap=50,
    )
    chunks = splitter.split_documents(raw_docs)
    print(f"Total chunks created: {len(chunks)}")

    # 4. Initialize Embedding Model
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    # 5. Generate Embeddings & Store in ChromaDB automatically
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=str(CHROMA_FOLDER),
        collection_metadata={"hnsw:space": "cosine"},
    )

    print(f"Successfully stored {vector_store._collection.count()} records in '{COLLECTION_NAME}'.")

if __name__ == "__main__":
    main()

"""

r"""

What Changed & Why It's Easier

• Automatic Metadata: PyPDFLoader and TextLoader automatically attach source and page metadata to every page—no manual dictionaries needed.
• Built-in Token Splitting: RecursiveCharacterTextSplitter.from_tiktoken_encoder replaces your entire split_into_paragraphs, split_long_paragraph, and chunk_document functions while keeping paragraph boundaries intact.
• One-Step Embed & Store: Chroma.from_documents automatically generates the embeddings, creates unique IDs, and saves everything to disk in a single step.
• Note on None Metadata: In your original script, setting "page": None for .txt files can sometimes trigger warnings or errors in newer versions of ChromaDB (which prefer strings, ints, or floats). LangChain handles this cleanly out of the box.

"""

"""
No, chunks are still human-readable text—they only become numbers during the Embed step.
Here is a quick revision of the four stages and what the data looks like at each point:

1. Ingest (Raw Files → Full Text)

• What happens: Python reads .pdf or .txt files from your folder and extracts all the words inside them.
• Data format: Long strings of plain text (e.g., an entire 10-page policy document).

2. Chunk (Full Text → Small Text Pieces)

• What happens: The long text is sliced into smaller, overlapping paragraphs or blocks (e.g., 200 tokens long).
• Data format: Still plain text strings. (tiktoken temporarily converts text to numbers just to count how big the slice is, then converts it right back to text so you can read and store it).

3. Embed (Small Text Pieces → Numbers)

• What happens: The embedding model (all-MiniLM-L6-v2) reads each text chunk and translates its meaning into a list of decimal numbers (a vector).
• Data format: Numbers—specifically, a list of 384 floating-point numbers per chunk (e.g., [0.021, -0.145, 0.892, ...]).

4. Store (Text + Numbers + Metadata → Vector Database)

• What happens: ChromaDB saves everything together in one place.
• Data format: Each saved record contains:
	• The Vector (Numbers): Used for fast mathematical similarity search.
	• The Document (Text Chunk): Kept alongside the numbers so ChromaDB can return the actual readable text to your LLM when a match is found.
	• The Metadata: Extra info like filename and page number.

"""

"""
tiktoken.encode and decode are used purely as a "measuring tape" to slice text accurately by token count—not to create embeddings.
Because AI models have strict token limits (not character or word limits), slicing by characters (like text[:500]) can accidentally exceed a model's limit or cut words in half awkwardly.
Here is why your code does that quick round-trip in split_long_paragraph:
1. encode (Text → Token IDs): Converts a long paragraph into a list of token IDs so Python can use standard list slicing (token_ids[0:200]) to grab exactly 200 tokens.
2. decode (Token IDs → Text): Turns those 200 token IDs immediately back into clean, readable text so the next stage (the embedding model and ChromaDB) receives actual words instead of meaningless token IDs.

Think of it like cutting a ribbon

• Text is the ribbon.
• encode puts inch marks along the ribbon so you can cut at exact 200-token intervals.
• decode gives you back the cut piece of ribbon as usable text.
• Embeddings (the next step) analyze what that piece of ribbon actually means.
(Note: Token IDs from tiktoken are just dictionary lookup numbers like 15339 for "hello", whereas embeddings are 384-dimensional vectors representing semantic meaning.)

"""

"""

3 Ways Metadata Is Used in RAG

1. Source Citations (Trust & Auditing):
You can pass source and page into your LLM prompt (just like you did in build_prompt()) so the AI can answer: "You get 10 sick leaves per year (Source: leave_policy.pdf, Page 3)."
2. Metadata Filtering (Pre-filtering Before Search):
Vector databases let you filter by metadata before doing similarity search. For example, if a user asks a question only about PDFs or a specific policy file, you can pass where={"source": "leave_policy.pdf"} to collection.query() so it ignores all other files.
3. Evaluation (Calculating MRR / Recall):
In your evaluation_dataset loop, retrieved_sources = results["metadatas"][0] lets your test script automatically check whether the expected filename or page number showed up in the top 3 results without having to compare raw text strings.

"""