
from pathlib import Path
from pypdf import PdfReader
import tiktoken
import re


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS_FOLDER = PROJECT_ROOT / "documents"

encoding = tiktoken.get_encoding("cl100k_base")

CHUNK_SIZE = 200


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


def split_into_paragraphs(text: str) -> list[str]:

    # Split on blank lines or before numbered policy headings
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

        part = encoding.decode(token_ids[start:end])

        parts.append(part)

    return parts


def chunk_document(text: str) -> list[str]:

    paragraphs = split_into_paragraphs(text)

    chunks = []
    current_paragraphs = []
    current_token_count = 0

    for paragraph in paragraphs:

        paragraph_tokens = len(encoding.encode(paragraph))

        # Handle paragraphs larger than the maximum chunk size
        if paragraph_tokens > CHUNK_SIZE:

            if current_paragraphs:
                chunks.append("\n\n".join(current_paragraphs))
                current_paragraphs = []
                current_token_count = 0

            chunks.extend(split_long_paragraph(paragraph))
            continue

        # Add paragraph to the current chunk if it fits
        if current_token_count + paragraph_tokens <= CHUNK_SIZE:

            current_paragraphs.append(paragraph)
            current_token_count += paragraph_tokens

        else:

            chunks.append("\n\n".join(current_paragraphs))

            current_paragraphs = [paragraph]
            current_token_count = paragraph_tokens

    # Add the remaining paragraphs
    if current_paragraphs:
        chunks.append("\n\n".join(current_paragraphs))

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

        chunks = chunk_document(document["text"])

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
        print("Text:")
        print(chunk["text"])


if __name__ == "__main__":
    main()

"""
• Why Fixed-Length Chunking is fast but flawed: Slicing every 500 tokens is simple, but it blindly cuts sentences and ideas in half—which hurts search accuracy (unless you add overlap like 100 tokens to protect context at the edges).
• Why Paragraph / Semantic Chunking is better for RAG: Splitting on natural boundaries (paragraphs, headings, or sentences) keeps a complete thought together in one vector, giving the LLM cleaner context to answer questions accurately.
• The Core Logic (In Plain English): Even for paragraph chunking, just remember the 3-step mental recipe:
	1. Split text by natural separators (\n\n or headings).
	2. Merge small paragraphs together until you near your token limit (chunk_size).
	3. If a single paragraph is bigger than chunk_size, fall back to splitting it smaller.
"""

