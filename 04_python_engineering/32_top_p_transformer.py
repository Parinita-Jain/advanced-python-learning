import os
from dotenv import load_dotenv
from groq import Groq


def main():
    load_dotenv(override=True)

    api_key = os.getenv("GROQ_API_KEY")

    #print("API key loaded:", bool(api_key))
    #print("API key length:", len(api_key) if api_key else 0)

    if not api_key:
        raise ValueError("GROQ_API_KEY not found in .env file")

    client = Groq(api_key=api_key)

    prompt = "Write a short, interesting description of artificial intelligence."

    top_p_values = [0.1, 0.5, 1.0]

    for top_p in top_p_values:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            top_p=top_p,
            max_completion_tokens=100
        )

        print(f"\nTop-p: {top_p}")
        print(response.choices[0].message.content)


if __name__ == "__main__":
    main()

r"""
Run:
python .\04_python_engineering\32_top_p.py


What to observe
- top_p = 0.1: Narrower candidate selection.
- top_p = 0.5: Moderate candidate selection.
- top_p = 1.0: No probability-based filtering.
Keep temperature fixed at 0.7 so that we isolate the effect of Top-p.

One caution: Different responses are not guaranteed, and the precise behaviour depends on the model.

Run it and share your output. We'll then move to Transformers and Attention—the foundations of modern LLMs.
"""

r"""
(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python .\04_python_engineering\32_top_p.py

Top-p: 0.1
Artificial intelligence is the art of teaching machines to think, 
learn, and adapt like a curious child discovering the world. 
It blends mathematics, data, and a dash of imagination to turn raw information into patterns, 
predictions, and decisions—often

Top-p: 0.5
Artificial intelligence is the art of teaching machines to think, learn, and 
adapt—much like a digital apprentice that watches the world, spots patterns, and 
then crafts its own solutions. It blends mathematics, neuroscience, and a dash of imagination to 
turn raw data into insight, enabling computers

Top-p: 1.0
Artificial intelligence is the art of teaching machines to think, learn, and create—much like a 
digital apprentice that watches the world, spots patterns, and then crafts its own solutions. 
Imagine a curious child who never sleeps, absorbing data from every corner of the internet, 
then using that knowledge to translate languages, diagnose diseases, compose

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""

"""
1. Let's interpret your results
Top-p = 0.1
Narrow candidate selection
- More restricted token selection.
- The response is relatively focused.
- It still produces a descriptive answer.

Top-p = 0.5
Moderate candidate selection
- More alternatives are available.
- The wording and examples change slightly.
- It introduces different concepts such as neuroscience.

Top-p = 1.0
Full candidate pool
- No probability-based filtering.
- More possible tokens remain eligible.
- The response explores a more elaborate description.

Notice something interesting: all three responses communicate essentially the same idea, but their wording and continuation differ.

Also, higher Top-p does not guarantee a longer or more creative response. 
Your experiment demonstrates a tendency, not a strict rule.
2. Important interview distinction
Remember this:
- Temperature: Controls the randomness of token selection.
- Top-p: Controls which candidate tokens are eligible for selection.
Both influence text generation, but they do so differently.
3. Knowledge check
Suppose you are developing a company-policy RAG application.

You want:
- Consistent answers.
- Less variation in wording.
- Responses grounded in retrieved documents.

Low temperature and a relatively restrictive Top-p are reasonable starting settings. 
Retrieval quality and grounding remain essential for factual accuracy.
"""

"""
After this, we'll move to Project 32.12 — Transformers Architecture, beginning with the Attention mechanism. 
This is one of the most important foundations for understanding LLMs.
"""

#==============================================================

"""

Great. Your Top-p experiment is complete. Let's move to one of the most important concepts in GenAI.
Project 32.12 — Understanding Transformers Architecture
Before studying RAG, LangChain or LangGraph in depth, you should understand how an LLM processes text.

We'll learn this in small steps.
1. What is a Transformer?
A Transformer is a neural network architecture introduced in the 2017 
research paper Attention Is All You Need.

It became the foundation for many modern language models, including GPT.

The image is an annotated diagram of the Transformer neural network architecture, showing how data flows from inputs to output probabilities across the Encoder (left) and Decoder (right).
Here is all the text written in the diagram, organized by section:

1. Left Side: Encoder Annotations (Bottom to Top)

• Encoder self-attention: tokens look at each other
(queries, keys, values are computed from encoder states)
• Feed-forward network: after taking information from other tokens, take a moment to think and process this information

2. Right Side: Decoder Annotations (Bottom to Top)

• Decoder self-attention (masked): tokens look at the previous tokens
(queries, keys, values are computed from decoder states)
• Decoder-encoder attention: target token looks at the source
(queries - from decoder states; keys and values from encoder states)
• Feed-forward network: after taking information from other tokens, take a moment to think and process this information

3. Top Left Annotation

• Residual connections and layer normalization (pointing to the five yellow Add & Norm blocks)

4. Core Architecture Block Labels

Encoder Stack (Left Tower — repeated Nx times):
• Inputs (bottom)
• Input Embedding
• Positional Encoding
• Multi-Head Attention
• Add & Norm
• Feed Forward
• Add & Norm
Decoder Stack (Right Tower — repeated Nx times):
• Outputs (shifted right) (bottom)
• Output Embedding
• Positional Encoding
• Masked Multi-Head Attention
• Add & Norm
• Multi-Head Attention
• Add & Norm
• Feed Forward
• Add & Norm
Final Output Head (Top Center):
• Linear
• Softmax
• Output Probabilities (top)
Would you like me to:
• Explain this Transformer diagram in plain English (like how it relates to tiktoken and LLMs such as GPT)
• Break down the difference between Encoder-only, Decoder-only (GPT), and Encoder-Decoder models

