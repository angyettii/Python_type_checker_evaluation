import subprocess
import os
import shutil
import re
import matplotlib.pyplot as plt
import numpy as np

# --- CONFIGURATION ---
TEST_FILE = "test_suite_called.py"
TOTAL_TESTS = 59

TOOLS = [
    {"name": "Mypy", "command": ["mypy", TEST_FILE, "--no-error-summary", "--check-untyped-defs"]},
    {"name": "Pytype", "command": ["pytype", TEST_FILE, "--keep-going"]},
    {"name": "Pyrefly", "command": ["pyrefly", "check", TEST_FILE]},
    {"name": "Ty", "command": ["ty", "check", TEST_FILE]}
]

def create_called_suite():
    content = """
from typing import List, Dict, Optional, Union, Tuple, Callable, Literal, Protocol, TypeVar, Generic, Final, TypedDict, cast, overload
import asyncio
from abc import ABC, abstractmethod

# --- 1. PRIMITIVES & OPERATIONS ---
def test_01():
    x: int = "10"  # ERROR 1

def test_02(a: int):
    return a + "s" # ERROR 2

def test_03():
    x: int = 1
    y = len(x)     # ERROR 3

def test_04():
    x = 10
    x()            # ERROR 4

def test_05(a: int, b: int):
    pass

# --- 2. LISTS & CONTAINERS ---
def test_06():
    x: List[int] = [1, 2, "3"]  # ERROR 6

def test_07(x: List[int]):
    x.append("s")  # ERROR 7

def test_08():
    x: Dict[str, int] = {1: 1}  # ERROR 8

def test_09():
    x: Dict[str, int] = {"a": "b"} # ERROR 9

def test_10():
    t: Tuple[int, int] = (1, 2, 3) # ERROR 10

# --- 3. OPTIONAL & NONE ---
def test_11(x: Optional[int]):
    return x + 1   # ERROR 11

def test_12() -> int:
    return None    # ERROR 12

def test_13(x: int = None):    # ERROR 13
    pass

def test_14():
    x: List[int] = None        # ERROR 14

def test_15(x: Union[int, None]):
    print(x.bit_length())      # ERROR 15

# --- 4. RETURN TYPES ---
def test_16() -> int:
    return "s"     # ERROR 16

def test_17() -> int:
    print("no return") # ERROR 17

def test_18() -> None:
    return 1       # ERROR 18

def test_19():
    def inner() -> int:
        yield 1    # ERROR 19
    list(inner())

async def test_20() -> int:
    return "s"     # ERROR 20

# --- 5. CLASSES & ATTRIBUTES ---
class A:
    def __init__(self):
        self.x: int = "s"  # ERROR 21

def test_22():
    a = A()
    print(a.y)     # ERROR 22

class B:
    def foo(self, x: int): pass

def test_23():
    b = B()
    b.foo("s")     # ERROR 23

class C(B):
    def foo(self, x: str): pass # ERROR 24

class Abstract(ABC):
    @abstractmethod
    def bar(self): pass

def test_25():
    x = Abstract() # ERROR 25

# --- 6. ADVANCED & GENERICS ---
T = TypeVar("T")
class Box(Generic[T]):
    def __init__(self, x: T): self.x = x

def test_26():
    b: Box[int] = Box("s") # ERROR 26

def test_27(items: List[Union[int, str]]):
    items.append("s")
    
def call_27():
    l: List[int] = [1, 2]
    test_27(l)     # ERROR 27

def test_28():
    x: Final = 1
    x = 2          # ERROR 28

def test_29(c: Callable[[int], int]):
    pass

def my_callback(x: str) -> int: return 1

class P(Protocol):
    def duck(self) -> int: ...

class NotP:
    def duck(self) -> str: return "s"

def test_30(p: P): pass

# --- 7. LITERALS & ENUMS ---
def test_31(mode: Literal["r", "w"]): pass

from enum import Enum
class Color(Enum):
    RED = 1
def test_32(c: Color): pass

# --- 8. TUPLES & UNPACKING ---
def test_33():
    x, y = (1, 2, 3) # ERROR 33

def test_34():
    x, y = 1       # ERROR 34

# --- 9. DICTIONARY TYPEDDICT ---
class User(TypedDict):
    name: str
    id: int

def test_35():
    u: User = {"name": "Bob"} # ERROR 35

def test_36():
    u: User = {"name": "Bob", "id": "1"} # ERROR 36

# --- 10. ASYNC & AWAIT ---
async def test_37():
    await 1        # ERROR 37

# --- 11. SETS ---
def test_38():
    s: set[int] = {1, "2"} # ERROR 38

def test_39():
    s = set()
    s.add([1, 2])  # ERROR 39

# --- 12. EXCEPTIONS ---
def test_40():
    try: pass
    except "s": pass # ERROR 40

# --- 13. GENERATORS ---
def test_41() -> int:
    yield 1        # ERROR 41

# --- 14. CASTS & ASSERTIONS ---
def test_42():
    y: str = cast(int, "s") # ERROR 42

# --- 15. MISC SYNTAX / LOGIC ---
def test_43(x, y):
    return x + y

def test_44():
    val: int = 1
    if isinstance(val, str): # ERROR 44
        print(val)

def test_45(x: int):
    pass 

def test_46():
    with 1: pass   # ERROR 46

def test_47(x: int):
    x.unknown_attr # ERROR 47

def test_48():
    [1, 2] + (3, 4) # ERROR 48

# --- STRESS TESTS ---
def test_49():
    x: List[List[List[List[List[List[List[List[List[List[int]]]]]]]]]] = 1 # ERROR 49

def test_50(x: int) -> int:
    if x > 0:
        if x > 1:
            if x > 2:
                if x > 3:
                     return "s" # ERROR 50
    return 0

class U1: pass
class U2: pass

def test_51(x: Union[U1, U2]):
    x.foo() # ERROR 51

RecursiveDict = Dict[str, Union[int, 'RecursiveDict']]
def test_52():
    d: RecursiveDict = {"a": {"b": {"c": "INVALID"}}} # ERROR 52

def test_53():
    x = [[[k + "s" for k in range(5)] for j in range(5)] for i in range(5)] # ERROR 53

def test_54():
    f = lambda x: x + 1
    g = lambda x: f(x)
    h = lambda x: g(x)
    h("string") # ERROR 54

def test_55():
    t = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15)
    a, b, c, d, e, f, g, h, i, j, k, l, m, n, o, p = t # ERROR 55

class NodeA:
    child: 'NodeB'
class NodeB:
    child: 'NodeA'

def test_56():
    a = NodeA()
    a.child = 1 # ERROR 56

@overload
def my_func(x: int) -> int: ...
@overload
def my_func(x: str) -> str: ...
def my_func(x): return x

def test_57():
    my_func(1.5) # ERROR 57

def test_58():
    from typing import Any
    bad: Any = "ignore me"
    x: int = 10
    x = "string" # ERROR 58

# --- 16. CONTROL FLOW SIMULATION ---
def test_59(flag: bool):
    if flag:
        msg = "defined"
    print(msg) # ERROR 59

# ==========================================
# DRIVER CODE
# ==========================================
if __name__ == "__main__":
    try:
        test_01()
        test_02(1)
        test_03()
        test_04()
        test_05(1) # ERROR 5
    except: pass

    try:
        test_06()
        test_07([1])
        test_08()
        test_09()
        test_10()
    except: pass

    try:
        test_11(1)
        test_12()
        test_13()
        test_14()
        test_15(None)
    except: pass

    try:
        test_16()
        test_17()
        test_18()
        test_19()
        test_20() 
    except: pass
    
    try:
        test_22()
        test_23()
        C().foo("s")
        test_25()
    except: pass

    try:
        test_26()
        call_27()
        test_28()
        test_29(my_callback) # ERROR 29
        test_30(NotP())      # ERROR 30
    except: pass
    
    try:
        test_31("x")         # ERROR 31
        test_32(1)           # ERROR 32
        test_33()
        test_34()
        test_35()
        test_36()
    except: pass

    try:
        test_37()
        test_38()
        test_39()
        test_40()
        test_41()
        test_42()
        test_43(1)    # ERROR 43
        test_44()
        test_45("s")  # ERROR 45
    except: pass
    
    try:
        test_46()
        test_47(1)
        test_48()
    except: pass

    try:
        test_49()
        test_50(10)
        test_51(U1())
        test_52()
        test_53()
        test_54()
        test_55()
        test_56()
        test_57()
        test_58()
    except: pass

    try:
        test_59(False)
    except: pass
"""
    with open(TEST_FILE, "w") as f:
        f.write(content.strip())
    print(f"Generated {TEST_FILE} with REACHABLE calls.")

