import subprocess
import shutil
import os


TEST_FILE_NAME = "inference_test.py"
RESULT_FILE_NAME = "inference_results.txt"

TEST_FILE_CONTENT = """
\"\"\"
inference_test.py
\"\"\"


def test_list_mutation():
    # TEST 1: List Homogeneity
    # Starts as list[int], then adds str.
    values = []
    values.append(1)
    values.append("two") 
    return values

def test_op_error(x):
    # TEST 2: Unannotated Body
    # x is unknown, but usage suggests int.
    return x + 1 + "string"

def test_reassignment():
    # TEST 3: Flow-Sensitive Typing
    # Variable changes type from int to str.
    data = 100
    data = "now a string"  
    return data.upper()

# --- REMOVED CRASHING TEST ---
# def test_return_propagation():
#     val = test_reassignment()
#     return val / 2
# -----------------------------


def test_dict_vs_object():
    # TEST 5: Dictionary Keys
    user = {"name": "Alice", "id": 123}
    print(user["nmae"]) 
    return user["name"] + 1

def test_optional_handling(flag):
    # TEST 6: Implicit Optional (None)
    result = None
    if flag:
        result = "Success"
    return result.upper()

def test_tuple_immutability():
    # TEST 7: Tuple Strictness
    coords = (10, 20)
    coords[0] = 5
    return coords


class Processor:
    def __init__(self):
        self.data = []

    def load(self):
        # TEST 8: Attribute Definition
        self.status = "ready"

    def process(self):
        # Error: 'status' might not exist if load() wasn't called.
        if self.status == "ready":
            print("Processing")

def test_class_flow():
    p = Processor()
    # We call process() without calling load() first.
    p.process()
"""

COMMANDS = [
    {
        "name": "Mypy (Standard)",
        "cmd": ["mypy", TEST_FILE_NAME, "--ignore-missing-imports"],
        "desc": "Standard strictness. Often ignores unannotated functions."
    },
    {
        "name": "Mypy (Strict)",
        "cmd": ["mypy", TEST_FILE_NAME, "--check-untyped-defs", "--ignore-missing-imports"],
        "desc": "Rigid Enforcer. Checks unannotated bodies."
    },
    {
        "name": "Pytype",
        "cmd": ["pytype", TEST_FILE_NAME, "--keep-going"],
        "desc": "The Simulator (should not crash now)."
    },
    {
        "name": "Pyrefly",
        "cmd": ["pyrefly", "check", TEST_FILE_NAME], 
        "desc": "The Smart Inferrer."
    },
    {
        "name": "Ty",
        "cmd": ["ty", "check", TEST_FILE_NAME],
        "desc": "The Passive Linter."
    }
]

def create_test_file():
    print(f"--- Creating {TEST_FILE_NAME} ---")
    with open(TEST_FILE_NAME, "w") as f:
        f.write(TEST_FILE_CONTENT)

def run_checkers():
    results = []
    summary = []
    
    print(f"\n{'TOOL':<20} | {'ERRORS':<10} | {'STATUS'}")
    print("-" * 50)

    for tool in COMMANDS:
        header = f"\n{'='*60}\nTOOL: {tool['name']}\nDESCRIPTION: {tool['desc']}\nCOMMAND: {' '.join(tool['cmd'])}\n{'='*60}\n"
        
        if shutil.which(tool["cmd"][0]) is None:
            output = f"!! {tool['cmd'][0]} is not installed or not found in PATH !!\n"
            status = "NOT FOUND"
            error_count = "-"
        else:
            try:
                # Run the command
                process = subprocess.run(
                    tool["cmd"],
                    capture_output=True,
                    text=True,
                    timeout=60
                )
                output = process.stdout + process.stderr
                if not output.strip():
                    output = "Success: no issues found.\n"
                
                # Count errors for summary
                error_count = output.count("error") + output.count("Error")
                status = "CLEAN" if error_count == 0 else "FOUND BUGS"
                if "FAILED" in output or "traceback" in output.lower():
                    status = "CRASHED"
                

            except Exception as e:
                output = f"Execution Failed: {e}\n"
                status = "ERROR"
                error_count = "-"

        # Add to summary printing
        print(f"{tool['name']:<20} | {error_count:<10} | {status}")
        
        # Add to file results
        results.append(header + output)

    return results

def save_results(results):
    print(f"\n--- Saving full details to {RESULT_FILE_NAME} ---")
    with open(RESULT_FILE_NAME, "w") as f:
        f.write(f"Test File: {TEST_FILE_NAME}\n")
        f.write("\n".join(results))
    print("Done.")

if __name__ == "__main__":
    create_test_file()
    output_data = run_checkers()
    save_results(output_data)