Think of the Transformer diagram as a team of two expert translators working together to translate a sentence from English to Hindi.
• The Encoder (Left Tower) is the Reader: Its only job is to read your input sentence 
and deeply understand its full meaning.
• The Decoder (Right Tower) is the Writer: Its job is to write out the answer, 
one word (token) at a time.
Here is how the data flows from bottom to top in plain English:

Step 1: Turning Words into Numbers with Order (The Bottom)

1. Input / Output Embedding: Remember tiktoken? First, words are turned into token numbers, 
and then into rich lists of numbers (vectors) that capture meaning 
(e.g., knowing "king" and "queen" are related).
2. Positional Encoding: Because the Transformer reads all words at once instead of 
one-by-one, it stamps a seat number onto every word so it knows "Dog bites man" means 
something very different from "Man bites dog."

Step 2: The Left Tower — The Reader (Encoder)

The Reader studies your input sentence in two repeating steps 
(Nx means it repeats this loop several times to understand deeper layers of meaning):
1. Multi-Head Attention ("Tokens look at each other"): Every word looks around at all the 
other words in the sentence to figure out context. For example, in "The animal didn't cross the 
street because it was too tired," attention helps the AI realize "it" refers to the animal, 
not the street.
2. Feed Forward ("Take a moment to think"): After gathering clues from neighboring words, 
each word pauses to digest and process what it just learned.
3. Add & Norm (The Safety Net): Keeps the original memory intact and prevents the math from 
getting wildly out of balance as information travels up the tower.

Step 3: The Right Tower — The Writer (Decoder)

Now the Writer generates the response, one word at a time:
1. Masked Multi-Head Attention ("Look only at previous tokens"): When guessing the next word, 
the Writer is only allowed to look at the words it has already written so far—it is "masked" 
(blindfolded) from peeking ahead at future words.
2. Decoder-Encoder Attention ("Look back at the source"): The Writer glances over at the Reader's 
notes (from the Left Tower) to make sure the words it's writing actually match what you originally asked.
3. Feed Forward ("Think and process"): Just like the Reader, the Writer pauses to organize its thoughts.

Step 4: Picking the Winning Word (The Top)

1. Linear & Softmax: The Writer scores every single word in its 100,000-word vocabulary 
based on how likely it is to come next (e.g., "Paris": 92%, "London": 4%, "Banana": 0.001%).
2. Output Probabilities: It picks the highest-scoring word ("Paris"), 
sends it out to your screen, and loops back to the bottom of the Right Tower to 
guess the next word—until the answer is complete!
(Fun Fact: Modern chatbots like GPT-4o and Llama actually throw away the Left Tower 
completely and just use a giant stack of the Right Tower (Decoder) to predict the next token!)
Would you like to see:
• What Queries, Keys, and Values (Q, K, V) mean using a simple YouTube-search analogy
• How GPT (Decoder-only) differs from BERT (Encoder-only) for RAG embeddings

Imagine a two-person translation agency: Aarav (the Reader on the left) and Meera 
(the Writer on the right), working together to translate a sentence.
Here is their step-by-step story from the bottom of the diagram to the top:

Act 1: Aarav Reads the Message (The Left Tower — Encoder)

1. Inputs & Input Embedding: A client hands Aarav a sentence. 
Aarav turns each word into a "meaning card" (numbers capturing what the word means).
2. Positional Encoding: Because Aarav spreads all the cards on his table at once, 
he stamps a seat number (1, 2, 3...) on each card so he never mixes up word order.
3. Encoder Self-Attention (Q, K, V): The cards hold a roundtable meeting to understand context. 
Each card holds up a question (Query), checks every other card's name tag (Key), and 
borrows helpful context (Value) from the best matches.
4. Add & Norm: Before moving on, Aarav staples a photocopy of the original card back on 
(so nothing is forgotten) and tidies up the messy math.
5. Feed-Forward Network: After chatting with neighbors, each card sits quietly for a moment 
to think and digest what it just learned.
6. Nx (Repeat): Aarav repeats this roundtable + quiet thinking routine several times (Nx) 
until he deeply understands the entire sentence.

Act 2: Meera Writes the Reply (The Right Tower — Decoder)

Now it is Meera’s turn to write the translated answer, one word at a time:
7. Outputs (Shifted Right), Embedding & Position: Meera takes the words she has written so
 far, turns them into meaning cards, and stamps their seat numbers.
8. Masked Multi-Head Attention: Meera wears blinders—she can only look backward at 
the words she has already written, never peeking ahead at future words.
9. Decoder-Encoder Attention: Stuck on what to write next, Meera looks over at Aarav’s desk. 
She uses her current word's question (Query) to pull the exact facts she needs from 
Aarav’s finished notes (Keys & Values).
10. Feed-Forward & Add & Norm (Nx): Just like Aarav, Meera pauses to digest the clues, 
staples her safety notes, tidies up, and repeats this loop Nx times.

Act 3: Picking the Winning Word (The Top)

11. Linear & Softmax: Meera hands her final notes to a giant dictionary scoreboard (Linear), which converts the scores into neat percentages (Softmax).
12. Output Probabilities: The scoreboard highlights the #1 highest-probability word (e.g., "Namaste": 94%), prints it on the page, and hands it back to Meera so she can guess the next word!

4. Important terminology
Term	Meaning
Transformer	Neural network architecture
Attention	Mechanism for relating tokens
Self-Attention	Attention among tokens in the same sequence
Multi-Head Attention	Multiple attention mechanisms operating in parallel
Positional Encoding	Information about token positions

