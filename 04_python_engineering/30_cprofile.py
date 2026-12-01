
import time


def task_one():
    time.sleep(1)


def task_two():
    time.sleep(2)


def task_three():
    time.sleep(0.5)


def main():
    task_one()
    task_two()
    task_three()


if __name__ == "__main__":
    main()

r"""
Step 3. Run it using cProfile
From your project root:
python -m cProfile -s cumulative .\04_python_engineering\30_cprofile.py


Step 4. Understand the output
Look for the following columns:
Column	Meaning
ncalls	Number of calls
tottime	Time spent inside the function itself
cumtime	Total time spent in the function, including functions it calls
percall	Time per call

You should find that task_two() takes approximately 2 seconds, 
task_one() 1 second and task_three() 0.5 seconds.

Important: These functions use time.sleep() to simulate waiting. 
In a real application, profiling helps identify where actual execution time is spent.
"""
r"""

(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python -m cProfile -s cumulative .\04_python_engineering\30_cprofile.py
         10 function calls in 3.501 seconds

   Ordered by: cumulative time

   ncalls  tottime  percall  cumtime  percall filename:lineno(function)
        1    0.000    0.000    3.501    3.501 {built-in method builtins.exec}
        1    0.000    0.000    3.501    3.501 30_cprofile.py:1(<module>)
        1    0.000    0.000    3.501    3.501 30_cprofile.py:17(main)
        3    3.501    1.167    3.501    1.167 {built-in method time.sleep}
        1    0.000    0.000    2.000    2.000 30_cprofile.py:9(task_two)
        1    0.000    0.000    1.000    1.000 30_cprofile.py:5(task_one)
        1    0.000    0.000    0.501    0.501 30_cprofile.py:13(task_three)
        1    0.000    0.000    0.000    0.000 {method 'disable' of '_lsprof.Profiler' objects}



(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>
"""
"""
Imagine cProfile is a stopwatch that tracks every single worker in a factory to find out who is slowing down the assembly line.
In your code, main() is the factory manager who calls three workers (task_one, task_two, and task_three), and each worker pauses (time.sleep) for a set number of seconds. When you ran cProfile, Python timed everything and handed you a scorecard.
Here is how to read that scorecard in plain English:

1. The Big Summary at the Top

10 function calls in 3.501 seconds
Ordered by: cumulative time
• Total time: The entire program took 3.5 seconds from start to finish (1s + 2s + 0.5s).
• Sorting: Because you typed -s cumulative, Python sorted the table from the slowest item at the top to the fastest at the bottom.

2. Understanding the Columns (The "Manager vs. Worker" Difference)

The two most confusing columns are tottime and cumtime. Think of it like a manager delegating work:
• ncalls (Number of calls): How many times that function ran.
• tottime (Total time alone): How much time the function spent doing work with its own hands, not counting the time it spent waiting for helpers it called.
• cumtime (Cumulative time): The total time from when the function started until it finished, including all the helpers it waited on.
• percall: The average time for one single run (time ÷ ncalls).

3. Reading Your Actual Results Line-by-Line


Function	ncalls	tottime	cumtime	What this means in plain English
main	1	0.000	3.501	The Manager: main() did zero actual work itself (0.000), it just stood around for 3.501s waiting for its three tasks to finish.
time.sleep	3	3.501	3.501	The Actual Bottleneck: time.sleep was called 3 times and spent 3.501s actually pausing the program.
task_two	1	0.000	2.000	Slowest Worker: Did no math itself (0.000), but spent 2.000s waiting on time.sleep(2).
task_one	1	0.000	1.000	Second Slowest: Spent 1.000s waiting on time.sleep(1).
task_three	1	0.000	0.501	Fastest Worker: Spent 0.501s waiting on time.sleep(0.5).

(Note: <module> and builtins.exec at the very top just represent Python starting up and reading your file from line 1.)

Why Developers Use This in Real Life

If your website or AI app suddenly takes 10 seconds to respond, you don't have to guess which part of your code is slow. You run cProfile, look at the top of the cumtime column, and immediately see which function is the bottleneck (task_two in this case) so you know exactly what to fix.
Would you like to see:
"""
"""
The 10 function calls come from summing up the ncalls column in your cProfile table: 1 + 1 + 1 + 3 + 1 + 1 + 1 + 1 = 10.
Even though you only wrote 4 functions in your code, Python has to run a few behind-the-scenes setup and cleanup steps whenever it executes a file.
Here is the exact count of all 10 calls:

1. builtins.exec (1 call): Python's engine starting up to execute your script.
2. <module> (1 call): Python reading your file (30_cprofile.py) from top to bottom.
3. main() (1 call): Your main function being triggered.
4. task_one() (1 call): Your first task running.
5. task_two() (1 call): Your second task running.
6. task_three() (1 call): Your third task running.
7. time.sleep() (3 calls): Called once inside task_one, once inside task_two, and once inside task_three (1 + 1 + 1 = 3).
8. Profiler.disable (1 call): cProfile turning off its stopwatch right before printing the final table.
(Tip: if __name__ == "__main__": is just an if statement, not a function, so it doesn't add to the call count.)
"""
r"""
percall is simply a math average: Time ÷ ncalls.
Here is why the numbers look like that and who is actually sleeping:

1. Why percall is 1.167 for time.sleep

Look at the time.sleep row:
• ncalls: 3 (because time.sleep was called 3 separate times: once for 1s, once for 2s, and once for 0.5s).
• cumtime: 3.501 seconds total across all 3 naps (1 + 2 + 0.5 = 3.5).
• percall (Average per call): Python divides the total time by the number of calls:
\(\frac{3.501\text{\ seconds}}{3\text{\ calls}}=1.167\text{\ seconds\ per\ call}\)
It does not mean each sleep lasted 1.167 seconds—it just means the average length of those three sleeps was 1.167 seconds.

2. Why cumtime and percall are both 3.501 for main

Look at the main row:
• ncalls: 1 (main() only ran once).
• cumtime: 3.501 seconds (from the moment main() started until all three tasks inside it finished).
• percall: \(\frac{3.501\text{ seconds}}{1\text{ call}} = 3.501\text{ seconds}\).
Whenever ncalls is 1, cumtime and percall will always be the exact same number. (The same applies to <module> and builtins.exec, because they wrapped around main() and waited for it to finish.)

3. Who Actually Slept?

Think of it like a chain of phone calls where everyone stays on the line until the job is done:
1. main() calls task_one(), which calls time.sleep(1). Everyone pauses for 1.0s.
2. main() calls task_two(), which calls time.sleep(2). Everyone pauses for 2.0s.
3. main() calls task_three(), which calls time.sleep(0.5). Everyone pauses for 0.5s.
time.sleep is the only one actually doing the sleeping. However, because main() cannot move forward until task_one, task_two, and task_three finish their naps, main() ends up waiting on the line for the entire 3.501 seconds.
Would you like to see:
• How to sort the table by tottime (-s tottime) instead of cumtime so the actual workers jump straight to the top
• An example where ncalls is 1,000 to see how percall helps spot slow loops

"""

