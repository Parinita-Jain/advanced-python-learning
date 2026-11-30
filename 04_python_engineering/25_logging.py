"""
This is an important topic for GenAI engineering. When your RAG pipeline or AI agent fails, 
logging helps you identify what happened, where it happened and why.
Step 1: Understanding Logging
Imagine your application performs these operations:
1. Receives a user request.
2. Calls an LLM API.
3. Retrieves documents from ChromaDB.
4. Generates an answer.
5. Returns the response.
If something fails, using only print() statements becomes difficult to manage.

Python's logging module provides a structured way to record application events.
"""
"""
import logging

#logging.basicConfig(level=logging.DEBUG)

logging.basicConfig(level=logging.WARNING)

logging.debug("This is a debugging message")
logging.info("Application started")
logging.warning("API response is taking longer than expected")
logging.error("Unable to connect to database")
logging.critical("Application cannot continue")
"""
"""
3. Understand the five logging levels
Level	Purpose	Example
DEBUG	Detailed diagnostic information	Retrieved 5 documents
INFO	Normal application events	Application started
WARNING	Something unexpected, but application continues	API response is slow
ERROR	An operation failed	Database connection failed
CRITICAL	Serious failure	Application cannot continue
"""

"""
Why did DEBUG and INFO disappear?

Because the configured threshold is WARNING. 
Python displays messages at WARNING and above, while suppressing lower-severity messages.
"""
"""
print("==================")
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

logging.info("Application started")
logging.warning("LLM response is taking longer than expected")
logging.error("Unable to connect to ChromaDB")

"""
"""
Format	Meaning
%(asctime)s	Timestamp
%(levelname)s	Logging level
%(message)s	Actual log message

Knowledge check
"""
"""
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format="%(levelname)s - %(asctime)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    force=True
)

logging.info("Application started")
logging.warning("LLM response is taking longer than expected")
logging.error("Unable to connect to ChromaDB")

"""
"""
Step 3: Write logs to an external file
In real applications, logs should be preserved even after the application stops. Instead of displaying everything only in the terminal, we can save logs to a .log file.

Replace your code with:

"""
"""
import logging

logging.basicConfig(
    filename="employee_app.log",
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    force=True
)

logging.debug("Debugging employee application")
logging.info("Application started")
logging.warning("Employee record is incomplete")
logging.error("Database connection failed")
logging.critical("Application shutting down")
"""
"""
Important: By default, the file handler appends new messages to the existing file rather than overwriting it.
Knowledge check
"""
"""
import logging

logging.basicConfig(
    filename="employee_app.log",
    filemode="w",
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    force=True
)

logging.debug("Debugging employee application")
logging.info("Application started")
logging.warning("Employee record is incomplete")
logging.error("Database connection failed")
logging.critical("Application shutting down")

"""
"""
Exactly! filemode="w" opens the log file in write mode.
- "a" — Append new logs to existing content (default).
- "w" — Overwrite existing content.
- "x" — Create a new file; raises an error if the file already exists.
Step 4: Logging exceptions
This is particularly important when developing RAG pipelines and AI agents.

Suppose an API call fails because of an invalid input or network problem. We want to record the exception details, including the traceback.

Try this code:
"""
"""
import logging

logging.basicConfig(
    filename="employee_app.log",
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)s | %(message)s",
    force=True
)

try:
    result = 10 / 0

except ZeroDivisionError:
    logging.exception("An error occurred during calculation")

"""
"""
Open employee_app.log.

You'll see something similar to:
ERROR | An error occurred during calculation
Traceback (most recent call last):
...
ZeroDivisionError: division by zero


Important distinction:
logging.error("Calculation failed")



Records your message.
logging.exception("Calculation failed")



Records your message plus the exception traceback. Use it inside an except block.
Knowledge check
Where should you normally use logging.exception()?

Compare these:
try:    
    result = 10 / 0
except ZeroDivisionError:    
    logging.error("Calculation failed")



This records the error message only.

Now:
"""
"""
import logging

logging.basicConfig(
    filename="employee_app.log",
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)s | %(message)s",
    force=True
)
try:
    result = 10 / 0

except ZeroDivisionError:
    logging.exception("Calculation failed")

try:
    result = 10 / 0

except ZeroDivisionError:
    logging.error("Hi Hi Calculation failed")
"""
"""

Exception : This records the error message along with the traceback.
Error : only error is recorded.
Practical GenAI example:

try:
    response = llm.invoke("Explain RAG")

except Exception:
    logging.exception("LLM API call failed")

If the LLM API fails, the log helps you investigate the underlying issue.

Step 6: Logging with variables
In real applications, you'll frequently need to log dynamic information.

For example, how many documents were retrieved from ChromaDB?

documents_retrieved = 5

logging.info("Retrieved %d documents from ChromaDB", documents_retrieved)

Other useful placeholders:
Placeholder	Data type
%s	String
%d	Integer
%f	Float

You can also use multiple placeholders:
"""
"""
query = "What is RAG?"
documents = 5
duration = 1.25

logging.info(
    "Query: %s | Documents: %d | Duration: %.2f seconds",
    query,
    documents,
    duration
)
"""
"""INFO | Query: What is RAG? | Documents: 5 | Duration: 1.25 seconds
What is the advantage of this approach?
logging.info("Retrieved %d documents", count)



instead of:
logging.info(f"Retrieved {count} documents")

The advantage is that Python's logging module can defer string formatting until it 
determines that the message actually needs to be logged.

Let's understand with an example.
count = 5
logging.info("Retrieved %d documents", count)



Python first checks whether INFO logging is enabled. If INFO messages are disabled, it can avoid formatting the message unnecessarily.

With an f-string:
logging.info(f"Retrieved {count} documents")



The string is formatted immediately, even if INFO logging is disabled.

Important: Neither %d nor f-strings determine where the message is saved. That is controlled by logging configuration (filename, handlers, etc.).
Quick recap
Feature	%d formatting	f-string
Formatting	Deferred by logging	Immediate
Performance when level disabled	Can avoid formatting	Formatting still happens
Supported by logging	Yes	Yes

Next: Logging handlers
We'll learn how to send the same log messages to both:
1. The terminal (console).
2. A log file.
"""