A Transformer is a deep learning architecture introduced in the 2017 'Attention Is All You Need' paper that processes entire sequences in parallel rather than word-by-word like older RNNs.
It has two main parts: an Encoder and a Decoder.
1. First, input tokens are converted into Embeddings and combined with 
Positional Encodings so the model knows word order despite reading everything simultaneously.
2. Inside the Encoder, Bidirectional Self-Attention lets every token look both forward and backward 
across the entire input using Queries, Keys, and Values (Q, K, V) to capture deep context, 
followed by a Feed-Forward Network and Residual/LayerNorm connections for training stability.
3. Inside the Decoder, Masked Self-Attention restricts tokens to only look backward at previously 
generated tokens so it can't cheat by seeing the future. Then, Cross-Attention lets the 
Decoder query the Encoder's output to stay aligned with the source input.
4. Finally, a Linear layer and Softmax output probability scores across the vocabulary to 
predict the next token one step at a time.
Modern architectures specialize these blocks—for example, BERT is Encoder-only 
(great for embeddings and search), while GPT and Llama are Decoder-only models trained for next-token generation."

Cross-Attention aligns the generated output with the source input. 
While the Decoder's Masked Self-Attention maintains fluency by looking at previously generated tokens, 
Cross-Attention uses Queries from the Decoder to attend over Keys and Values from the 
Encoder—ensuring every generated token stays grounded in the original input.

The central idea is Attention.

Instead of processing each word independently, the Transformer can learn relationships between different tokens in a sequence.
2. Why was Attention important?
Consider this sentence:
The animal didn't cross the road because it was tired.

What does the word it refer to?

It refers to the animal.

Now consider:
The animal didn't cross the road because it was busy.

The interpretation is different: the animal was busy.

To understand a sentence, a model needs to identify relationships between words and their context.

This is what the Attention mechanism helps accomplish.
3. How does Self-Attention work?
Self-Attention allows each token to examine other tokens 
in the same input sequence and calculate how relevant they are to its representation.
"""

"""
"A Transformer is a neural network architecture that processes an entire sentence 
all at once in parallel, which makes it much faster and better at understanding long context 
than older models that read word-by-word.
It has two main parts: an Encoder that reads and understands the input, and a Decoder that 
generates the output one token at a time.
First, input words are converted into Embeddings (meaning vectors), and we add Positional Encodings 
so the model knows the exact order of the words despite reading them simultaneously.
Next, inside the Encoder, Self-Attention lets every word look both forward and backward at
 every other word in the sentence to understand context—using multiple 'heads' in parallel to
   track grammar, pronouns, and meaning at the same time. That passes through a Feed-Forward 
   network to process the information, with residual connections keeping training stable.
Then, the Decoder generates the response token-by-token using two types of attention: 
Masked Self-Attention, which only looks backward at words already generated so it doesn't 
cheat by seeing the future, and Cross-Attention, which looks over at the Encoder's output so 
the answer stays faithful to the user's input.
Finally, a Linear layer and Softmax convert the output into word probabilities to pick the 
best next token—and modern LLMs like GPT use just the Decoder side of this architecture."

"""
r"""
Project 32.13 — Understanding Query, Key and Value (Q, K, V).

This is arguably the most important concept for understanding how Self-Attention works inside a Transformer.
1. First, understand the basic idea
Imagine you are searching for information in a database.

You have:
- Query (Q): What information am I looking for?
- Key (K): What information does each record represent?
- Value (V): What actual information does each record contain?
Self-Attention uses a similar idea.
Component	Role
Query	What am I looking for?
Key	What information do I have?
Value	What information should I contribute?

2. A practical sentence example
Consider:

"The cat sat on the mat because it was comfortable."

Suppose the model is processing the token it.
Step 1: Query

The token it generates a Query representing the information it needs from the surrounding context.

Step 2: Keys

The model compares this Query with the Keys of other tokens:
- cat
- sat
- mat
- comfortable

Step 3: Attention scores

It calculates how relevant each token is to the Query.

Step 4: Values

It uses the resulting attention weights to combine the corresponding Values.

The result is a context-aware representation of it.
3. How does the calculation work?
The core Self-Attention formula is:
\[
\text{Attention}(Q,K,V)=
\text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V
\]

Don't worry about memorising this yet. Let's break it down.
1. \(QK^T\): Compares Queries with Keys.
2. Division by \(\sqrt{d_k}\): Scales the scores.
3. Softmax: Converts scores into attention weights.
4. Multiplication by \(V\): Combines Values using those weights.
4. A numerical example
Suppose a Query produces these attention scores:
Token	Attention weight
Cat	0.70
Mat	0.20
Comfortable	0.10
Total	1.00

The model combines the Values according to these weights.
Attention distribution
Cat
70%




Mat
20%




Comfortable
10%




Illustrative weights for learning, not actual Transformer calculations.

This is how information from different tokens contributes to a token's updated representation.
5. Knowledge check
Imagine you are building an attention mechanism.

A token generates a Query and compares it against the Keys of other tokens.

What is the primary purpose of the Key?

A. To store the final generated response.

B. To represent information that can be matched against a Query.

C. To calculate the model's temperature.

D. To determine the context window size.

Check answer

"""

"""
Let's continue with Project 32.14 — Understanding Multi-Head Attention.

We already know that Self-Attention helps a token understand its relationship with other tokens.

But why does a Transformer use multiple attention heads?
1. The limitation of a single attention head
Consider this sentence:

"The student opened the book because she wanted to study."

A single attention head learns relationships between tokens.

However, language contains several types of relationships:
- Grammatical relationships.
- Relationships between people and pronouns.
- Relationships between actions and objects.
- Relationships between words and their surrounding context.
A single attention head may not capture all these relationships equally well.
2. What is Multi-Head Attention?
Multi-Head Attention allows a Transformer to use multiple attention mechanisms in parallel.

