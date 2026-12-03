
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