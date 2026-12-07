
evaluation_dataset = [
    {
        "question": "How often should employees change their passwords?",
        "expected_keywords": ["90 days", "MFA"],
        "expected_source": "apextech_company_manual.pdf",
    },
    {
        "question": "How many days can employees work remotely?",
        "expected_keywords": ["two days", "manager approval"],
        "expected_source": "apextech_company_manual.pdf",
    },
    {
        "question": "How many annual paid leave days are available?",
        "expected_keywords": ["24 days"],
        "expected_source": "apextech_company_manual.pdf",
    },
    {
        "question": "When should business travel receipts be submitted?",
        "expected_keywords": ["15 days"],
        "expected_source": "apextech_company_manual.pdf",
    },
    {
        "question": "What is the maternity leave policy?",
        "expected_keywords": [],
        "expected_source": None,
    },
]


def main():
    print("RAG Evaluation Dataset")
    print("=" * 50)

    for index, item in enumerate(evaluation_dataset, start=1):
        print(f"\nTest {index}")
        print("Question:", item["question"])
        print("Expected keywords:", item["expected_keywords"])
        print("Expected source:", item["expected_source"])

    print("\nTotal test questions:", len(evaluation_dataset))


if __name__ == "__main__":
    main()

r"""
Note: This is an initial teaching dataset, not a complete ground-truth benchmark. 
The source expectations are based on the ApexTech manual; we will keep the conflicting employee_policy.txt 
information in mind rather than treating the two documents as automatically consistent.
3. Run it
python .\04_python_engineering\38_rag_evaluation_dataset.py
You should see five test questions.
Why are we doing this?
Later, we'll run these same questions through your retriever and measure:
- Whether it retrieves the expected source.
- Whether irrelevant documents are retrieved.
- Whether relevant documents are missed.
- Whether it correctly returns no results when appropriate.
Your task: Create the file, run it and share the output. Then we'll connect this dataset to your 
existing ChromaDB retriever—without making any Groq calls.
"""

"""

Your evaluation dataset is working correctly. We now have five fixed test questions that we can reuse to compare retrieval performance.

One important point: these expected keywords and sources act as our ground truth. We'll use them to judge the retriever, rather than judging retrieval by whether the LLM produces a convincing answer.
Exercise 2 — Connect the evaluation dataset to ChromaDB
Now we'll test whether ChromaDB retrieves the expected documents.

Create another file:

04_python_engineering/38_rag_retrieval_evaluation.py

We'll reuse your existing ChromaDB collection, company_policy_chunks, and the same embedding model.
"""