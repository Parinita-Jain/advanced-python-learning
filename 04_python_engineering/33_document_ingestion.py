from pathlib import Path
from pypdf import PdfReader


# Locate the documents folder
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS_FOLDER = PROJECT_ROOT / "documents"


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


def main():

    all_documents = []

    if not DOCUMENTS_FOLDER.exists():
        raise FileNotFoundError(
            f"Documents folder not found: {DOCUMENTS_FOLDER}"
        )

    for file_path in DOCUMENTS_FOLDER.iterdir():

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() == ".txt":
            documents = ingest_txt(file_path)

        elif file_path.suffix.lower() == ".pdf":
            documents = ingest_pdf(file_path)

        else:
            print(f"Skipping unsupported file: {file_path.name}")
            continue

        all_documents.extend(documents)

        print(f"\nProcessed: {file_path.name}")
        print(f"Extracted records: {len(documents)}")

    print("\nTotal extracted records:", len(all_documents))

    for document in all_documents:

        print("\nMetadata:", document["metadata"])
        print("Extracted text:")
        print(document["text"][:300])


if __name__ == "__main__":
    main()


r"""

7. Run the program
From your project root:
python .\04_python_engineering\33_document_ingestion.py
Expected output for your sample TXT file:
Processed: employee_policy.txt
Extracted records: 1

Total extracted records: 1

Metadata: {
    'source': 'employee_policy.txt',
    'file_type': 'txt',
    'page': None
}

Extracted text:
Employee Leave Policy

Employees are entitled to 20 days of paid leave per year.

Actual output -

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python .\04_python_engineering\33_document_ingestion.py

Processed: company_manual.pdf
Extracted records: 1

Processed: employee_policy.txt
Extracted records: 1

Total extracted records: 2

Metadata: {'source': 'company_manual.pdf', 'file_type': 'pdf', 'page': 1}
Extracted text:
ApexTech Solutions — Employee Handbook & IT Security Policy 
1. Working Hours: Standard office hours are Monday through Friday, 9:30 AM 
to 6:30 PM IST, with a 45-minute lunch break. 
2. Remote Work Policy: Full-time employees are permitted up to two remote 
workdays per week with prior manager appr

Metadata: {'source': 'employee_policy.txt', 'file_type': 'txt', 'page': None}
Extracted text:
Employee Leave Policy

Employees are entitled to 20 days of paid leave per year.

Employees must submit leave requests at least three working days in advance.

Emergency leave may be approved by the reporting manager.

Unused leave may be carried forward according to company policy.

Employees shoul

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
...
If you add a PDF, the program extracts each non-empty page separately.
8. Understand the output
Notice this structure:
{    "text": "Employees are entitled to 20 days...",    "metadata": {        "source": "employee_policy.txt",        "file_type": "txt",        "page": None    }}
This is important for RAG.
- text: Actual content extracted from the document.
- source: Original filename.
- file_type: Document format.
- page: Original PDF page number, where applicable.
Why preserve metadata?

Suppose a user asks a question and the answer comes from page 12 of an employee handbook.

Our RAG application can eventually identify the source document and page number,
 making citations possible.

Important: At this stage, we have only extracted text. 
We have not created embeddings, stored anything in ChromaDB or queried an LLM.
9. Small knowledge check
Suppose a PDF contains 50 pages.

Our ingestion program extracts the text from each page and stores the page number in metadata.

Why is preserving the page number useful in a RAG application?

A. It increases the LLM's context window.

B. It helps identify the original source location of retrieved information.

C. It automatically creates embeddings.

D. It improves the PDF's resolution.

Run Project 33.1 and answer this question. Once it works, we'll move to Project 34 — Document Chunking, 
where we'll learn chunk size, chunk overlap, separators and how to split documents effectively for RAG.
"""
r"""
PROJECT_ROOT = Path(__file__).resolve().parents[1] gives you the exact folder path two levels above the Python script currently running—which is typically your main project root folder when your script lives inside a subfolder.
Here is what each piece of that line does, step-by-step:

1. __file__ (Current File's Path)

• Represents the path of the .py file currently executing.
• Example: 04_python_engineering/32_rag_app.py

2. .resolve() (Full Absolute Path)

• Converts that relative path into a clean, complete absolute path from your drive root (and resolves any shortcuts/symlinks).
• Example: C:\Users\hp\Documents\Austria\Advanced_python_learning\04_python_engineering\32_rag_app.py

3. .parents[1] (Climbing Up the Folder Tree)

.parents is a list of all parent folders moving upward from the file:
• .parents[0] (1 level up — the folder containing the script):
C:\Users\hp\Documents\Austria\Advanced_python_learning\04_python_engineering
• .parents[1] (2 levels up — your main project root):
C:\Users\hp\Documents\Austria\Advanced_python_learning

"""