"""
Excellent! Now your output is correct. The program took 3.501 seconds, which matches our expected execution time of approximately 3.5 seconds.

Let's understand each part.
1. Overall execution summary
10 function calls in 3.501 seconds


- Python executed 10 function calls.
- Total measured execution time was 3.501 seconds.
The 10 calls include your functions, time.sleep(), Python's execution machinery and profiler-related calls.
2. Understanding the columns
ncalls  tottime  percall  cumtime  percall  filename:lineno(function)


Column	Meaning
ncalls	Number of times the function was called
tottime	Time spent inside the function itself, excluding sub-functions
First percall	tottime / ncalls
cumtime	Total time spent in the function, including sub-functions
Second percall	cumtime / ncalls

3. Understanding your actual results
Let's examine the important entries.
main()
Calls

1

Cumulative time

3.501 seconds

It calls all three tasks sequentially, so its total time is approximately 1 + 2 + 0.5 seconds.

task_one()
Calls

1

Cumulative time

1.000 second

It spends approximately one second sleeping.

task_two()
Calls

1

Cumulative time
2.000 sec

This is the slowest of your three tasks.

task_three()
Calls

1

Cumulative time

0.501 second

It spends approximately half a second sleeping.

4. Why is time.sleep showing 3.501 seconds?
Look at this entry:
3    3.501    1.167    3.501    1.167
{built-in method time.sleep}


This is particularly interesting.

time.sleep() was called three times:
- First call: 1 second
- Second call: 2 seconds
- Third call: 0.5 seconds
Total: approximately 3.5 seconds.

Notice that tottime for task_one(), task_two() and task_three() is zero.

Why? Because the actual waiting time is spent inside the built-in time.sleep() function, not in the Python functions themselves.

This is an important profiling distinction.
5. What have we learned?
Imagine your RAG application has these functions:

def process_documents():
    ...

def generate_embeddings():
    ...

def retrieve_documents():
    ...

def generate_answer():
    ...

If your application takes 15 seconds to answer a question, cProfile can help identify which function consumes most of that time.

You can then focus your optimisation efforts on the actual bottleneck rather than guessing.
Knowledge check
Suppose your profiling output shows:
Function	tottime	cumtime
main()	0.1 sec	5.0 sec
retrieve()	0.2 sec	3.0 sec
generate()	0.1 sec	1.5 sec
Which function has the largest total execution time, including its sub-functions?

A. main()

B. retrieve()

C. generate()

D. All three take equal time.
"""
"""
B. retrieve()

It has the largest cumulative time among the three individual functions: 3 seconds.

One subtle distinction:
- main() has the largest overall cumulative time (5 seconds), because it includes everything it calls.
- retrieve() is the slowest individual operation (3 seconds).
In a RAG application, this would make retrieval a strong candidate for optimisation.
Project 30.3 — Profiling memory usage
So far, we've measured execution time. But in AI applications, memory consumption is equally important.

Next, we'll compare:
- Lists
- Generators
- sys.getsizeof()
- Memory-efficient document processing
This is particularly relevant when processing large PDF collections
"""

