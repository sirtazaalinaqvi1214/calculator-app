"""Safe arithmetic evaluator. Parses with `ast`; never uses eval()."""
import ast
import math
import operator

MAX_LENGTH = 200
MAX_EXPONENT = 1000

BINARY_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}
FUNCTIONS = {
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log10,
    "ln": math.log,
    "abs": abs,
}
CONSTANTS = {"pi": math.pi, "e": math.e}


class CalculatorError(ValueError):
    """Raised for any invalid or unsupported expression."""


def _eval(node):
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        raise CalculatorError("Only numbers are allowed.")
    if isinstance(node, ast.Name):
        if node.id in CONSTANTS:
            return CONSTANTS[node.id]
        raise CalculatorError(f"Unknown name: {node.id}.")
    if isinstance(node, ast.BinOp) and type(node.op) in BINARY_OPS:
        left, right = _eval(node.left), _eval(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > MAX_EXPONENT:
            raise CalculatorError("Exponent is too large.")
        return BINARY_OPS[type(node.op)](left, right)
    if isinstance(node, ast.UnaryOp) and type(node.op) in UNARY_OPS:
        return UNARY_OPS[type(node.op)](_eval(node.operand))
    if (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in FUNCTIONS
        and len(node.args) == 1
        and not node.keywords
    ):
        return FUNCTIONS[node.func.id](_eval(node.args[0]))
    raise CalculatorError("Unsupported expression.")


def _format(value):
    if isinstance(value, int) and abs(value) < 10**15:
        return str(value)
    value = float(value)
    if not math.isfinite(value):
        raise CalculatorError("Result is too large.")
    if value.is_integer() and abs(value) < 1e15:
        return str(int(value))
    return f"{value:.12g}"


def calculate(expression):
    """Evaluate an expression string and return the result as a string."""
    if not isinstance(expression, str) or not expression.strip():
        raise CalculatorError("Enter an expression.")
    if len(expression) > MAX_LENGTH:
        raise CalculatorError("Expression is too long.")
    try:
        tree = ast.parse(expression.strip().replace("^", "**"), mode="eval")
        return _format(_eval(tree.body))
    except CalculatorError:
        raise
    except ZeroDivisionError:
        raise CalculatorError("Cannot divide by zero.") from None
    except OverflowError:
        raise CalculatorError("Result is too large.") from None
    except (SyntaxError, RecursionError):
        raise CalculatorError("Invalid expression.") from None
    except ValueError:
        raise CalculatorError("Math domain error.") from None
