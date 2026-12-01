import tiktoken

# Load the tokenizer
encoding = tiktoken.get_encoding("cl100k_base")

text = "I love learning Python and Generative AI."

# Convert text into token IDs
tokens = encoding.encode(text)

print("Original text:", text)
print("Token IDs:", tokens)
print("Number of tokens:", len(tokens))

# Convert token IDs back into text
decoded_text = encoding.decode(tokens)

print("Decoded text:", decoded_text)

#addon

prompt = "Explain Retrieval Augmented Generation in simple terms."

prompt_tokens = encoding.encode(prompt)

print("\nPrompt:", prompt)
print("Prompt token count:", len(prompt_tokens))

context_window = 8000
output_limit = 2000

available_input = context_window - output_limit

print("Maximum input tokens:", available_input)
print("Remaining output capacity:", context_window - len(prompt_tokens))

r"""
Step 4. Run it
python .\04_python_engineering\32_tokenization.py

The 7,992 is simply the maximum number of tokens the AI is allowed to use for its answer before it hits the model's hard memory wall (8,000) and gets forcibly cut off.
Think of the 8,000 context window like a bucket that holds 8,000 drops of water:
1. Your prompt pours 8 drops into the bucket ("Explain Retrieval Augmented Generation...").
2. There is now empty space for 7,992 drops (8,000 - 8 = 7,992) left in the bucket.

What Happens With That 7,992 Space?

• If the AI writes a short answer (say, 150 tokens): It uses 150 of those 7,992 spots, finishes its answer naturally, and the remaining 7,842 spots simply go unused (you are not charged for unused space—only for the 8 input + 150 output tokens actually used).
• If the AI tries to write an essay longer than 7,992 tokens: Once it generates token #7,992, the bucket overflows (8 + 7,992 = 8,000), and the API immediately stops generating—cutting the AI's reply off mid-sentence (finish_reason="length").
• In a RAG app, you fill part of that 7,992 space before sending: Instead of leaving all 7,992 spots empty for the AI's reply, you normally pack retrieved document chunks (e.g., 4,000 tokens of PDF text) into that remaining space so the AI has context to read, still leaving ~3,992 tokens for the AI to write its answer.

One important distinction: The context window is the total capacity for input and output, whereas the maximum output token limit is a separate model/API constraint. The effective output allowance is whichever limit is smaller.


Summary Formula

\(\text{Effective\ Output\ Allowance}=\min (\text{Context\ Window}-\text{Input\ Tokens},\ \text{Max\ Output\ Limit})\)
In short: Input squeezes output, and Max Output caps output—whichever ceiling the AI hits first stops the response.


You'll see:
- Original sentence.
- Numerical token IDs.
- Total token count.
- Decoded sentence.
The exact token IDs and count depend on the tokenizer.
32.4 — Why are tokens important?
Tokens directly affect several aspects of LLM applications:
Concept	Why tokens matter
API cost	Many LLM APIs charge based on input/output tokens
Context window	Models have limits on how many tokens they can process
Prompt engineering	Longer prompts consume more tokens
RAG chunking	Documents are often split based on token counts
Generation	Models generate output token by token

• Think of "cl100k_base" as a massive secret codebook containing ~100,000 
common words, word fragments, spaces, and punctuation marks—each assigned a unique ID number.
• Different AI models use different codebooks (cl100k_base is used by GPT-4, 
GPT-3.5-turbo, and OpenAI's embedding models; newer models like GPT-4o use o200k_base).


Knowledge check
Suppose an LLM has a context window of 8,000 tokens.

Your prompt contains 7,000 tokens, and the model is expected to generate 2,000 tokens.

What is the problem?

A. No problem; input and output have separate context windows.

B. Total tokens would be 9,000, exceeding the 8,000-token context limit.

C. The model will automatically convert tokens into characters.

D. Token count only applies to the generated response.

"""
r"""
The correct answer is B. Total tokens would be 9,000, exceeding the 8,000-token context limit.
Understand the context window
The context window generally accommodates both input and output tokens.
\[
7,000 + 2,000 = 9,000
\]

But the model's limit is 8,000 tokens.

Therefore, the request exceeds the available context capacity.

Important: Input tokens can include the system instructions, conversation history, retrieved RAG documents and your latest prompt—not just the question you type.
Practical RAG example
Suppose your RAG application retrieves documents containing 6,000 tokens.

Your prompt and instructions consume another 1,500 tokens, and you want 1,000 tokens for the answer.

Total:
\[
6,000 + 1,500 + 1,000 = 8,500
\]

This exceeds an 8,000-token context window.

You would need to reduce the retrieved content, shorten the prompt or reserve less output space.

Next knowledge check
If a RAG application retrieves 4,000 tokens of documents, 
uses 1,000 tokens for instructions and conversation history, 
and reserves 2,000 tokens for output, what is the total token requirement?

A. 5,000

B. 6,000

C. 7,000

D. 8,000
"""

