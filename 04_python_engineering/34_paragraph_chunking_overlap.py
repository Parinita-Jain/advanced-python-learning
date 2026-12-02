"""
Great. Let's build on your existing paragraph-aware chunking implementation.
Project 34.3 — Paragraph-Aware Chunking with Overlap
In Project 34.2, we grouped paragraphs into chunks, but we didn't include overlap.

Now we'll add overlap so that adjacent chunks retain some shared context.
1. Understand what we want to achieve
Suppose a document contains these paragraphs:

1. Understand what we want to achieve
Suppose a document contains these paragraphs:
Paragraph 1: Working Hours
Paragraph 2: Remote Work Policy
Paragraph 3: Annual Leave
Paragraph 4: Leave Requests
Paragraph 5: Password Security


Assume the maximum chunk size is 200 tokens.

Without overlap:
Chunk 1
Paragraph 1
Paragraph 2
Paragraph 3

Chunk 2
Paragraph 4
Paragraph 5

With overlap, we try to carry the last paragraph of Chunk 1 into Chunk 2:
Chunk 1
Paragraph 1
Paragraph 2
Paragraph 3

Chunk 2
Paragraph 3 — repeated
Paragraph 4
Paragraph 5
Blue indicates overlapping content.
This preserves context between chunks.

Important: Unlike fixed-size chunking, paragraph-aware overlap is approximate. We will preserve complete paragraphs where possible, so the actual overlap may not be exactly 100 tokens.
2. Create a new file
Create:

04_python_engineering/34_paragraph_chunking_overlap.py

Keep your previous two scripts unchanged.
"""


from pathlib import Path
from pypdf import PdfReader
import tiktoken
import re


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCUMENTS_FOLDER = PROJECT_ROOT / "documents"

encoding = tiktoken.get_encoding("cl100k_base")

CHUNK_SIZE = 200
CHUNK_OVERLAP = 50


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

            # Retain trailing paragraphs for overlap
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
4. What changed in the code?
The important new section is:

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

"""

"""
Here's what it does:
1. Starts from the last paragraph of the previous chunk.
2. Counts its tokens.
3. Checks whether it fits within the overlap budget of 50 tokens.
4. If it fits, retains it.
5. Continues backwards until the next paragraph would exceed the overlap budget.
6. Adds those retained paragraphs to the next chunk.
The new chunk therefore begins with some content from the previous chunk.

One limitation: If a paragraph itself exceeds 50 tokens, this implementation won't 
partially retain it for overlap. Also, an unusually large overlap paragraph can cause a 
chunk to exceed the 200-token target. We'll improve these edge cases later.