Each attention head has its own Query, Key and Value projections and can learn different patterns.








medium.com


Imagine a simplified example with four heads:
Sentence: The student opened the book because she wanted to study.
Head 1
Pronouns

Examines the relationship between she and student.


Head 2
Actions

Examines the relationship between opened and book.


Head 3
Grammar

Examines grammatical relationships between words.

Head 4
Context

Examines broader relationships across the sentence.

Concatenate head outputs

Linear projection

Combined representation


These are illustrative interpretations. Actual attention heads are not assigned fixed human-readable jobs; they learn patterns during training.
3. How does it work?
The process is:
1. The input tokens are converted into representations.
2. Multiple attention heads independently calculate attention using their own Q, K and V projections.
3. The outputs of the heads are concatenated.
4. A linear projection combines the results.
5. The resulting representation moves to the next Transformer operation.
The important distinction:

Self-Attention refers to the attention mechanism.

Multi-Head Attention means running multiple attention heads in parallel and combining their outputs.
4. Why is this useful?
It allows the model to capture different relationships within the same sequence.

For example, when processing:

"The company rejected the proposal because it was expensive."

The model can learn relationships involving:
- it and proposal
- expensive and proposal
- rejected and proposal
This helps build richer contextual representations.
5. Knowledge check
Suppose a Transformer uses 8 attention heads.

What is the primary advantage of using multiple heads?

A. It increases the context window eight times automatically.

B. It allows the model to learn different relationships and patterns in parallel.

C. It eliminates the need for tokenization.

D. It makes the model search the internet eight times.

Check answer
Next, we'll cover Positional Encoding — how a Transformer knows the order of tokens in a sentence.
"""

"""
Let's continue with Project 32.15 — Understanding Positional Encoding.

We have learned that Transformers use Self-Attention to understand relationships between tokens.

But there is an important question:

How does a Transformer know the order of words in a sentence?
1. Why is word order important?
Consider these two sentences:
- The dog chased the cat.
- The cat chased the dog.
Both sentences contain exactly the same words, but their meanings are different.

The order of tokens matters.

However, Self-Attention by itself does not inherently encode token order. We need to provide positional information.
2. What is Positional Encoding?
Positional Encoding provides information about the position of each token in a sequence.

For example:
Sentence: The dog chased the cat
The
0
Position
dog
1
Position
chased
2
Position
the
3
Position
cat
4
Position
Each token receives positional information corresponding to its location in the sequence.
The model uses this information along with token representations to understand the sequence.
3. How does it work?
In the original Transformer architecture, positional information is encoded using mathematical functions called:
- Sine
- Cosine
The positional information is combined with token embeddings before they enter the Transformer layers.

Conceptually:
Token Embeddings
Represent what the tokens mean
+
Positional Encoding
Provides information about token positions
Combined Representation
Transformer Layers
Note: Modern Transformer models use different positional approaches too, including Rotary Positional Embeddings (RoPE). We will encounter these later.
4. Why is Positional Encoding important?
Without positional information, the model would have difficulty distinguishing sentences where the same tokens appear in different orders.

It helps the model understand:
- Which token comes first.
- Which token comes later.
- Relative and absolute positions, depending on the positional method.
5. Knowledge check
Consider these two sentences:
1. The boy kicked the ball.
2. The ball kicked the boy.
Why is positional information important here?
A. It increases the number of tokens.
B. It helps the model understand the order of tokens and therefore the sentence structure.
C. It converts tokens into numerical IDs.
D. It increases the model's temperature.
Check answer
Next, we'll study Feed-Forward Neural Networks, Residual Connections and Layer Normalization — 
the other important components inside a Transformer block.
"""

"""
Let's continue with Project 32.16 — Feed-Forward Networks, Residual Connections and Layer Normalization.

These are three important components inside a Transformer block.
1. Feed-Forward Neural Network (FFN)
So far, we have learned that Attention helps a token gather information from other tokens.

But gathering information is not enough. The model also needs to process and transform that information.

That's where the Feed-Forward Network comes in.

Think of it this way:
- Attention gathers contextual information.
- Feed-Forward Network processes the information.
Attention Output
Contextual information
Feed-Forward Network
Neural network transformations
Updated Representation


An FFN typically contains linear transformations and a nonlinear activation function.

For example, conceptually:
\[
FFN(x)=W_2\cdot ReLU(W_1x+b_1)+b_2
\]

You don't need to memorise this formula yet.
2. Residual Connections
Consider training a very deep neural network.

As information passes through many layers, it can become difficult to preserve useful information and train the network effectively.

Residual connections help address this problem.

The idea is simple:

Add the original input to the output of a layer or sublayer.
\[
Output = x + F(x)
\]

Where:
- \(x\) = original input.
- \(F(x)\) = transformation performed by the layer.
Residual connection
Original input (x)
Transformation F(x)
F(x) + x
Output

The original input also travels through a shortcut connection directly to the addition operation.

This helps information and gradients flow through deep networks.
3. Layer Normalization
During training, neural network activations can have varying distributions.

Layer Normalization helps stabilize the activations by normalizing values across the features of an individual token representation.

In simple terms:

It helps maintain a more stable scale of activations within the network.

It is commonly used alongside residual connections in Transformer architectures.
4. Putting everything together
A simplified Transformer block contains:








medium.com


The original Transformer encoder uses this sequence:
1. Multi-Head Self-Attention.
2. Residual connection and Layer Normalization.
3. Feed-Forward Network.
4. Residual connection and Layer Normalization.
Modern architectures can arrange normalization and residual operations differently. GPT-style decoder blocks, for example, commonly use pre-normalization.
5. Quick revision
Component	Main purpose
Attention	Gather contextual information
Feed-Forward Network	Transform information
Residual Connection	Preserve information and support gradient flow
Layer Normalization	Stabilize activations