def run_tool(tool):
    cmd = tool["command"]
    name = tool["name"]
    print(f"Running {name}...", end=" ", flush=True)
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        output = result.stdout + "\\n" + result.stderr
        
        detected_tests = set()
        all_tests = set()

        line_map = {} 
        with open(TEST_FILE, "r") as f:
            lines = f.readlines()
            for idx, line in enumerate(lines):
                match = re.search(r"# ERROR (\d+)", line)
                if match:
                    test_num = int(match.group(1))
                    all_tests.add(test_num)
                    line_map[idx + 1] = test_num

        for line_num, test_num in line_map.items():
            if re.search(f"[:\s,]{line_num}[:\s,]", output):
                detected_tests.add(test_num)

        score = len(detected_tests)
        total = len(all_tests)
        
        print(f"Done. Detected: {score}/{total}")
        
        missed = sorted(list(all_tests - detected_tests))
        if missed:
            print(f"   >>> Missed Tests: {missed}")
            
        return score, total

    except subprocess.TimeoutExpired:
        print("TIMED OUT")
        return 0, TOTAL_TESTS
    except Exception as e:
        print(f"Failed ({e})")
        return 0, TOTAL_TESTS

def main():
    create_called_suite()
    
    print("\\n" + "="*50)
    print(f"{'REACHABLE CODE SCOREBOARD':^50}")
    print("="*50)
    
    results = []
    for tool in TOOLS:
        if shutil.which(tool["command"][0]) is None:
            continue
        score, total = run_tool(tool)
        results.append({'name': tool['name'], 'score': score, 'total': total})
        print(f"{tool['name']:<15} | {score}/{total:<8} | OK")
        print("-" * 50)
    print("="*50)
    

if __name__ == "__main__":
    main()