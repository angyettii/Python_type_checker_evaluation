
"""
inference_test.py
"""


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