6. Knowledge check
Suppose a Transformer has already used Self-Attention to gather relevant information from other tokens.

Which component primarily performs further neural network transformations on that information?

A. Positional Encoding

B. Feed-Forward Network

C. Tokenization

D. Temperature

Check answer
"""
"""
Let's begin Project 32.17 — Encoder vs Decoder Architecture: Why GPT Uses Decoder-Only Transformers.

This is an important concept because different Transformer architectures are designed for different types of tasks.
1. The three Transformer architectures
There are three common configurations:
1. Encoder-only
2. Decoder-only
3. Encoder–Decoder










Encoder-only

Reads and understands input text.

Example: BERT.

Typical tasks: classification, sentiment analysis, text representation and semantic similarity.













Decoder-only

Predicts and generates the next token based on preceding context.

Example: GPT.

Typical tasks: text generation, chatbots, coding and question answering.













Encoder–Decoder

Encodes the input and uses that representation to generate an output.

Example: T5.

Typical tasks: translation, summarization and text transformation.



2. Encoder-only architecture
Think of an encoder as a system designed to understand the input.

For example:

Input:

"The movie was absolutely fantastic."

The encoder processes the sentence and creates contextual representations of its tokens.

These representations can then be used for:
- Sentiment classification.
- Text classification.
- Semantic search.
- Similarity comparison.
Input text
"The movie was fantastic"

Encoder
Bidirectional Self-Attention
Contextual representations

Classification / Similarity / Search

An important feature is bidirectional attention: a token can use information from tokens on both its left and right, subject to the model's attention design.

For example, when processing fantastic, the encoder can consider the entire sentence.
3. Decoder-only architecture
Now consider GPT.

GPT is designed primarily for autoregressive text generation.

It predicts the next token based on the preceding tokens.

For example:

Prompt:
The capital of India is


The model predicts the next token:
New


Then continues:
The capital of India is New


Next:
Delhi


And continues until generation stops.
The important difference: Causal Self-Attention
GPT uses a causal attention mask.

This means a token cannot attend to future tokens during autoregressive generation.
Example: The cat sat down

Illustrative causal attention mask
Token	The	cat	sat	down
The	✓	—	—	—
cat	✓	✓	—	—
sat	✓	✓	✓	—
down	✓	✓	✓	✓

✓
Allowed to attend

— Future token blocked


For example:
- The can attend to itself.
- cat can attend to The and cat.
- sat can attend to The, cat and sat.
- down can attend to all four tokens.
This prevents the model from looking ahead at the answer while learning to predict the next token.
4. Encoder–Decoder architecture
This architecture combines both components.

The encoder reads the input, and the decoder generates the output using information from the encoder.

For example, machine translation:
Input: English
"How are you?"

Encoder
Understands the input sentence
Decoder
Generates translated tokens using encoder information
Output: French
"Comment allez-vous ?"


The decoder uses both causal Self-Attention over its generated sequence and cross-attention to the encoder's output.
5. Comparison
Feature	Encoder-only	Decoder-only	Encoder–Decoder
Main purpose	Understand	Generate	Transform
Attention	Bidirectional	Causal	Both, plus cross-attention
Example	BERT	GPT	T5
Typical task	Classification	Chat, generation	Translation

6. Why does GPT use Decoder-only?
GPT's main objective is to predict the next token.

A decoder-only architecture is naturally suited to this autoregressive task.

It can:
- Generate text one token at a time.
- Continue a prompt.
- Produce code.
- Answer questions.
- Maintain conversational context.
- Generate structured outputs.
It is also a convenient architecture for training a general-purpose next-token prediction model.

Important: Decoder-only does not mean GPT cannot understand text. 
It learns rich contextual representations while predicting and generating tokens.

7. Knowledge check
Suppose you are building three applications:
1. Sentiment analysis of customer reviews.
2. A chatbot that generates answers.
3. An English-to-German translation system.
Which architecture would generally be the most suitable starting point for each?

A. Encoder-only, Decoder-only, Encoder–Decoder

B. Decoder-only, Encoder-only, Decoder-only

C. Encoder–Decoder, Decoder-only, Encoder-only

D. Decoder-only for all three

Check answer
"""

"""

Let's begin Project 32.18 — The Complete GPT Generation Pipeline.

This is where all the concepts we've learned come together. 
We'll trace what happens internally when you enter a prompt into a GPT-based application.

Our example:
Explain how RAG works.

1. The complete pipeline
1. Input Text

"Explain how RAG works."

2. Tokenization

Text converted into token IDs

3. Token Embeddings

Token IDs converted into numerical vectors

4. Positional Information

Information about token positions is incorporated

5. Transformer Blocks

Causal attention, feed-forward networks, residual connections and normalization

6. Next-Token Prediction

Model calculates scores and probabilities for possible next tokens

7. Token Selection

Temperature and Top-p influence selection

8. Generated Response

Selected tokens are decoded into text


Let's understand each stage.
2. Stage 1 — Input text
You enter:
Explain how RAG works.


The model receives this text as input.

In an actual chat application, 
the input may also include system instructions, previous conversation history and other context.
3. Stage 2 — Tokenization
The tokenizer splits the text into tokens and converts them into numerical IDs.

For illustration:
Token	Illustrative token ID
Explain	1254
how	126
RAG	4821
works	982
.	13

These IDs are illustrative, not the actual token IDs for this sentence.

Remember our tiktoken experiment? This is exactly what we practised in Project 32.1.
4. Stage 3 — Token Embeddings
Now comes an important distinction.

Token IDs are just numerical identifiers.
 The Transformer needs meaningful numerical representations to process them.

An embedding layer maps each token ID to a vector.

For example:
Token ID: 1254

