"""
Calculator Skill
=================
Safe arithmetic/math evaluation using Python's `ast` module to avoid
`eval()` security risks. Supports the standard `math` library functions.
No external dependencies.
"""

import ast
import math
import operator
import re

MANIFEST = {
    "name": "calculator",
    "description": "Evaluate math expressions safely (local, free).",
    "triggers": ["calculate", "what is", "compute", "evaluate", "math"],
}

_ALLOWED_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
    ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
    ast.FloorDiv: operator.floordiv, ast.USub: operator.neg, ast.UAdd: operator.pos,
}

_ALLOWED_FUNCS = {
    "sqrt": math.sqrt, "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "log": math.log, "log10": math.log10, "exp": math.exp, "abs": abs,
    "round": round, "floor": math.floor, "ceil": math.ceil,
    "pi": math.pi, "e": math.e, "factorial": math.factorial,
}


def match(text: str) -> bool:
    if "calculate" in text or "compute" in text or "evaluate" in text:
        return True
    # "what is 5 * 3 + 2"
    if "what is" in text and re.search(r"[\d+\-*/^%()]", text):
        return bool(re.search(r"\d+\s*[\+\-\*/\^%]\s*\d+", text))
    return False


def _eval_node(node):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.BinOp):
        op = _ALLOWED_OPS.get(type(node.op))
        if not op:
            raise ValueError("Operator not allowed")
        left, right = _eval_node(node.left), _eval_node(node.right)
        if type(node.op) == ast.Pow and (abs(left) > 1000 or abs(right) > 1000):
            raise ValueError("Exponent too large")
        return op(left, right)
    if isinstance(node, ast.UnaryOp):
        op = _ALLOWED_OPS.get(type(node.op))
        if not op:
            raise ValueError("Operator not allowed")
        return op(_eval_node(node.operand))
    if isinstance(node, ast.Call):
        func_name = node.func.id if isinstance(node.func, ast.Name) else None
        if func_name not in _ALLOWED_FUNCS:
            raise ValueError(f"Function '{func_name}' not allowed")
        args = [_eval_node(a) for a in node.args]
        return _ALLOWED_FUNCS[func_name](*args)
    if isinstance(node, ast.Name):
        if node.id in _ALLOWED_FUNCS:
            return _ALLOWED_FUNCS[node.id]
        raise ValueError(f"Name '{node.id}' not allowed")
    raise ValueError("Expression not allowed")


def handle(text: str, kernel) -> str:
    # Extract the math expression from the text
    expr = text
    for prefix in ["calculate", "compute", "evaluate", "what is", "math"]:
        if prefix in expr:
            expr = expr.split(prefix, 1)[1]
    expr = expr.strip().rstrip("?.!")
    # Normalize common words
    expr = expr.replace("x", "*").replace("^", "**")

    if not expr:
        return "What expression should I calculate?"

    try:
        tree = ast.parse(expr, mode="eval")
        result = _eval_node(tree.body)
        return f"{expr.strip()} = {result}"
    except Exception as e:
        return f"Couldn't evaluate '{expr}': {e}"
