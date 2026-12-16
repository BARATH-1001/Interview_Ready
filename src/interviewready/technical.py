"""Technical round: Python output, SQL, DSA, OOP, DBMS, OS and networks.

Python and SQL questions are generated from templates and their answers are
found by actually running the code (Python in a tiny sandboxed namespace,
SQL on an in-memory SQLite table), so the key can never be wrong. Concept
questions come from a hand-checked bank.
"""

from __future__ import annotations

import contextlib
import io
import random
import re
import sqlite3

from .bank import Question, mcq

# ---------------------------------------------------------------- Python output

PY_TEMPLATES = {
    1: [
        "x = {a}\ny = {b}\nprint(x // y, x % y)",
        "s = '{word}'\nprint(s[1:4])",
        "nums = [{a}, {b}, {c}]\nnums.append({d})\nprint(len(nums), nums[-1])",
        "print('{word}'.upper()[::-1])",
        "a = [{a}, {b}, {c}]\nprint(sum(a) // len(a))",
        "x = {a}\nx += {b}\nx *= 2\nprint(x)",
    ],
    2: [
        "nums = [{a}, {b}, {c}, {d}]\nprint([n * 2 for n in nums if n % 2 == 0])",
        "d = {{'a': {a}, 'b': {b}}}\nd['a'] += {c}\nprint(sorted(d.values()))",
        "s = '{word}'\nprint(s.count('{ch}'), s.find('{ch}'))",
        "def f(n):\n    return n if n < 2 else f(n - 1) + f(n - 2)\nprint(f({small}))",
        "t = ({a}, {b}, {c})\nx, *rest = t\nprint(x, rest)",
        "a = [{a}, {b}, {c}]\nb = a\nb.append({d})\nprint(len(a))",
        "print(list(range({small}, {big}, {step}))[1:4])",
    ],
    3: [
        "def add(x, items=[]):\n    items.append(x)\n    return len(items)\nadd({a})\nprint(add({b}))",
        "a = [[0] * 2] * 2\na[0][0] = {a}\nprint(a[1][0])",
        "x = {a}\ndef f():\n    x = {b}\n    return x\nf()\nprint(x)",
        "s = {{{a}, {b}, {a}, {c}}}\nprint(len(s))",
        "nums = [{a}, {b}, {c}, {d}]\nprint(sorted(nums, key=lambda n: -n)[1])",
        "gen = (i * i for i in range({small}))\nprint(sum(gen), sum(gen))",
        "print({a} if {b} > {c} else {c}, bool([]), bool('0'))",
    ],
}
WORDS = ["chennai", "python", "placement", "interview", "banana", "engineer", "college"]
SAFE_BUILTINS = {"print": print, "len": len, "sum": sum, "sorted": sorted, "range": range,
                 "list": list, "bool": bool}


def _run_py(code: str) -> str:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        exec(code, {"__builtins__": SAFE_BUILTINS})  # noqa: S102 - our own templates only
    return buf.getvalue().strip()


def python_output(rng: random.Random, level: int) -> Question:
    tpl = rng.choice(PY_TEMPLATES[level])
    word = rng.choice(WORDS)
    vals = {"a": rng.randint(5, 30), "b": rng.randint(2, 9), "c": rng.randint(1, 20), "d": rng.randint(2, 40),
                "word": word, "ch": rng.choice(sorted(set(word))), "small": rng.randint(4, 8),
                "step": rng.choice([2, 3, 4]), "big": rng.randint(20, 40)}
    code = tpl.format(**vals)
    ans = _run_py(code)
    wrong = _py_distractors(rng, code, ans)
    opts, k = mcq(rng, ans, wrong, str, fallback=("Error", "None", "[]"))
    return Question("technical", "Python output", level, "What does this Python code print?", opts, k,
                    "Verified by running the code.", code=code)


def _py_distractors(rng: random.Random, code: str, ans: str) -> list[str]:
    out = []
    # mutate the integers in the code and rerun: plausible near-misses
    ints = list(re.finditer(r"\b\d+\b", code))
    for _ in range(30):
        if not ints:
            break
        m = rng.choice(ints)
        n = int(m.group())
        alt = code[:m.start()] + str(n + rng.choice([-1, 1, 2])) + code[m.end():]
        try:
            r = _run_py(alt)
        except Exception:  # noqa: BLE001
            continue
        if r and r != ans and r not in out:
            out.append(r)
        if len(out) == 3:
            break
    toks = ans.split()
    if ans.lstrip("-").isdigit():
        out.append(str(int(ans) + 1))
    elif len(toks) == 2:
        out.append(f"{toks[1]} {toks[0]}")
    else:
        out.append("None")
    return out