Embedding vector
0.21

-0.43

0.87

0.12

-0.65

0.34


Illustrative vector with six dimensions. 
Actual models typically use much larger embedding dimensions.

The embedding is a learned numerical representation of the token.

Important distinction:
- Tokenization converts text into token IDs.
- Embedding converts token IDs into vectors.
5. Stage 4 — Positional information
The model also needs information about the order of tokens.

For example:
The dog chased the cat.
The cat chased the dog.


The same words appear, but their order changes the meaning.

Positional information is incorporated into token representations.

In the original Transformer this used sinusoidal positional encodings.
 Modern GPT-family architectures may use methods such as RoPE.
6. Stage 5 — Transformer blocks
Now the representations pass through multiple Transformer blocks.

Each block performs several operations.
Input representations

Masked Multi-Head Self-Attention
Identifies relevant preceding context
Residual Connection + Layer Normalization

Feed-Forward Network
Transforms the representations
Updated representations


A GPT model has many such blocks stacked together.

Each block further processes the representations.
7. Stage 6 — Next-token prediction
After the final Transformer block, the model produces a 
representation that is projected into scores (logits) over its vocabulary.

For example, suppose the prompt is:
RAG combines retrieval with


The model might assign these illustrative probabilities:
Candidate	Probability
Generation	65%
Search	20%
Data	10%
Learning	5%

These probabilities are illustrative.

The model then selects a token using its generation configuration.
8. Stage 7 — Token selection
This is where our previous experiments become relevant.
Parameter	Role
Temperature	Influences randomness in token selection
Top-p	Filters the candidate pool
Maximum output tokens	Limits the generated output length

For example, the model selects:
Generation


The selected token is appended to the sequence.

The model then predicts the next token.

This continues until a stopping condition is reached.
9. Stage 8 — Decoding
Finally, the generated token IDs are converted back into readable text.

The result might be:
RAG combines information retrieval with language generation to produce contextually grounded answers.

That's how a GPT-style model generates a response.

10. Connect this to RAG
This distinction is particularly important for your next stage.

A standard GPT pipeline does not automatically search your PDF files or company documents.

In a RAG application, we retrieve relevant document chunks and 
insert them into the prompt before sending it to the LLM.
RAG application
User question

Retriever
Find relevant document chunks
Construct augmented prompt
Instructions + retrieved context + question
GPT generation pipeline
Tokenization → Embeddings → Transformer → Generation
Grounded response


This is the connection between your existing Corporate Memory RAG project 
and the internal working of an LLM.
11. Knowledge check
Suppose GPT receives a prompt and converts it into token IDs.

What happens immediately after tokenization in the simplified generation pipeline we studied?

A. The model immediately generates the final answer.

B. Token IDs are mapped to embedding vectors.

C. The model searches the internet.

D. Temperature is applied to the original text.


"""

"""
Part 1 — Interview-ready explanation of Transformer architecture
1. What is a Transformer?
Interview question: What is a Transformer, and why is it important in Generative AI?

A Transformer is a deep learning architecture introduced in the 2017 research paper Attention Is All You Need. It is designed to process sequential data, particularly natural language, by using attention mechanisms rather than relying on recurrent processing like traditional RNNs.

Its most important innovation is the Self-Attention mechanism, which allows the model to understand relationships between different tokens in a sequence and capture contextual information.

Transformers form the foundation of many modern AI models, including GPT, BERT and T5.
2. Explain the architecture of a Transformer.
The original Transformer architecture consists of two main components:
- Encoder
- Decoder








danielfridljand.de


Encoder:
- Processes the input sequence.
- Uses bidirectional Self-Attention.
- Generates contextual representations of input tokens.
Decoder:
- Generates the output sequence one token at a time.
- Uses masked Self-Attention to prevent access to future tokens.
- In the original architecture, also uses cross-attention to access encoder outputs.
The original architecture was designed for sequence-to-sequence tasks such as machine translation.
3. What are the major components of a Transformer?
A. Tokenization

Input text is split into smaller units called tokens. These tokens are converted into numerical token IDs.

B. Embeddings

Each token ID is mapped to a dense numerical vector representing a learned representation of that token.

C. Positional information

Since Self-Attention does not inherently encode token order, positional information is incorporated into the representations.

The original Transformer uses sinusoidal positional encodings. Modern models may use alternatives such as Rotary Positional Embeddings (RoPE).

D. Self-Attention

Self-Attention allows each token to consider information from other tokens in the sequence.

It uses three learned projections:
- Query (Q): What information is the token looking for?
- Key (K): What information does a token offer for matching?
- Value (V): What information does a token contribute?
The attention formula is:
\[
Attention(Q,K,V)=
softmax\left(\frac{QK^T}{\sqrt{d_k}}\right)V
\]

The model calculates attention scores, converts them into weights and uses those weights to combine Value vectors.

E. Multi-Head Attention

Instead of using one attention mechanism, Transformers use multiple attention heads in parallel.

Each head has separate Query, Key and Value projections and can learn different relationships between tokens.

Their outputs are concatenated and passed through a linear projection.

F. Feed-Forward Network

After the attention operation, the Feed-Forward Network applies additional neural transformations to each token's representation.

It typically consists of linear layers and a nonlinear activation function.

G. Residual Connections and Layer Normalization
- Residual connections add the original input to a sublayer's output, helping information and gradients flow through deep networks.
- Layer Normalization helps stabilize activations during training.
4. Explain Encoder-only, Decoder-only and Encoder–Decoder models.
Architecture	Main purpose	Example	Applications
Encoder-only	Understand input	BERT	Classification, semantic representations
Decoder-only	Generate output	GPT	Chatbots, code generation
Encoder–Decoder	Transform input into output	T5	Translation, summarization

