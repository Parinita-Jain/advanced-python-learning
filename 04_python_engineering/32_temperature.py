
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

"""
(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python .\04_python_engineering\32_temperature.py
Starting temperature experiment...

Temperature: 0.1
Artificial intelligence is the digital echo of human curiosity, a self‑learning tapestry of algorithms that transforms data into insight, imagination, and, sometimes, its own unexpected questions.

Temperature: 0.7
Artificial intelligence is the craft of teaching machines to think, learn, and create—turning silicon into a restless curiosity that can solve puzzles, compose symphonies, and even question its own existence.

Temperature: 1.2
Artificial intelligence is the art of teaching machines to think, learn, and improvise—turning silicon into a curious apprentice that can out‑wit, out‑learn, and sometimes out‑dream its creators.

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""
