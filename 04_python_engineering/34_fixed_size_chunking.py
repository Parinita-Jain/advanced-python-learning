"""
The 100 overlapping tokens are repeated from the previous chunk to preserve context. Therefore, each subsequent chunk adds 400 new tokens.
Project 34.1 — Fixed-Size Chunking
Now let's implement this using your actual documents.

What we will do:
1. Read the documents using the ingestion logic from Project 33.
2. Split the extracted text into chunks of 500 tokens.
3. Maintain an overlap of 100 tokens.
4. Preserve the original metadata (source, file_type, page) for every chunk.
We'll use tiktoken, which you already installed in Project 32.
Step 1 — Create the file
Create:

04_python_engineering/34_fixed_size_chunking.py
Step 2 — Add this code
"""


from pathlib import Path
from pypdf import PdfReader
import tiktoken


# Project paths
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS_FOLDER = PROJECT_ROOT / "documents"

# Tokenizer
encoding = tiktoken.get_encoding("cl100k_base")

CHUNK_SIZE = 100
CHUNK_OVERLAP = 20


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


def chunk_text(
    text: str,
    chunk_size: int,
    chunk_overlap: int
) -> list[str]:

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if chunk_overlap < 0 or chunk_overlap >= chunk_size:
        raise ValueError(
            "Overlap must be non-negative and smaller than chunk size."
        )

    token_ids = encoding.encode(text)

    chunks = []
    start = 0

    while start < len(token_ids):

        end = start + chunk_size

        chunk_token_ids = token_ids[start:end]

        chunk = encoding.decode(chunk_token_ids)

        chunks.append(chunk)

        if end >= len(token_ids):
            break

        start = end - chunk_overlap

    return chunks


def main():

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

        chunks = chunk_text(
            document["text"],
            CHUNK_SIZE,
            CHUNK_OVERLAP
        )

        for index, chunk in enumerate(chunks):

            all_chunks.append({
                "text": chunk,
                "metadata": {
                    **document["metadata"],
                    "chunk_id": index
                }
            })

    print("Total chunks created:", len(all_chunks))

    for chunk in all_chunks:

        print("\n-----------------------------")
        print("Metadata:", chunk["metadata"])
        print("Token count:", len(encoding.encode(chunk["text"])))
        print("Text preview:", chunk["text"][:200])


if __name__ == "__main__":
    main()

r"""
Step 3 — Run it
From your project root:
python .\04_python_engineering\34_fixed_size_chunking.py


You should see the total number of chunks, their metadata, token counts and text previews.

One important detail: The final chunk can contain fewer than 500 tokens. Also, this implementation uses tokenizer-based slicing; occasionally, a chunk boundary can split a multi-byte character, which may produce a replacement character. 
We'll address more robust boundary handling as we improve the chunking implementation.
"""
"""
**document["metadata"] uses Python's dictionary unpacking operator (**) 
to copy all existing key-value pairs (source, file_type, page) 
into the new chunk's metadata dictionary and combine them with "chunk_id": index.
"""

r"""
(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python .\04_python_engineering\34_fixed_size_chunking.py
Total chunks created: 2

-----------------------------
Metadata: {'source': 'company_manual.pdf', 'file_type': 'pdf', 'page': 1, 'chunk_id': 0}
Token count: 307
Text preview: ApexTech Solutions — Employee Handbook & IT Security Policy 
1. Working Hours: Standard office hours are Monday through Friday, 9:30 AM 
to 6:30 PM IST, with a 45-minute lunch break. 
2. Remote Work P

-----------------------------
Metadata: {'source': 'employee_policy.txt', 'file_type': 'txt', 'page': None, 'chunk_id': 0}
Token count: 62
Text preview: Employee Leave Policy

Employees are entitled to 20 days of paid leave per year.

Employees must submit leave requests at least three working days in advance.

Emergency leave may be approved by the r

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""
"""
One important concept
Overlap helps prevent information from being lost at chunk boundaries.
"""

r""" 
Output--
You have 2 chunks, not 3, because your two documents are individually smaller than the 500-token chunk size.
Document	Token count	Chunks
company_manual.pdf	307	1
employee_policy.txt	62	1
Total	369	2

The earlier example of 1,200 tokens was hypothetical. Your actual documents contain only 369 tokens combined.
Why didn't the program combine them into one 369-token chunk?
Because we process each document independently.