"""
Ignore 90% of that table—you only need to look at two things: your own function names on the far right, and the cumtime column.
When you run cProfile in real life, treat it like a "Most Wanted" list for slow code. Here is the exact 3-step cheat sheet a developer uses when looking at this output:

1. Ignore the "System Noise" at the Top

Skip the first few lines (builtins.exec, <module>, main, Profiler.disable). Those are just the outer wrappers starting and stopping your program. They will always have the highest total time because they wrap everything else.

2. Scan the Right Side for Your Functions

Look down the filename:lineno(function) column until you see the names of functions you actually wrote:
• 30_cprofile.py:9(task_two)
• 30_cprofile.py:5(task_one)
• 30_cprofile.py:13(task_three)

3. Look at cumtime to Find the Bottleneck

Read the cumtime column next to your functions. Because you sorted by cumulative, the very first function of yours on the list is your #1 problem:
• task_two → 2.000s (The Culprit): Takes up more than half of your entire program's runtime. Fix this first.
• task_one → 1.000s: Second slowest.
• task_three → 0.501s: Fast enough to ignore for now.

The Only Other Number Worth Checking: ncalls

Glance at ncalls next to your function just to make sure you didn't accidentally call something 10,000 times inside a loop when you meant to call it once.
Bottom Line: Find your function name on the right → check its cumtime → optimize whichever one has the biggest number. Everything else is just supporting math.
"""

"""
Project 30.3 — Profiling memory usage
So far, we've measured execution time. But in AI applications, memory consumption is equally important.

Next, we'll compare:
- Lists
- Generators
- sys.getsizeof()
- Memory-efficient document processing
This is particularly relevant when processing large PDF collections.

FDE Academy
AdAd options
"""
"""
Project 30.3 — Profiling Memory Usage
So far, we've measured execution time using time.perf_counter() and cProfile.

Now let's measure how much memory Python objects consume.

This is particularly useful when processing thousands of PDFs, documents or chunks in a RAG pipeline.
Step 1. Create a file
04_python_engineering/30_memory_profiling.py
"""