# ---------------------------------------------------------------- SQL

EMP = [
    (1, "Arjun", "IT", 52000, "Chennai"), (2, "Priya", "HR", 41000, "Bengaluru"),
    (3, "Karthik", "IT", 61000, "Chennai"), (4, "Ananya", "Sales", 38000, "Pune"),
    (5, "Rahul", "IT", 45000, "Pune"), (6, "Divya", "HR", 47000, "Chennai"),
    (7, "Vikram", "Sales", 55000, "Bengaluru"), (8, "Meena", "IT", 70000, "Bengaluru"),
]
SQL_TEMPLATES = {
    1: ["SELECT COUNT(*) FROM emp WHERE dept = '{dept}';",
        "SELECT MAX(salary) FROM emp WHERE city = '{city}';",
        "SELECT name FROM emp ORDER BY salary DESC LIMIT 1;"],
    2: ["SELECT dept, COUNT(*) FROM emp GROUP BY dept HAVING COUNT(*) > {n} ORDER BY dept;",
        "SELECT COUNT(DISTINCT city) FROM emp WHERE salary > {sal};",
        "SELECT name FROM emp WHERE salary BETWEEN {lo} AND {hi} ORDER BY name;"],
    3: ["SELECT salary FROM emp ORDER BY salary DESC LIMIT 1 OFFSET 1;",
        "SELECT name FROM emp e WHERE salary > (SELECT AVG(salary) FROM emp WHERE dept = e.dept) ORDER BY name;",
        "SELECT dept FROM emp GROUP BY dept ORDER BY AVG(salary) DESC LIMIT 1;"],
}


def _run_sql(q: str) -> str:
    con = sqlite3.connect(":memory:")
    con.execute("CREATE TABLE emp (id INT, name TEXT, dept TEXT, salary INT, city TEXT)")
    con.executemany("INSERT INTO emp VALUES (?,?,?,?,?)", EMP)
    rows = con.execute(q).fetchall()
    con.close()
    return "; ".join(", ".join(str(v) for v in r) for r in rows) or "(no rows)"


TABLE_MD = ("Table emp(id, name, dept, salary, city):\n" +
            "\n".join(f"{i} | {n} | {d} | {s} | {c}" for i, n, d, s, c in EMP))


def sql_output(rng: random.Random, level: int) -> Question:
    tpl = rng.choice(SQL_TEMPLATES[level])
    q = tpl.format(dept=rng.choice(["IT", "HR", "Sales"]), city=rng.choice(["Chennai", "Pune", "Bengaluru"]),
                   n=rng.choice([1, 2]), sal=rng.choice([40000, 45000, 50000]),
                   lo=rng.choice([40000, 45000]), hi=rng.choice([55000, 60000]))
    ans = _run_sql(q)
    wrong = []
    for alt in (q.replace("DESC", "ASC") if "DESC" in q else q.replace("ORDER BY", "ORDER BY salary DESC,"),
                q.replace(">", ">=") if ">" in q else q.replace("=", "<>", 1),
                q.replace("OFFSET 1", "OFFSET 2") if "OFFSET" in q else q.replace("WHERE", "WHERE NOT", 1)):
        try:
            r = _run_sql(alt)
        except sqlite3.Error:
            continue
        if r != ans:
            wrong.append(r)
    if ans.isdigit():
        wrong += [str(int(ans) + 1), str(max(int(ans) - 1, 0))]
    opts, k = mcq(rng, ans, wrong, str, fallback=("(no rows)", "Syntax error", "NULL"))
    return Question("technical", "SQL", level, "What does this query return on the table below?", opts, k,
                    "Verified by running the query on SQLite.", code=q + "\n\n" + TABLE_MD)


