
class SimilaritySearch:

    def search(self, query):
        return f"Similarity search for: {query}"


class KeywordSearch:

    def search(self, query):
        return f"Keyword search for: {query}"


class HybridSearch:

    def search(self, query):
        return f"Hybrid search for: {query}"


# Main application function
def retrieve_documents(strategy, query):
    return strategy.search(query)


# Select different strategies
similarity = SimilaritySearch()
keyword = KeywordSearch()
hybrid = HybridSearch()

print(retrieve_documents(similarity, "What is RAG?"))
print(retrieve_documents(keyword, "What is RAG?"))
print(retrieve_documents(hybrid, "What is RAG?"))

r"""
Step 2. Run it
python .\04_python_engineering\31_strategy_pattern.py


Expected output:
Similarity search for: What is RAG?
Keyword search for: What is RAG?
Hybrid search for: What is RAG?


Understand the concept
The retrieve_documents() function doesn't need to know how each search strategy works.

It simply calls:
strategy.search(query)



We can change the strategy without changing the main function.
"""
r"""

We can change the strategy without changing the main function.

This is particularly useful in RAG applications. You could switch between similarity, 
keyword and hybrid retrieval without rewriting the main retrieval pipeline.
Project 31.4 — Observer Pattern
This is our final design pattern.

Objective: Understand how one object can notify multiple other objects when an event occurs.

Imagine your AI application has these components:
- Logger — records events.
- EmailNotifier — sends notifications.
- Dashboard — updates application status.
When an event occurs, all three should be notified.
Step 1. Create the file
04_python_engineering/31_observer_pattern.py

"""