"""
Step 7: Logging Handlers
So far, we've learned to send logs either to the terminal or to a file.

What if we want the same log messages to appear in both places simultaneously?

That's where logging handlers come in.
"""
"""
import logging

# Create logger
logger = logging.getLogger("EmployeeApp")
logger.setLevel(logging.DEBUG)

# Create console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.WARNING)

# Create file handler
file_handler = logging.FileHandler(
    "employee_app.log",
    mode="a"
)
file_handler.setLevel(logging.DEBUG)

# Define format
formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)

# Apply formatter to handlers
console_handler.setFormatter(formatter)
file_handler.setFormatter(formatter)

# Attach handlers to logger
logger.addHandler(console_handler)
logger.addHandler(file_handler)

# Generate logs
logger.debug("Application debugging started")
logger.info("Application started")
logger.warning("Employee record is incomplete")
logger.error("Database connection failed")
logger.critical("Application shutting down")
"""
r"""
Terminal output - 
(advanced-python-learning) C:\Users\hp\Documents\Austria\Advanced_python_learning>python 04_python_engineering\25_logging.py
2026-11-27 10:08:47,956 | WARNING | Employee record is incomplete
2026-11-27 10:08:47,956 | ERROR | Database connection failed
2026-11-27 10:08:47,956 | CRITICAL | Application shutting down

employee_log file : 

2026-11-27 10:07:49,170 | ERROR | Hi Hi Calculation failed
2026-11-27 10:08:47,937 | ERROR | Calculation failed
Traceback (most recent call last):
  File "C:\Users\hp\Documents\Austria\Advanced_python_learning\04_python_engineering\25_logging.py", line 203, in <module>
    result = 10 / 0
             ~~~^~~
ZeroDivisionError: division by zero
2026-11-27 10:08:47,956 | ERROR | Hi Hi Calculation failed
2026-11-27 10:08:47,956 | DEBUG | Application debugging started
2026-11-27 10:08:47,956 | DEBUG | Application debugging started
2026-11-27 10:08:47,956 | INFO | Application started
2026-11-27 10:08:47,956 | INFO | Application started
2026-11-27 10:08:47,956 | WARNING | Employee record is incomplete
2026-11-27 10:08:47,956 | WARNING | Employee record is incomplete
2026-11-27 10:08:47,956 | ERROR | Database connection failed
2026-11-27 10:08:47,956 | ERROR | Database connection failed
2026-11-27 10:08:47,956 | CRITICAL | Application shutting down
2026-11-27 10:08:47,956 | CRITICAL | Application shutting down

4. Understand the architecture
Logger — EmployeeApp

Receives all logging messages

ConsoleHandler - WARNING and above - Terminal

FileHandler - DEBUG and above - Log file

5. Understand the four important components
Component	Purpose
Logger	Generates and manages log messages
Handler	Determines where logs are sent
Formatter	Determines how logs look
Filter	Controls which records are allowed through

Notice that the logger has level DEBUG, while the two handlers have different levels.

A message must pass both the logger's threshold and the handler's threshold to be emitted.
"""