# ---------------------------------------------------------------- concept bank
# (level, topic, question, answer, wrong answers, explanation)
CONCEPTS = [
    (1, "DSA", "What is the time complexity of binary search on a sorted array of n items?", "O(log n)",
     ["O(n)", "O(n log n)", "O(1)"], "Each step halves the search range."),
    (1, "DSA", "Which data structure works on Last In, First Out (LIFO)?", "Stack",
     ["Queue", "Array", "Linked list"], "The last item pushed is the first popped."),
    (1, "DSA", "Which data structure is used for Breadth-First Search (BFS)?", "Queue",
     ["Stack", "Heap", "Hash table"], "BFS visits nodes level by level using a FIFO queue."),
    (2, "DSA", "What is the worst-case time complexity of quicksort?", "O(n²)",
     ["O(n log n)", "O(n)", "O(log n)"], "Bad pivots (e.g. already sorted input) give n² comparisons."),
    (2, "DSA", "Average time to look up a key in a hash table?", "O(1)",
     ["O(log n)", "O(n)", "O(n log n)"], "Hashing jumps straight to the bucket on average."),
    (2, "DSA", "Which sorting algorithm is stable and always O(n log n)?", "Merge sort",
     ["Quicksort", "Heap sort", "Selection sort"], "Merge sort keeps equal items in order and never degrades."),
    (2, "DSA", "In a min-heap, where is the smallest element?", "At the root",
     ["At a leaf", "At the last index", "Anywhere"], "The heap property keeps the minimum at the root."),
    (3, "DSA", "Which algorithm finds the shortest path in a graph with non-negative edge weights?",
     "Dijkstra's algorithm", ["Kruskal's algorithm", "Depth-first search", "Prim's algorithm"],
     "Dijkstra greedily settles the closest unvisited node."),
    (3, "DSA", "Space complexity of a recursive function with recursion depth n (constant work per call)?",
     "O(n)", ["O(1)", "O(log n)", "O(n²)"], "Each pending call keeps a stack frame."),
    (3, "DSA", "Which technique does the 0/1 knapsack problem use for an exact efficient solution?",
     "Dynamic programming", ["Greedy choice", "Binary search", "Backtracking only"],
     "Greedy fails for 0/1 knapsack; DP over capacity solves it in O(nW)."),
    (1, "OOP", "Which OOP idea hides internal details and exposes only what is needed?", "Encapsulation",
     ["Inheritance", "Polymorphism", "Recursion"], "Encapsulation bundles data with methods and hides internals."),
    (1, "OOP", "A child class reusing code from a parent class is called…", "Inheritance",
     ["Abstraction", "Overloading", "Composition"], "The child inherits the parent's attributes and methods."),
    (2, "OOP", "Same method name, different behaviour in subclasses is…", "Method overriding (runtime polymorphism)",
     ["Method overloading", "Encapsulation", "Abstraction"], "Subclasses override the parent's method."),
    (2, "OOP", "Can you create an object of an abstract class in Java?", "No",
     ["Yes", "Only with new", "Only if it has a constructor"], "Abstract classes must be subclassed first."),
    (3, "OOP", "Which SOLID principle says a class should have only one reason to change?",
     "Single Responsibility", ["Open/Closed", "Liskov Substitution", "Dependency Inversion"],
     "One class, one job."),
    (1, "DBMS", "Which SQL command removes all rows but keeps the table structure?", "TRUNCATE",
     ["DROP", "DELETE TABLE", "REMOVE"], "TRUNCATE empties the table; DROP removes it entirely."),
    (1, "DBMS", "A column that uniquely identifies each row is the…", "Primary key",
     ["Foreign key", "Index", "Candidate view"], "A primary key is unique and not null."),
    (2, "DBMS", "Which normal form removes partial dependency on a composite key?", "2NF",
     ["1NF", "3NF", "BCNF"], "2NF: every non-key column depends on the whole key."),
    (2, "DBMS", "Which JOIN returns all rows of the left table, even without a match?", "LEFT JOIN",
     ["INNER JOIN", "RIGHT JOIN", "CROSS JOIN"], "Unmatched right-side columns become NULL."),
    (2, "DBMS", "WHERE vs HAVING: which one filters groups after GROUP BY?", "HAVING",
     ["WHERE", "ORDER BY", "LIMIT"], "WHERE filters rows before grouping; HAVING filters groups."),
    (3, "DBMS", "The 'I' in ACID stands for…", "Isolation", ["Integrity", "Indexing", "Inheritance"],
     "Atomicity, Consistency, Isolation, Durability."),
    (3, "DBMS", "Which index type usually backs a PRIMARY KEY in MySQL InnoDB?", "Clustered B+ tree index",
     ["Hash index", "Bitmap index", "No index"], "InnoDB stores rows in primary-key order in a B+ tree."),
    (1, "OS", "Which of these is NOT an operating system?", "MySQL", ["Linux", "Windows", "Android"],
     "MySQL is a database system, not an operating system."),
    (2, "OS", "A situation where processes wait for each other forever is a…", "Deadlock",
     ["Race condition", "Page fault", "Context switch"], "Each holds a resource the other needs."),
    (2, "OS", "Which scheduling algorithm can cause starvation of long jobs?", "Shortest Job First",
     ["Round Robin", "First Come First Served", "FIFO queue"], "Short jobs keep jumping ahead."),
    (3, "OS", "What is thrashing?", "Too much paging, so the CPU mostly waits for memory",
     ["A CPU overheating", "A deadlock between threads", "Disk fragmentation"],
     "The working set does not fit in RAM, so pages swap constantly."),
    (3, "OS", "Difference between a process and a thread?", "Threads share their process's memory",
     ["Processes share memory, threads do not", "Threads cannot run in parallel", "They are the same"],
     "Threads of one process share address space; processes are isolated."),
    (1, "Networks", "Which protocol is used to load secure web pages?", "HTTPS", ["FTP", "SMTP", "HTTP"],
     "HTTPS is HTTP over TLS."),
    (1, "Networks", "What does DNS do?", "Turns domain names into IP addresses",
     ["Encrypts traffic", "Assigns MAC addresses", "Sends email"], "DNS is the internet's phone book."),
    (2, "Networks", "TCP vs UDP: which one guarantees ordered, reliable delivery?", "TCP",
     ["UDP", "Both", "Neither"], "TCP uses acknowledgements and retransmission."),
    (2, "Networks", "How many layers does the OSI model have?", "7", ["4", "5", "6"],
     "Physical, Data link, Network, Transport, Session, Presentation, Application."),
    (3, "Networks", "Which HTTP status code means 'Not Found'?", "404", ["200", "500", "301"],
     "4xx are client errors; 404 means the resource does not exist."),
    (3, "Networks", "Which device works at the network layer and routes between networks?", "Router",
     ["Switch", "Hub", "Repeater"], "Routers forward packets using IP addresses."),
    (1, "Python", "Which Python type is immutable?", "tuple", ["list", "dict", "set"],
     "Tuples cannot be changed after creation."),
    (2, "Python", "What does 'is' compare in Python?", "Whether two names point to the same object",
     ["Whether values are equal", "Types only", "Memory size"], "Use == for value equality."),
    (3, "Python", "What is the GIL in CPython?", "A lock letting one thread run Python bytecode at a time",
     ["A garbage collector", "A package manager", "A type checker"],
     "The Global Interpreter Lock limits CPU-bound threading."),
]


def concept(rng: random.Random, level: int, topic: str | None = None) -> Question:
    pool = [c for c in CONCEPTS if c[0] == level and (topic is None or c[1] == topic)]
    if not pool:
        pool = [c for c in CONCEPTS if topic is None or c[1] == topic]
    lv, tp, text, ans, wrong, why = rng.choice(pool)
    opts, k = mcq(rng, ans, list(wrong), str)
    return Question("technical", tp, lv, text, opts, k, why)


GENERATORS = {
    "Python output": python_output,
    "SQL": sql_output,
    "DSA": lambda r, lv: concept(r, lv, "DSA"),
    "OOP": lambda r, lv: concept(r, lv, "OOP"),
    "DBMS": lambda r, lv: concept(r, lv, "DBMS"),
    "OS": lambda r, lv: concept(r, lv, "OS"),
    "Networks": lambda r, lv: concept(r, lv, "Networks"),
    "Python concepts": lambda r, lv: concept(r, lv, "Python"),
}


def make(rng: random.Random, level: int, topic: str | None = None) -> Question:
    topic = topic or rng.choice(list(GENERATORS))
    q = GENERATORS[topic](rng, level)
    return q