This is intentional. We don't want the end of one document to be joined with the beginning of an unrelated document.

For example:
- Chunk 0 → company_manual.pdf, page 1
- Chunk 0 → employee_policy.txt
Both have chunk_id = 0, which is fine because their source metadata distinguishes them.
Let's test overlap properly
For learning purposes, temporarily change these values:
CHUNK_SIZE = 100CHUNK_OVERLAP = 20



Run the program again.

You should now see multiple chunks for the PDF, and probably one chunk for the TXT file.

This will help you observe how overlap works in a real document.

One question: Why do you think we preserve the source and page metadata in every chunk rather than storing only the extracted text?
"""

r"""
(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python .\04_python_engineering\34_fixed_size_chunking.py
Total chunks created: 5

-----------------------------
Metadata: {'source': 'company_manual.pdf', 'file_type': 'pdf', 'page': 1, 'chunk_id': 0}
Token count: 100
Text preview: ApexTech Solutions — Employee Handbook & IT Security Policy 
1. Working Hours: Standard office hours are Monday through Friday, 9:30 AM 
to 6:30 PM IST, with a 45-minute lunch break. 
2. Remote Work P

-----------------------------
Metadata: {'source': 'company_manual.pdf', 'file_type': 'pdf', 'page': 1, 'chunk_id': 1}
Token count: 100
Text preview:  employee receives 24 days of paid annual leave and 10 
days of sick leave per calendar year. 
4. Leave Requests: All planned leave exceeding two consecutive days must be 
submitted on the HR portal a

-----------------------------
Metadata: {'source': 'company_manual.pdf', 'file_type': 'pdf', 'page': 1, 'chunk_id': 2}
Token count: 100
Text preview: . Data Confidentiality: Proprietary source code, client records, and internal 
documents must never be uploaded to unauthorized external cloud drives or 
public AI tools. 
7. Device Usage: Company-iss

-----------------------------
Metadata: {'source': 'company_manual.pdf', 'file_type': 'pdf', 'page': 1, 'chunk_id': 3}
Token count: 67
Text preview:  to the finance portal within 15 days of the expense date. 
9. Code of Conduct: All team members must maintain a respectful, inclusive 
workplace free from harassment or discrimination. 
10. Support &

-----------------------------
Metadata: {'source': 'employee_policy.txt', 'file_type': 'txt', 'page': None, 'chunk_id': 0}
Token count: 62
Text preview: Employee Leave Policy

Employees are entitled to 20 days of paid leave per year.

Employees must submit leave requests at least three working days in advance.

Emergency leave may be approved by the r

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""
r"""
Metadata tells us where a particular chunk originated. Without it, we would have the text but might not know which document or page contained it.

This becomes especially important in a RAG system.
Why metadata matters in RAG
Imagine a user asks:

"How many days of annual leave does ApexTech provide?"

The retrieval system finds a relevant chunk. We need to know:
- Which document contains the answer?
- Which page should we refer to?
- Which chunk was retrieved?
- Can we show the source to the user?
Metadata helps us do all of this.

For example:

{
    "text": "Each employee receives 24 days of paid annual leave...",
    "metadata": {
        "source": "company_manual.pdf",
        "file_type": "pdf",
        "page": 1,
        "chunk_id": 1
    }
}


"""

"""
This is also useful for source citations, filtering, debugging and tracing incorrect answers.
One observation from your output
Your PDF produced four chunks:
Chunk	Tokens
0	100
1	100
2	100
3	67

The TXT file produced one chunk of 62 tokens.

Notice that the last PDF chunk has only 67 tokens. That's expected because the document ended.

Project 34.1 completed
You have now implemented:
- Fixed-size token chunking
- Chunk overlap
- Independent processing of documents
- Metadata preservation
- Chunk IDs
Next: Project 34.2 — Understanding the limitations of fixed-size chunking.

We'll explore why splitting text every 100 tokens can sometimes break a sentence or separate a heading from its explanation, and why RAG systems often use more intelligent chunking strategies.

Before moving ahead, restore your settings to:
"""

"""
Exactly right! You've interpreted the output correctly.

Your 5 chunks are distributed as follows:
Source document	Chunks	Token count
company_manual.pdf	4	367 (100 + 100 + 100 + 67)
employee_policy.txt	1	62
Total	5	429

So:
- PDF contributes 4 chunks.
- TXT contributes 1 chunk.
- Total = 5 chunks.
One small distinction: the PDF's original extracted text had 307 tokens, but its chunk token counts add up to 367 because overlapping tokens are counted more than once.

That is precisely how chunk overlap works!
"""

"""
So once pdf chunking is completed then text file chunking will start and will count 
from a new chunk count.?

Yes, exactly. However, there is one important distinction: the chunk ID starts again from 0 for each document, not from the previous document's last chunk.

Your current code does this:

for document in all_documents:

    chunks = chunk_text(
        document["text"],
        CHUNK_SIZE,
        CHUNK_OVERLAP
    )

    for index, chunk in enumerate(chunks):

        all_chunks.append({
            "text": chunk,
            "metadata": {
                **document["metadata"],
                "chunk_id": index
            }
        })

Here's what happens:
1. The PDF is processed first.
2. It produces four chunks: 0, 1, 2, 3.
3. The TXT file is processed next.
4. Its enumerate(chunks) starts again at 0.
5. It produces chunk 0.
Your output therefore looks like this:
Document	Chunk ID
company_manual.pdf	0
company_manual.pdf	1
company_manual.pdf	2
company_manual.pdf	3
employee_policy.txt	0

Why is this useful?

Because chunk_id identifies a chunk within its source document. The combination of source and chunk_id uniquely identifies it in this example.

For example:
- company_manual.pdf + chunk_id 2
- employee_policy.txt + chunk_id 0
These are two different chunks.

Later, when we store chunks in ChromaDB, we'll also introduce unique IDs for individual records across the entire collection.

"""
"""
Project 34.2 — Limitations of Fixed-Size Chunking
So far, we've divided documents into chunks based on token count. This works, but it has a limitation: it doesn't understand the meaning or structure of the text.
1. Consider this example
Imagine the following company policy:

Remote Work Policy

Employees are permitted to work remotely
for up to two days per week.

However, prior manager approval is mandatory.

Suppose we split this text into chunks of 12 tokens.

Chunk 1
Potentially incomplete
Remote Work Policy Employees are
permitted to work remotely for
up to two days per


Chunk 2
Context separated
week. However, prior manager approval
is mandatory.



Notice what happened:
- The heading is separated from some of its explanation.
- The remote-work rule is split across chunks.
- The approval condition is separated from the main rule.
A retrieval system might retrieve only Chunk 1 and miss the approval condition.
2. Why does this matter?
Imagine someone asks:

"Can employees work remotely without manager approval?"

If retrieval returns only the first chunk, the LLM might incorrectly conclude that employees can work remotely without approval.

This is a potential source of incorrect answers.
3. Three common chunking approaches

Fixed-size chunking

Splits text according to a fixed number of tokens or characters.

Simple, but may break sentences and paragraphs.

Recursive character chunking

Attempts to split at natural boundaries such as paragraphs, 
then sentences, then smaller separators.

Better at preserving context.

Semantic chunking

Groups text based on meaning and topic similarity.

Can preserve related ideas, but is more computationally involved.

"""

"""
Paragraph-aware chunking tries to keep complete paragraphs together rather than splitting text at an arbitrary token position.

For example, if a paragraph explains the complete remote-work policy, we ideally want that entire paragraph in one chunk.

One important distinction: Paragraph-aware chunking does not guarantee that every chunk will be below a fixed token limit. A very long paragraph may need to be split further. We'll account for that in our implementation.
Project 34.2 — Paragraph-Aware Chunking
Let's implement this using your existing ApexTech documents.
Step 1 — Understand the approach
Instead of blindly taking every 100 tokens, we'll:
1. Extract the document text.
2. Identify paragraph boundaries.
3. Keep related text together.
4. Combine smaller paragraphs until we reach a maximum chunk size.
5. Split an unusually long paragraph if it exceeds that limit.
6. Preserve source metadata.
For this exercise, we'll use a maximum chunk size of 200 tokens.

One detail specific to your documents: PDF extraction can insert line breaks within a paragraph. Therefore, we'll also recognise numbered policy headings such as 1. Working Hours and 2. Remote Work Policy as boundaries.
Step 2 — Create a new Python file
Create:

04_python_engineering/34_paragraph_chunking.py

Keep your earlier 34_fixed_size_chunking.py unchanged.
Step 3 — Add the following code
"""