r"""
Step 4 — Run the program
python .\04_python_engineering\34_paragraph_chunking.py
What should you observe?
Your output should show:
- PDF policies grouped into chunks.
- TXT paragraphs grouped into chunks.
- Each chunk containing no more than 200 tokens, except that our long-paragraph handling also splits oversized paragraphs.
- Metadata preserved for every chunk.
The exact number of chunks depends on the extracted text and its paragraph boundaries.
Step 5 — Understand the key difference
Fixed-size chunking	Paragraph-aware chunking
Splits at a token limit	Tries to split at paragraph boundaries
Can break sentences	Usually preserves complete paragraphs
Overlap can preserve boundary context	Groups related paragraphs together
Simple to implement	Requires identifying boundaries
Important: This implementation doesn't use overlap yet. We'll discuss when overlap is useful with paragraph-aware chunking as well.
Knowledge check
Suppose one paragraph contains 350 tokens, but your maximum chunk size is 200 tokens.

What should our implementation do?

A. Discard the paragraph.

B. Keep all 350 tokens in one chunk.

C. Split the paragraph into smaller chunks.

D. Ignore the paragraph and move to the next one.

What is your answer?
"""
"""
Excellent! Your new PDF is a much better test document because it contains more detailed policies, multiple pages, and clearer paragraph boundaries.

Your program has successfully processed all three documents. Let's analyse the output.
1. Chunk distribution
8 chunks
Total chunks created across all three documents
apextech_company_manual.pdf
4
183 + 133 + 155 + 199 (page 1 and 2) tokens
company_manual.pdf
2
188 + 108 tokens
employee_policy.txt
1
62 tokens
Your chunking logic is behaving as intended.
2. What I particularly like about this output
Look at apextech_company_manual.pdf.
- Chunk 0 contains the introduction and Working Hours.
- Chunk 1 contains Remote Work and Annual Leave.
- Chunk 2 contains Leave Requests and Password Security.
- Chunk 3 contains Data Confidentiality, Device Usage and Expense Reimbursement.
- Chunk 4 contains Code of Conduct and Support & Escalation.
Actually, your output has four chunks for this PDF, with chunk IDs 0–3. The content is grouped sensibly, and the page metadata is preserved.

Also notice:

Page-level metadata is working correctly.
Source	Page	Chunk IDs
apextech_company_manual.pdf	1	0, 1, 2
apextech_company_manual.pdf	2	0, 1
company_manual.pdf	1	0, 1
employee_policy.txt	N/A	0
One subtlety: your chunk IDs restart on page 2 because PDF ingestion creates a separate document record for each page. That's not an error.
3. One important limitation to understand
Your paragraph-aware implementation currently uses a maximum of 200 tokens, but it doesn't use overlap.

For example, if a policy explanation is split because it exceeds 200 tokens, the two resulting chunks don't share any text.

This can cause context loss at the boundary.

We'll improve this later.
4. Important RAG observation: conflicting information
You now have two documents containing different leave policies:
Source	Annual leave
apextech_company_manual.pdf	24 days
company_manual.pdf	24 days
employee_policy.txt	20 days
This is an excellent example of why RAG systems must preserve source information. The system should not silently combine conflicting policies or assume that one document overrides another.
5. Knowledge check
Before we proceed, answer this:

Your new PDF has two pages. Page 1 produces three chunks and page 2 produces one chunk.

Why does chunk_id restart at 0 on page 2?

A. Because the PDF reader resets the entire Python program.

B. Because each PDF page is processed as a separate document record, and enumerate() starts at 0 for each record.

C. Because page 2 has fewer tokens.

D. Because metadata is deleted after each page.

After this, we'll improve the implementation with overlap and better boundary handling.
"""
"""
That output means your ingestion and paragraph-aware chunking pipeline worked properly—it is showing a summary table of how every file and page in your documents/ folder was split into chunks while preserving its source and page metadata.
Here is how to read every single row and column of that output:

1. What Each Column Means

• Source: The exact filename read from your documents/ folder (**document["metadata"] preserved "source").
• Page: The page number inside the PDF (1, 2), or N/A for .txt files (because plain text files don't have pages, so "page": None was formatted as "N/A").
• Chunk IDs: The index numbers (0, 1, 2...) generated by enumerate(chunks) for that specific page or text file.

2. Why Chunk IDs Reset to 0 on Every New Page

Notice that apextech_company_manual.pdf has 0, 1, 2 on Page 1, and then starts back at 0, 1 on Page 2:
• Because ingest_pdf returns one separate document dictionary per page, your for document in all_documents: loop runs once for Page 1 (creating 3 chunks: 0, 1, 2) and then runs fresh for Page 2 (creating 2 chunks: 0, 1).
• Why that's good: In a RAG application, you can cite the exact location to the user—for example: "Found in apextech_company_manual.pdf, Page 2, Chunk 1."

3. Breakdown of Your Specific Files

1. apextech_company_manual.pdf (Page 1): Had enough text to be split into 3 chunks (0, 1, 2) under your 200-token limit.
2. apextech_company_manual.pdf (Page 2): Had the remaining policies, which fit into 2 chunks (0, 1).
3. company_manual.pdf (Page 1): Was 1 page long and split into 2 chunks (0, 1).
4. employee_policy.txt (N/A): Was shorter than 200 tokens total, so the entire text file fit into 1 single chunk (0).
In total, your pipeline created 8 chunks (3 + 2 + 2 + 1 = 8) across 3 files!
"""
"""
1. Chunk distribution
8 chunks
Total chunks created across all three documents
apextech_company_manual.pdf


4

183 + 133 + 155 + 199 (page 1 and 2) tokens

company_manual.pdf


2

188 + 108 tokens

employee_policy.txt


1

62 tokens


Your chunking logic is behaving as intended.
2. What I particularly like about this output
Look at apextech_company_manual.pdf.
- Chunk 0 contains the introduction and Working Hours.
- Chunk 1 contains Remote Work and Annual Leave.
- Chunk 2 contains Leave Requests and Password Security.
- Chunk 3 contains Data Confidentiality, Device Usage and Expense Reimbursement.
- Chunk 4 contains Code of Conduct and Support & Escalation.
Actually, your output has four chunks for this PDF, with chunk IDs 0–3. The content is grouped sensibly, and the page metadata is preserved.

Also notice:

Page-level metadata is working correctly.
Source	Page	Chunk IDs
apextech_company_manual.pdf	1	0, 1, 2
apextech_company_manual.pdf	2	0, 1
company_manual.pdf	1	0, 1
employee_policy.txt	N/A	0

One subtlety: your chunk IDs restart on page 2 because PDF ingestion creates a separate document record for each page. That's not an error.
3. One important limitation to understand
Your paragraph-aware implementation currently uses a maximum of 200 tokens, but it doesn't use overlap.

For example, if a policy explanation is split because it exceeds 200 tokens, the two resulting chunks don't share any text.

This can cause context loss at the boundary.

We'll improve this later.
4. Important RAG observation: conflicting information
You now have two documents containing different leave policies:
Source	Annual leave
apextech_company_manual.pdf	24 days
company_manual.pdf	24 days
employee_policy.txt	20 days

This is an excellent example of why RAG systems must preserve source information. The system should not silently combine conflicting policies or assume that one document overrides another.
5. Knowledge check
Before we proceed, answer this:

Your new PDF has two pages. Page 1 produces three chunks and page 2 produces one chunk.

Why does chunk_id restart at 0 on page 2?

A. Because the PDF reader resets the entire Python program.

B. Because each PDF page is processed as a separate document record, and 
enumerate() starts at 0 for each record.

C. Because page 2 has fewer tokens.

D. Because metadata is deleted after each page.

After this, we'll improve the implementation with overlap and better boundary handling.
"""
"""
Exactly!

Here's the execution flow:
1. ingest_pdf() reads the PDF page by page.
2. Each page becomes a separate dictionary in documents.
3. The outer for document in all_documents loop processes each page independently.
4. chunk_document() creates chunks for that page.
5. enumerate(chunks) starts from 0 for each page.
For example:
"""
"""
For example:
PDF Page 1 → Chunk 0, Chunk 1, Chunk 2
PDF Page 2 → Chunk 0, Chunk 1
This is intentional because each chunk retains its page number in metadata.
Project 34.2 — Completed
You've now implemented two chunking approaches:
- Fixed-size token chunking
- Paragraph-aware chunking
Next: Project 34.3 — Chunk overlap with paragraph-aware chunking
We'll improve the current implementation so that adjacent chunks share some context, while still trying to preserve paragraph boundaries.

This will bring us closer to how practical RAG ingestion pipelines are designed.

One final housekeeping step: Keep both earlier scripts unchanged. We'll create a new file named:

04_python_engineering/34_paragraph_chunking_overlap.py

Ready to implement it?
"""