"""
Let's interpret your results.
1. Tokenization result
Your sentence:
I love learning Python and Generative AI.


Produced:
[40, 3021, 6975, 13325, 323, 2672, 1413, 15592, 13]



9 tokens
Notice that the sentence has 7 words (excluding punctuation), but the tokenizer produced 9 tokens.

This demonstrates an important point: token count is not the same as word count.

Also, the token IDs are numerical representations used by the model. They aren't word numbers or dictionary indexes in the ordinary sense.
2. Prompt token count
Your second experiment produced:
Prompt token count: 11
Maximum input tokens: 6000
Remaining output capacity: 7989


Let's verify:
- Context window = 8,000
- Reserved output = 2,000
- Maximum input = 6,000
- Actual input = 11
Remaining capacity based on your calculation:

8000 - 11 = 7989

Your calculation is correct.

One distinction: this is a simplified calculation. In an actual API request, system instructions, message formatting and conversation history also consume input tokens. The model's separate maximum output limit must also be respected.
3. Project 32.7 — How does an LLM generate text?
Now let's understand the most fundamental mechanism behind an LLM.

An LLM generates text by repeatedly predicting the next token based on the tokens that came before it.

For example, suppose the input is:

The capital of India is
The model might predict:
Possible next token	Illustrative probability
New	65%
Mumbai	15%
Delhi	10%
Other	10%
These probabilities are illustrative, not actual model outputs.

The model selects a next token, perhaps New, then continues predicting.
Illustrative generation sequence
The capital of India is
The capital of India is New
The capital of India is New Delhi
The capital of India is New Delhi.
This process is called autoregressive generation.

The model predicts one token at a time, appending each generated token to the sequence before predicting the next.
Knowledge check
Suppose an LLM receives:
I am learning
What does it generally do next?

A. Generates the entire answer simultaneously.

B. Predicts the next token based on the preceding context, then continues generating.

C. Searches Google for the next word.

D. Retrieves a matching sentence from its training dataset.

What is your answer?

One important clarification
The model doesn't simply choose the most probable word every time. Its token selection can be influenced by generation settings such as:
- Temperature: Controls randomness in token selection.
- Top-p: Restricts selection to a probability-based group of candidate tokens.
- Max output tokens: Limits the length of generated output.
We'll experiment with these shortly.
Project 32.8 — Understanding Temperature
Temperature influences how predictable or varied an LLM's responses can be.
Temperature	General behaviour
0	More deterministic, generally predictable
0.3	Relatively focused
0.7	More varied
1.0	Greater randomness
Above 1	Often more unpredictable
These are illustrative tendencies, not universal guarantees. Model and API implementations differ.
Knowledge check
Suppose you are building a RAG application that answers questions using retrieved company policy documents. You want consistent, factual answers rather than creative responses.

Which temperature would generally be a better starting point?

A. 0.1

B. 0.8

C. 1.5

D. 2.0

The correct answer is A. 0.1.

For a company policy RAG application, we generally want focused and consistent responses rather than creative variations.
Why?
Temperature	Behaviour
0.1	More predictable and focused
0.8	More variation and creativity
1.5	Much more unpredictable
2.0	Highly unpredictable, where supported

Practical recommendation: Start with temperature 0 or 0.1 for factual RAG responses. However, low temperature does not guarantee factual accuracy; retrieval quality and grounding are still essential.
One important distinction
Temperature does not change the model's knowledge or make it understand the question better. It influences how the model selects its next tokens.
Next experiment
We'll compare the effect of temperature using an actual LLM API, so you can observe the difference rather than just memorise the theory.

Before that, one question:

If temperature is increased, what generally happens?

A. Responses become more predictable.

B. Responses become more varied and potentially creative.

C. The model's context window increases.

D. The model retrieves more documents.

B. Responses become more varied and potentially creative.

Exactly. Increasing temperature generally makes token selection more varied.
Project 32.9 — Temperature experiment with an actual LLM
Let's now test this practically using an LLM API.

Since you've previously worked with Groq and its Llama models, we'll use Groq for this exercise.

Step 1. Install the library

uv add groq

"""