r"""
if text.strip(): acts as a filter to skip blank, whitespace-only, or scanned image pages so you don't store empty junk in your RAG database.
Here is why that single line is essential when ingesting PDFs:

1. What .strip() Does

• .strip() removes all invisible whitespace characters from the start and end of a string—including spaces (" "), newlines ("\n"), and tabs ("\t").
• Example: If a PDF page has no real words and only contains line breaks ("\n\n   \n"), calling .strip() turns it into an empty string "".
• In Python, an empty string "" counts as False (bool("") == False), so if text.strip(): skips it!

"""
"""
Let's examine what happened and connect it to your actual ApexTech PDF.
1. Understanding your output
Your program processed two files:
File	Extracted records	Metadata
company_manual.pdf	1	Page 1
employee_policy.txt	1	Page None
Total	2	
The important observation is that your PDF contains one page, so the program created one record for that page.

Your PDF contains ten policy sections:
- Working Hours
- Remote Work Policy
- Annual Leave
- Leave Requests
- Password Security
- Data Confidentiality
- Device Usage
- Expense Reimbursement
- Code of Conduct
- Support & Escalation
All ten sections are currently part of one extracted text record.

This is perfectly fine for document ingestion, but it introduces a problem for RAG.
2. Why can't we directly send this entire document to the LLM?
Imagine a user asks:

"What is the password policy?"

Our current ingestion program gives us the entire document as one record.

That means the retrieved record could contain all ten policies, even though only one section is relevant.

This creates three problems:
1. Unnecessary context: We send irrelevant information to the LLM.
2. Retrieval quality: Finding the precise relevant information becomes harder.
3. Token consumption: More text consumes more input tokens.
This is why we need document chunking.
3. What should happen next?
Instead of storing all ten policies as one record, we can split them into smaller chunks.

For example:
Before chunking
company_manual.pdf — Page 1

All ten policies in one large text block.
After chunking
Chunk 1

Working Hours
Chunk 2

Remote Work Policy
Chunk 3

Annual Leave
Chunk 4

Leave Requests
Chunk 5

Password Security
Chunk 6

Data Confidentiality
Chunk 7

Device Usage
Chunk 8

Expense Reimbursement
Chunk 9

Code of Conduct
Chunk 10

Support & Escalation
Illustrative section-based chunks. We'll implement actual chunking strategies next.
Now, if someone asks about password security, the retrieval system can identify the chunk containing the password policy rather than returning the entire handbook.
4. One important distinction: Chunking strategies
There are several ways to split documents:
Strategy	How it works
Fixed-size chunking	Splits text after a specified number of characters or tokens
Sentence-based chunking	Splits at sentence boundaries
Recursive chunking	Tries preferred separators in sequence
Semantic chunking	Splits based on changes in meaning
Structure-based chunking	Uses headings, paragraphs or sections
We'll learn these progressively.
Project 34.1 — Understanding Fixed-Size Chunking
Before writing code, let's understand one important concept: chunk size and chunk overlap.

Suppose we have this text:
A B C D E F G H I J
If we choose a chunk size of 4 and overlap of 1:
Chunk 1
A
B
C
D
Chunk 2
D
E
F
G
Chunk 3
G
H
I
J
D and G are repeated to provide context between adjacent chunks.
The overlap helps avoid losing context when an important sentence or idea falls near a chunk boundary.
Knowledge check
Suppose you set:
- Chunk size = 500 tokens
- Chunk overlap = 100 tokens
How many new tokens does each subsequent full chunk introduce?

A. 100 tokens

B. 400 tokens

C. 500 tokens

D. 600 tokens

Answer this first. Then we'll implement fixed-size chunking using your actual company_manual.pdf and inspect the resulting chunks.
"""
"""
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