Why does GPT use Decoder-only architecture?

GPT is trained primarily for autoregressive next-token prediction.

It uses causal Self-Attention, which prevents a token from attending to future tokens. This allows it to predict the next token based only on preceding context.

The model repeatedly predicts and appends tokens until it generates a stopping token or reaches a generation limit.
5. How does GPT generate a response?
Consider the prompt:

Explain how RAG works.

The simplified generation pipeline is:
1. Input text
User enters a prompt
2. Tokenization
Text becomes token IDs
3. Embeddings
IDs become numerical vectors
4. Positional information
Token order is represented
5. Transformer blocks
Attention and Feed-Forward processing
6. Logits and probabilities
Scores for possible next tokens
7. Token selection
Temperature and Top-p influence selection
8. Decoding
Generated token IDs become readable text

The model predicts one token at a time. Each selected token becomes part of the context for predicting the next token.
6. How does a Transformer relate to RAG?
This is particularly important for a GenAI Engineer interview.

A Transformer is the architecture underlying the LLM that generates the answer. RAG is an application architecture that supplies external information to that LLM.

For example:
1. A user asks a question.
2. The RAG system retrieves relevant document chunks.
3. The retrieved chunks are added to the prompt.
4. The LLM processes the augmented prompt through its Transformer architecture.
5. The LLM generates an answer using the supplied context.
A Transformer does not automatically retrieve company PDFs or search a vector database. That retrieval functionality is implemented by the RAG application.

Cross-attention is the mechanism that allows one sequence (such as the generated answer) to look at and extract relevant information from a completely different sequence (such as the input prompt or an image).
In the standard text-based Transformer architecture, yes, cross-attention is only applied inside the Decoder—however, in newer multimodal AI models, it can also appear in other places.

1. What Cross-Attention Does (In Plain English)

While Self-Attention lets a sentence look at itself to understand its own grammar and context, Cross-Attention acts as a bridge between two separate inputs:
• Queries (Q) come from the Decoder (the Writer asking: "What information do I need next to continue writing?").
• Keys (K) and Values (V) come from the Encoder (the Reader's finished notes holding all the facts from the user's input).
Without cross-attention, the Decoder would write fluent sentences that have zero connection to what you actually asked.

2. Is It Only Applied in the Decoder?


In Standard Text Transformers (Encoder-Decoder models like T5 or BART): Yes.