r"""
Groq is an ultra-fast AI inference platform that runs open-source LLMs (like Llama and OpenAI's open-weight gpt-oss models) on custom-built chips called LPUs (Language Processing Units).
(Note: Groq with a "q" is an AI speed/hardware platform—do not confuse it with Grok with a "k," which is Elon Musk's xAI chatbot.)

Why Developers Love Groq

• Blazing Speed: Instead of standard GPUs, Groq uses its own LPU chips designed specifically for text generation, often generating 500 to 1,000+ tokens per second—making responses feel nearly instantaneous.
• Generous Free Tier: You can create an API key and start testing models immediately without adding a credit card.
• OpenAI-Compatible: You can use the exact same openai Python library you already know—just swap the base_url and API key.

How to Get a Groq API Key (Free)

1. Go to the GroqCloud Console: Visit the GroqCloud API Keys page 
https://console.groq.com/keys
and sign up or log in
 using your Google account, GitHub, or email. Signed with itvedant email.

 Step 2. Set your API key
 Named :- learning-rag

If you already have a Groq API key, set it in your PowerShell session:
$env:GROQ_API_KEY="your_api_key"


1. Install python-dotenv
From your project root in the VS Code terminal:
uv add python-dotenv

Saving your Groq API key in a .env file is a good approach. It is safer and more convenient than putting the key directly in your Python code.

Let's do it step by step.
1. Install python-dotenv
From your project root in the VS Code terminal:
uv add python-dotenv


2. Create a .env file
Create it in your project root, alongside pyproject.toml.
advanced-python-learning/
│
├── .env
├── pyproject.toml
├── uv.lock
├── 04_python_engineering/


Inside .env, add:
GROQ_API_KEY=your_actual_groq_api_key


Don't put quotes around the key.
2. Create a .env file
Create it in your project root, alongside pyproject.toml.
advanced-python-learning/
│
├── .env
├── pyproject.toml
├── uv.lock
├── 04_python_engineering/


Inside .env, add:
GROQ_API_KEY=your_actual_groq_api_key


Don't put quotes around the key.

Don't hardcode your API key in Python files or commit it to GitHub.

Step 3. Create

04_python_engineering/32_temperature.py

Step 4. Run
python .\04_python_engineering\32_temperature.py


You should receive three responses to the same prompt.
What to observe
- At 0.1: Responses will generally be more focused.
- At 0.7: Responses may show more variation.
- At 1.2: Responses may be more creative or unpredictable.
The outputs won't necessarily differ every time, even at different temperatures.

Note: The model availability and API parameters should be checked against your current Groq account. If the model is unavailable, share the error and we'll adjust.

Once you've run it, share the three responses. We'll then cover Top-p, followed by Transformers and the Attention mechanism.

"""

"""
Next: Project 32.5 — Understanding token limits practically
Let's extend our tokenization experiment.

Add this to 32_tokenization.py:
"""

