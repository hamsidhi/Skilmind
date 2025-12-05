import sys
import uuid

# Adds the project root to the path for absolute imports
sys.path.insert(0, ".")

# Assuming chroma_manager is correctly initialized in backend/rag/chroma_manager.py
from backend.rag.chroma_manager import chroma_manager

def ingest_book_content():
    """
    Simulates the ingestion of chunks from a Python book into the 'books' collection
    in ChromaDB.
    """
    
    # --- EXPANDED BOOK CHUNKS ---
    book_chunks = [
        # Chapter 1: Setup and Basics (Relevant to Curriculum Module 1)
        {
            "title": "Installation and REPL",
            "content": "To start with Python, install the latest version from python.org. Use the REPL (Read-Eval-Print Loop) by typing 'python' in your terminal for interactive testing.",
            "chapter": "Chapter 1: Getting Started"
        },
        {
            "title": "VS Code and Project Setup",
            "content": "VS Code is the recommended IDE. Install the Python extension. Always use virtual environments (venv) to isolate dependencies for each project.",
            "chapter": "Chapter 1: Getting Started"
        },
        # Chapter 2: Variables and Types (Relevant to Curriculum Module 2)
        {
            "title": "Variables in Python",
            "content": "Variables are containers for storing data values. In Python, you create a variable by assigning a value using the '=' operator. Python uses dynamic typing, so you don't declare the type.",
            "chapter": "Chapter 2: Variables & Types"
        },
        {
            "title": "Numeric Data Types (int and float)",
            "content": "Python has two main numeric types: **int** (for whole numbers) and **float** (for decimals). Floating-point arithmetic may have precision issues; use the `round()` function when necessary.",
            "chapter": "Chapter 2: Variables & Types"
        },
        {
            "title": "Strings and Basic Formatting",
            "content": "Strings are sequences of characters. They are immutable. Use **f-strings** (f'...') for readable and efficient string formatting.",
            "chapter": "Chapter 2: Variables & Types"
        },
        # Chapter 3: Operators and Logic (Relevant to Curriculum Module 3)
        {
            "title": "Arithmetic Operators and Precedence",
            "content": "Standard operators are +, -, *, /. Also use // for floor division and % for the modulus (remainder). Operator precedence follows mathematical rules (PEMDAS).",
            "chapter": "Chapter 3: Operators & Logic"
        },
        {
            "title": "Comparison and Logical Operators",
            "content": "Comparison operators (==, !=, >, <) return a boolean (True/False). Logical operators **and**, **or**, and **not** combine boolean results. Python uses short-circuit evaluation.",
            "chapter": "Chapter 3: Operators & Logic"
        },
        # Chapter 4: Control Flow (Relevant to Curriculum Module 4)
        {
            "title": "If/Elif/Else Statements",
            "content": "Conditional statements execute code based on whether a condition is True. Indentation defines the scope of `if`, `elif`, and `else` blocks.",
            "chapter": "Chapter 4: Control Flow"
        },
        {
            "title": "For Loops and Iteration",
            "content": "**For loops** are used to iterate over sequence elements. The `range()` function is often used to generate a sequence of numbers for loops.",
            "chapter": "Chapter 4: Control Flow"
        },
        {
            "title": "While Loops and Control",
            "content": "**While loops** repeat as long as a specified condition is true. Use the **break** statement to exit a loop early, and **continue** to skip the current iteration.",
            "chapter": "Chapter 4: Control Flow"
        },
        # Chapter 5: Collections (Relevant to Curriculum Module 5)
        {
            "title": "Lists (Mutable Sequences)",
            "content": "Lists are ordered, mutable sequences that can store mixed data types. Common methods include `.append()`, `.extend()`, `.pop()`, and `.remove()`. Use slicing for sub-lists.",
            "chapter": "Chapter 5: Collections"
        },
        {
            "title": "Dictionaries (Key-Value Pairs)",
            "content": "Dictionaries are unordered collections of key-value pairs. Keys must be immutable and unique. Access values using brackets or the safer `.get()` method.",
            "chapter": "Chapter 5: Collections"
        },
        {
            "title": "Tuples and Sets",
            "content": "**Tuples** are ordered and immutable, often used for fixed collections or function returns. **Sets** are unordered, mutable collections of unique elements (good for duplicate removal).",
            "chapter": "Chapter 5: Collections"
        },
        {
            "title": "List and Dictionary Comprehensions",
            "content": "Comprehensions provide a concise way to create lists or dictionaries based on existing iterables. They are highly efficient and Pythonic.",
            "chapter": "Chapter 5: Collections"
        }
    ]

    print(f"Loading {len(book_chunks)} book content chunks into ChromaDB...")

    for idx, chunk in enumerate(book_chunks):
        text = f"Title: {chunk['title']}\nChapter: {chunk['chapter']}\nContent: {chunk['content']}"
        
        # Use UUID for robust document IDs
        document_id = str(uuid.uuid4())
        
        metadata = {
            "source": "Python For Dummies (Sample)",
            "chapter": chunk["chapter"],
            "topic": chunk["title"]
        }

        chroma_manager.add_document_to_collection(
            collection_name="books",
            document_id=document_id,
            text=text,
            metadata=metadata
        )

    print(f"✅ Successfully ingested {len(book_chunks)} book content chunks into 'books' collection!")

if __name__ == "__main__":
    ingest_book_content()