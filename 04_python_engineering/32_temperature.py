
import os
from dotenv import load_dotenv
from groq import Groq


def main():
    load_dotenv()

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError("GROQ_API_KEY not found in .env file")

    client = Groq(api_key=api_key)

    prompt = "Give me an interesting one-sentence description of artificial intelligence."

    temperatures = [0.1, 0.7, 1.2]

    print("Starting temperature experiment...")

    for temperature in temperatures:
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {"role": "user", "content": prompt}
            ],
            temperature=temperature,
            max_completion_tokens=100
        )

        print(f"\nTemperature: {temperature}")
        print(response.choices[0].message.content)


if __name__ == "__main__":
    main()

r"""
(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python .\04_python_engineering\32_temperature.py
Starting temperature experiment...

Temperature: 0.1
Artificial intelligence is the digital echo of human curiosity, 
a self‑learning tapestry of algorithms that transforms data into insight, 
imagination, and, sometimes, its own unexpected questions.

Temperature: 0.7
Artificial intelligence is the craft of teaching machines to think, 
learn, and create—turning silicon into a restless curiosity that can solve puzzles, 
compose symphonies, and even question its own existence.

Temperature: 1.2
Artificial intelligence is the art of teaching machines to think, learn, 
and improvise—turning silicon into a curious apprentice that can 
out‑wit, out‑learn, and sometimes out‑dream its creators.

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""

"""
Next: Project 32 continues
We've completed:
1. Tokenization and token IDs.
2. Context windows and token limits.
3. Autoregressive text generation.
4. Temperature and its practical experiment.
Next, we'll study Top-p (nucleus sampling), another important LLM generation parameter. 
We'll keep the same practical, mini-project approach.

"""

"""
Project 32.10 — Understanding Top-p (Nucleus Sampling).

We have already experimented with temperature. Now we'll understand another parameter that controls how an LLM selects its next token.
1. What is Top-p?
Top-p controls the group of candidate tokens from which the model can select its next token.

It is also called nucleus sampling.

Suppose the model predicts the next token with these probabilities:
Candidate token	Probability
New	50%
Mumbai	25%
Delhi	15%
Chennai	7%
Pune	3%

Imagine we set:

top_p = 0.80

The model considers candidates in descending probability order until their cumulative probability reaches or exceeds 80%.
Top-p = 0.80






New 50%

Mumbai 25%

Delhi 15%

Selected candidate group: 90%
The first three candidates are included because their cumulative probability reaches 90%, crossing the 80% threshold.

Notice that the cumulative probability can exceed the top-p threshold because the model includes the candidate that crosses it.

The remaining candidates are excluded from selection.

These probabilities are illustrative, not actual model outputs.
2. Understanding different Top-p values
Top-p	General behaviour
0.1	Very narrow candidate group
0.5	More restricted selection
0.8	Moderate candidate group
1.0	All candidate tokens remain eligible

A higher Top-p generally allows more candidate tokens to be considered.
3. Temperature vs Top-p
This distinction is important for GenAI interviews.
Temperature	Top-p
Controls randomness in token selection	Controls the candidate pool
Changes how probabilities influence selection	Filters candidates using cumulative probability
Higher values generally increase variation	Higher values generally allow more alternatives

Practical recommendation: Usually adjust temperature or Top-p rather than aggressively changing both simultaneously. This makes experiments easier to interpret.
4. Knowledge check
Suppose an LLM has the following candidate probabilities:
Token	Probability
A	40%
B	30%
C	20%
D	10%

You set top_p = 0.60.

Which candidates will remain eligible?
40% + 30% = 70%. The cumulative probability crosses 60% when B is included.

- Since 70% exceeds the Top-p threshold of 60%, the model includes A and B.
- C and D are excluded.
Project 32.11 — Practical Top-p experiment
Let's test Top-p using the same Groq setup.

Open 04_python_engineering/32_temperature.py and create a new file:

04_python_engineering/32_top_p.py

Use this code:
"""