"""
4. Next topic: Rotating log files
One problem with ordinary log files is that they can grow indefinitely.

For a long-running RAG or Agentic AI application, this can consume significant disk space.

Python provides RotatingFileHandler to manage this automatically.

We'll cover:
- Maximum log file size.
- Automatic backup files.
- Keeping only a specified number of old logs.

Step 8: Rotating log files
Imagine your RAG application processes thousands of queries daily. Your employee_app.log file keeps growing.

Eventually, it could consume a lot of disk space.

Python provides RotatingFileHandler to automatically rotate log files when they reach a specified size.
1. Create a new experiment
In 25_logging.py, replace the previous code with:
"""
"""
import logging
from logging.handlers import RotatingFileHandler

# Create logger
logger = logging.getLogger("EmployeeApp")
logger.handlers.clear()
logger.setLevel(logging.DEBUG)

# Create rotating file handler
file_handler = RotatingFileHandler(
    "employee_app.log",
    maxBytes=1024,
    backupCount=3
)

# Formatter
formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)

file_handler.setFormatter(formatter)

# Attach handler
logger.addHandler(file_handler)

# Generate multiple log messages
for i in range(1, 101):
    logger.info(
        "Employee processing completed. Record number: %d",
        i
    )
"""
r"""
2. Run the program
python .\04_python_engineering\25_logging.py


Look inside your project root.

You may find:
employee_app.log

Current


employee_app.log.1

Backup 1

employee_app.log.2

Backup 2

employee_app.log.3

Backup 3


The exact number of backup files depends on how much logging data is generated.
3. Understand the parameters
Parameter	Meaning
filename	Main log file
maxBytes=1024	Maximum size of each log file (1 KB)
backupCount=3	Retain up to three backup files

When the current log file reaches its size limit:
1. The current file is renamed to .1.
2. Older backups are shifted to .2, .3, etc.
3. A new employee_app.log is created.
4. The oldest backup is discarded when necessary.
4. Why is this useful in AI applications?
Consider a RAG application:
- Every user query generates a log.
- Every document retrieval generates a log.
- Every LLM API call generates a log.
- Every error generates a log.
Without rotation, log files can grow indefinitely.

Rotating logs help control disk usage.
"""
"""
Step 9: Timed rotating log files
There is another useful handler: TimedRotatingFileHandler.

Instead of rotating based on file size, it rotates logs based on time.

For example:
- Every day
- Every hour
- Every week
- At midnight
Try this experiment
Replace your previous code with:
"""
"""
import logging
from logging.handlers import TimedRotatingFileHandler

logger = logging.getLogger("EmployeeApp")
logger.handlers.clear()
logger.setLevel(logging.DEBUG)

file_handler = TimedRotatingFileHandler(
    "employee_app.log",
    when="midnight",
    interval=1,
    backupCount=7
)

formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)

file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

logger.info("Employee application started")
logger.info("Processing employee records")

"""
"""
Understand the parameters
Parameter	Meaning
when="midnight"	Rotate at midnight
interval=1	Every one day
backupCount=7	Retain seven backup files

This is useful for long-running applications where you want separate logs for each day.

One important distinction: Unlike size-based rotation, 
timed rotation generally happens when a log record is emitted after the rollover time, 
not necessarily at the exact midnight instant.

Knowledge check
You are running a RAG application that generates a large volume of logs.

You want a new log file whenever the existing file reaches 10 MB.

Which handler should you use?

A. FileHandler

B. TimedRotatingFileHandler

C. RotatingFileHandler

D. StreamHandler

C — RotatingFileHandler.

Let's distinguish the handlers:
Handler	Purpose
FileHandler	Writes logs to a file
StreamHandler	Sends logs to the terminal or another stream
RotatingFileHandler	Rotates logs when a size limit is reached
TimedRotatingFileHandler	Rotates logs based on time

For your requirement:

RotatingFileHandler(
    "employee_app.log",
    maxBytes=10 * 1024 * 1024,  # 10 MB
    backupCount=5
)

This creates a new log file when the current file reaches approximately 10 MB.
Next: Project 25 — Step 10: Logging in FastAPI
We'll integrate logging into your FastAPI employee application, including:
- Logging incoming requests.
- Logging successful employee creation.
- Logging validation and application errors.
- Recording exceptions with tracebacks.
This will bring together Python logging and the FastAPI concepts you've already learned.
"""