• Encoder: Only uses Self-Attention (it has only one input—your prompt—so there is nothing else to cross-attend to).
• Decoder: Uses Masked Self-Attention (looking at what it has written so far) AND Cross-Attention (looking over at the Encoder's notes).

In Decoder-Only LLMs (like GPT-4o, Llama, Claude): No cross-attention is used at all.

• Because these models removed the Encoder completely, there is no second tower to connect to. Instead, they glue your prompt and the AI's answer together into one single sequence and rely purely on Masked Self-Attention.

In Multimodal Models (like Vision-Language or Text-to-Image models): It can appear outside a traditional text decoder.

• For example, in image generators (like Stable Diffusion) or vision models (like Llama 3.2 Vision), Cross-Attention is used inside the image-generation layers so the image tokens (Queries) can look at your text prompt tokens (Keys & Values) to know what picture to draw.

"""

"""
A Transformer is a deep learning architecture introduced in the 2017 research paper 
*Attention Is All You Need*. It is the foundation of modern language models such as GPT, BERT and T5.

The key innovation in Transformers is the Self-Attention mechanism, which enables the 
model to understand relationships between different tokens in a sequence and build contextual
 representations.

The original Transformer consists of an Encoder and a Decoder. 
The Encoder processes input sequences using bidirectional attention, while the Decoder 
generates output sequences using masked attention and, in the original architecture, 
cross-attention to the Encoder output.

The main components include tokenization, embeddings, positional information, Self-Attention,
 Multi-Head Attention, Feed-Forward Networks, residual connections and Layer Normalization.

In Self-Attention, each token generates three representations: Query, Key and Value. 
Queries are compared with Keys to calculate attention scores, 
and the resulting weights are used to combine Values.

Multi-Head Attention performs this operation through multiple attention heads in 
parallel, allowing the model to learn different relationships between tokens.

GPT uses a decoder-only Transformer architecture because it is designed for 
autoregressive text generation. It uses causal masking to prevent the model 
from looking at future tokens and predicts the next token based on the preceding context.

The model repeats this process until the response is complete.

In a RAG application, the Transformer is responsible for generating the final response, 
while the retrieval component fetches relevant external information and 
supplies it to the LLM as context.
"""

r"""

1. The YouTube Search Analogy (What Q, K, and V Represent)

Imagine you go to YouTube to search for a video:
• Query (Q): What you type into the search bar ("What am I looking for?").
• Key (K): The video's title and tags ("What is this video about?").
• Value (V): The actual video content you watch once you click on it ("Here is my actual information").
In a Transformer, every word (token) gets transformed into its own Q, K, and V so it can both search for context from other words (Q) and offer its own context to other words (K and V).

2. How K and V Are Created Under the Hood

When your prompt enters the model, each word is represented as a list of numbers (an Embedding vector X). Inside the attention layer, the model has three built-in "lenses" (learned weight matrices: \(W_{Q}\), \(W_{K}\), and \(W_{V}\)) that it perfected during training:
1. Multiply Token Embedding by \(W_{Q}\) → Query (Q): Extracts what this word needs from others.
2. Multiply Token Embedding by \(W_{K}\) → Key (K): Extracts this word's "label" or "name tag" so other words can find it.
3. Multiply Token Embedding by \(W_{V}\) → Value (V): Extracts this word's actual meaning payload to pass along if matched.

3. Where Q, K, and V Come From in Each Layer

• In Self-Attention (Encoder or Decoder):
Every word in your sentence creates its own Q, K, and V from that same sentence. So word #1's Q compares itself against word #2's K and grabs word #2's V.
• In Cross-Attention (Decoder looking at Encoder):
	• Q is created from the Decoder's current generated word (asking "What do I translate next?").
	• K and V are created from the Encoder's final processed output of your input prompt (holding the labels and meanings of all your input words).

Quick Interview One-Liner

"A Query in attention isn't the user's raw prompt—every token embedding is multiplied by three learned weight matrices (\(W_Q, W_K, W_V\)) to produce a Query, Key, and Value vector. In Self-Attention, all three come from the same sequence; in Cross-Attention, Queries are projected from the Decoder's tokens while Keys and Values are projected from the Encoder's final hidden states."

"""

"""
Causal masking is the exact name for the "blinders" worn by the Decoder (Meera) 
in our story—it is a rule that blocks a token from looking ahead at future tokens, 
forcing the model to only look backward at past and current tokens.
It is called "causal" because of cause and effect: the future cannot cause the past.
"""

"""

Part 2 — Complete LLM foundation revision
Before starting RAG, let's consolidate Project 32. These are the concepts you should be comfortable explaining in an Applied AI or GenAI Engineer interview.
1. LLM concepts
Concept	What you should remember
Traditional ML	Learns patterns to make predictions
Generative AI	Generates new content
LLM	A language model trained to process and generate text
Tokenization	Converts text into token IDs
Embeddings	Converts token IDs into numerical vectors
Context window	Maximum input and output context the model can handle
Autoregressive generation	Predicts the next token repeatedly
Temperature	Influences randomness in token selection
Top-p	Restricts the candidate pool using cumulative probability

2. Transformer concepts
Concept	Purpose
Transformer	Neural network architecture based on attention
Self-Attention	Allows tokens to incorporate information from other tokens
Query, Key, Value	Components used to calculate attention
Multi-Head Attention	Multiple attention mechanisms operating in parallel
Positional information	Represents token order
Feed-Forward Network	Further transforms token representations
Residual connections	Help information and gradients flow
Layer Normalization	Stabilizes activations
Causal masking	Prevents access to future tokens during autoregressive generation

3. Architecture comparison
Architecture	Example	Main use
Encoder-only	BERT	Understanding and classification
Decoder-only	GPT	Text generation
Encoder–Decoder	T5	Sequence transformation

4. The complete generation pipeline
Remember this sequence:
GPT generation pipeline
1

Input text


2

Tokenization


3

Token embeddings


4

Positional information


5

Transformer blocks


6

Logits and probabilities


7

Token selection


8

Decoding into text


5. What you should be able to explain in an interview
- Why are embeddings required?
- How does Self-Attention work?
- What are Query, Key and Value?
- Why do we need multiple attention heads?
- What is causal masking?
- Why does GPT use decoder-only architecture?
- What is the difference between temperature and Top-p?
- What happens when an LLM receives a prompt?
- How does RAG provide external information to an LLM?
You now have the conceptual foundation needed to understand the RAG pipeline.

Part 3 — Stage 8: Practical RAG Engineering
Stage 8 begins
Our next goal is to build a working RAG application, not merely learn the terminology.

The RAG pipeline will look like this:


documents->chunking->embedding->vector store-> retrieval ->
retrieval+user query->generation -> grounded response


We'll cover these stages progressively:
Project	Topic
33	Document ingestion and text extraction
34	Document chunking and metadata
35	Embeddings
36	Vector database — ChromaDB
37	Similarity search
38	Retrieval and context construction
39	RAG with an LLM
40	Retrieval optimization and evaluation
41	Advanced RAG techniques
42	Complete RAG application with FastAPI

We'll use Python, Hugging Face embeddings, ChromaDB and Groq where appropriate. 
We'll also distinguish this implementation from your earlier Corporate Memory project: 
your advanced branch used ChromaDB and semantic retrieval, whereas your deployed main branch used 
keyword-based retrieval. 
Project 33.1 — Document ingestion and text extraction
1. What is document ingestion?
Suppose a company has 100 documents:
- Employee policies
- HR manuals
- Technical documentation
- Financial reports
- Product manuals
A user asks:

"What is the company's leave policy?"

Before an LLM can answer using those documents, 
our application must first read and extract their contents.

This process is called document ingestion.

A typical ingestion process:
1. Identify available documents.
2. Read the files.
3. Extract text.
4. Preserve useful metadata.
5. Pass the extracted content to the next stage: chunking.
2. Which documents can we ingest?
For our initial project:
Format	Python library
TXT	Built-in Python
PDF	pypdf
DOCX	python-docx (later)
CSV	pandas (later)

We'll start with TXT and PDF.
3. Prepare your project
Your existing repository structure will be extended as follows:
advanced-python-learning/
│
├── documents/
│   ├── employee_policy.txt
│   └── company_manual.pdf
│
├── 04_python_engineering/
│   ├── 32_tokenization.py
│   ├── 32_temperature.py
│   ├── 32_top_p.py
│   └── 33_document_ingestion.py
│
├── pyproject.toml
└── uv.lock


Create the documents folder in your project root.
4. Install the PDF library
Run from your project root:
uv add pypdf


5. Create a sample document
Create documents/employee_policy.txt and add:
Employee Leave Policy

Employees are entitled to 20 days of paid leave per year.

Employees must submit leave requests at least three working days in advance.

Emergency leave may be approved by the reporting manager.

Unused leave may be carried forward according to company policy.

Employees should contact the HR department for leave-related queries.


You can also place an actual PDF in the same folder to test PDF extraction.
6. Create the Python program
Create:

04_python_engineering/33_document_ingestion.py

"""