"""

r"""
(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python .\04_python_engineering\34_paragraph_chunking_overlap.py
Total chunks created: 8

-----------------------------
Metadata: {'source': 'apextech_company_manual.pdf', 'file_type': 'pdf', 'page': 1, 'chunk_id': 0}
Token count: 183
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

-----------------------------
Metadata: {'source': 'apextech_company_manual.pdf', 'file_type': 'pdf', 'page': 1, 'chunk_id': 1}
Token count: 133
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

-----------------------------
Metadata: {'source': 'apextech_company_manual.pdf', 'file_type': 'pdf', 'page': 1, 'chunk_id': 2}
Token count: 155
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

-----------------------------
Metadata: {'source': 'apextech_company_manual.pdf', 'file_type': 'pdf', 'page': 2, 'chunk_id': 0}
Token count: 199
Text:
6. Data Confidentiality
Proprietary source code, customer databases, financial records, and internal strategy documents
are strictly confidential and must never be uploaded to unauthorized personal cloud drives or public
generative AI websites. Employees must use only approved enterprise AI endpoints with zero-data-
retention agreements enabled when processing company or client data.

7. Device Usage
Company-issued laptops and mobile devices must have full-disk encryption enabled and must be
locked immediately whenever left unattended in the office, at home, or while traveling. Installing
unapproved third-party browser extensions, pirated software, or personal file-sharing utilities on
corporate hardware is strictly prohibited.

8. Expense Reimbursement
Approved business travel, client meal, and conference registration receipts must be itemized and
uploaded to the finance portal within 15 calendar days of the expense date. Claims submitted
without original GST invoices or missing manager pre-approval for expenses above ₹5,000 will be
returned unpaid.

-----------------------------
Metadata: {'source': 'apextech_company_manual.pdf', 'file_type': 'pdf', 'page': 2, 'chunk_id': 1}
Token count: 164
Text:
9. Code of Conduct
All team members must maintain a respectful, professional, and inclusive workplace free from
harassment, discrimination, or retaliation of any kind. Conflicts of interest, including external
consulting engagements or vendor relationships, must be disclosed in writing to the Compliance
Officer prior to acceptance.

10. Support & Escalation
For technical troubleshooting, software access requests, or suspected phishing incidents, contact
the IT Helpdesk immediately at helpdesk@apextech.example.com. For leave balances, payroll
queries, or workplace policy escalations, contact Human Resources at hr@apextech.example.com
or raise a confidential ticket via the internal portal.
ApexTech Solutions Pvt. Ltd. • Internal Policy Document • Unauthorized external distribution is prohibited. 
Page 2 of 2

-----------------------------
Metadata: {'source': 'company_manual.pdf', 'file_type': 'pdf', 'page': 1, 'chunk_id': 0}
Token count: 188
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
documents must never be uploaded to unauthorized external cloud drives or 
public AI tools.

-----------------------------
Metadata: {'source': 'company_manual.pdf', 'file_type': 'pdf', 'page': 1, 'chunk_id': 1}
Token count: 142
Text:
6. Data Confidentiality: Proprietary source code, client records, and internal 
documents must never be uploaded to unauthorized external cloud drives or 
public AI tools.

7. Device Usage: Company-issued laptops must remain encrypted and locked 
whenever unattended, both in the office and while traveling.

8. Expense Reimbursement: Business travel and client meal receipts must be 
uploaded to the finance portal within 15 days of the expense date.

9. Code of Conduct: All team members must maintain a respectful, inclusive 
workplace free from harassment or discrimination.

10. Support & Escalation: For IT assistance or policy questions, contact 
helpdesk@example.com or hr@example.com.

-----------------------------
Metadata: {'source': 'employee_policy.txt', 'file_type': 'txt', 'page': None, 'chunk_id': 0}
Token count: 62
Text:
Employee Leave Policy

Employees are entitled to 20 days of paid leave per year.

Employees must submit leave requests at least three working days in advance.

Emergency leave may be approved by the reporting manager.

Unused leave may be carried forward according to company policy.

Employees should contact the HR department for leave-related queries.

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""

"""
Compare its output with Project 34.2.

Look for:
- Repeated paragraphs between adjacent chunks.
- Preserved source and page metadata.
- Token counts.
- Whether the chunks remain within the intended size.
6. Knowledge check
Suppose the previous chunk ends with a paragraph containing 40 tokens.

Your overlap target is 50 tokens.

What happens when we create the next chunk?

A. The entire previous chunk is copied.

B. The 40-token paragraph is retained at the beginning of the next chunk.

C. Nothing is carried forward.

D. The paragraph is split into two halves.

Run the script first and share your output. Then answer the question.
"""
"""
If the previous chunk ends with a paragraph containing 40 tokens and our overlap target is 50 tokens:
- The paragraph fits within the overlap budget.
- We retain all 40 tokens.
- The next chunk starts with that paragraph.
- The remaining 10 tokens of the overlap budget are unused.
Remember, paragraph-aware overlap preserves complete paragraphs where possible. Therefore, the overlap doesn't always equal exactly 50 tokens.
One important distinction
Fixed-size overlap	Paragraph-aware overlap
Can overlap exactly 50 tokens	May overlap fewer or more than 50 tokens
Can split a sentence	Tries to preserve complete paragraphs
Token-based boundary	Paragraph-based boundary
Next step
Have you run 34_paragraph_chunking_overlap.py and checked its output?

If yes, share it. I want to verify that the repeated paragraphs appear correctly and that the metadata remains 
intact before we move to the next project.
"""

"""
Your output is interesting. The program ran successfully and retained all metadata, but the overlap logic did not behave as expected for every document. Let's examine why.
1. What happened?
Compare the two chunks from company_manual.pdf.

Chunk 0 ends with:
6. Data Confidentiality: Proprietary source code, client records, and internal
documents must never be uploaded to unauthorized external cloud drives or
public AI tools.
Chunk 1 begins with:
6. Data Confidentiality: Proprietary source code, client records, and internal
documents must never be uploaded to unauthorized external cloud drives or
public AI tools.
Overlap working
Here, the entire Data Confidentiality paragraph is repeated.

However, notice that the other PDF, apextech_company_manual.pdf, doesn't show any repeated paragraphs.
2. Why didn't every document show overlap?
Look at the implementation:
if overlap_token_count + previous_tokens > CHUNK_OVERLAP:    break
Your overlap target is 50 tokens.

The program only retains a complete paragraph if it fits within that 50-token budget.

For example:
- Previous paragraph = 40 tokens → retained.
- Previous paragraph = 60 tokens → not retained.
- Previous paragraph = 80 tokens → not retained.
If the last paragraph contains more than 50 tokens, the program stops searching backwards. It doesn't attempt to split that paragraph to achieve partial overlap.

That's why overlap is not guaranteed between every pair of chunks.
3. Another important observation
Your new PDF has page-level chunking.

For example:
Page 1 → Chunk 0, 1, 2
Page 2 → Chunk 0, 1
Overlap is calculated independently for each page. It does not carry text from the end of page 1 into page 2.

This is a design choice in our current implementation, not a universal requirement of RAG systems.
4. One improvement we should make later
There is an edge case in the current code: a long paragraph is split into pieces without overlap, and the last piece is not carried into the next paragraph's chunk.

We'll improve this when we build a more robust chunker.

For now, I don't want to introduce too many changes simultaneously.
Project 34.3 — Completed
You've now understood and implemented:
1. Fixed-size token chunking.
2. Paragraph-aware chunking.
3. Paragraph-aware chunking with overlap.
4. Source and page metadata preservation.
5. Independent chunking of documents and PDF pages.
Knowledge check
Suppose the previous chunk ends with a paragraph containing 80 tokens.

Our overlap target is 50 tokens.

What does our current implementation do?

A. Retains all 80 tokens.

B. Retains exactly 50 tokens from the paragraph.

C. Does not retain that paragraph because it exceeds the overlap budget.

D. Copies the entire previous chunk.
"""

"""
Exactly!

Our current implementation checks whether the entire paragraph fits within the overlap budget.

Since:
\[
80 > 50
\]
It doesn't retain that paragraph.

It also doesn't attempt to retain just 50 tokens from it. That's a limitation of our current paragraph-aware overlap approach.
Quick revision of Project 34
Technique	What it does
Fixed-size chunking	Splits text by token count
Overlapping chunking	Repeats some content between chunks
Paragraph-aware chunking	Tries to preserve complete paragraphs
Paragraph-aware overlap	Repeats complete paragraphs where possible
Stage 34 completed
Next: Project 35 — Embeddings
This is where we move from preparing documents to making them searchable by meaning.

We'll cover:
1. What embeddings are.
2. How text becomes numerical vectors.
3. How semantically similar sentences get similar representations.
4. Generate embeddings using Python.
5. Compare sentences using cosine similarity.
We'll use Hugging Face embedding models and Python.

Before starting: Keep all three Project 34 scripts. 
They demonstrate different chunking strategies and will be useful when we build the 
complete RAG pipeline.
"""
"""
Project 35: Text Embeddings
We'll now move from chunking to embeddings, a key step in semantic RAG.
1. What are embeddings?
An embedding converts text into a list of numbers (a vector) that represents its meaning.

For example:
- "The employee can work from home."
- "Staff members are allowed to work remotely."
Although the wording differs, the meanings are similar. A good embedding model should produce vectors that are relatively close to each other.

Compare that with:

- "The company provides medical insurance."

This has a different meaning, so its vector should generally be farther away.
Conceptual illustration

These are illustrative positions, not actual embedding values.
Close vectors
Similar meaning

Distant vector
Different meaning


In reality, embedding models typically produce hundreds or thousands of dimensions. We'll use a model that produces 384 numbers per sentence.
2. Set up the project
We'll use the sentence-transformers Python library and the model all-MiniLM-L6-v2.

In your activated terminal, from the project root, run:

uv add sentence-transformers


The first run will download the model, so it may take some time and require an internet connection.
3. Create the Python file
Create:

04_python_engineering/35_text_embeddings.py

Paste this complete code:
"""