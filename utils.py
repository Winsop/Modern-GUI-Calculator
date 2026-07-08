"""Utility functions for the calculator, including safe expression evaluation.

This module provides AST-based safe evaluation of mathematical expressions
to prevent execution of arbitrary code and guard against excessive resource usage.
"""

import ast
import math
import operator
import logging
from typing import Union, Dict, Callable

logger = logging.getLogger(__name__)

# Map AST binary operators to operator functions
_BINARY_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
}

# Map AST unary operators to operator functions
_UNARY_OPS = {
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}

# Map scientific functions
_FUNCTIONS: Dict[str, Callable[[float], float]] = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log10,
    "ln": math.log,
    "sqrt": math.sqrt,
}

# Map mathematical constants
_CONSTANTS: Dict[str, float] = {
    "pi": math.pi,
    "e": math.e,
}

def _eval_node(node: ast.AST) -> Union[int, float]:
    """Recursively evaluate an AST node safely.

    Args:
        node: The AST node to evaluate.

    Returns:
        The numeric result of evaluating the node.

    Raises:
        TypeError: If an unsupported node type or operator is encountered.
        ValueError: If base/exponent values are too large (to prevent hangs).
    """
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    
    elif isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise TypeError("Unsupported constant type in expression")
        
    elif hasattr(ast, 'Num') and isinstance(node, ast.Num):  # Fallback for Python < 3.8
        return node.n
        
    elif isinstance(node, ast.BinOp):
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        op_type = type(node.op)
        
        if op_type not in _BINARY_OPS:
            raise TypeError(f"Unsupported binary operator: {op_type.__name__}")
            
        # Prevention of CPU hangs from extremely large exponentiations (e.g. 99**999999)
        if op_type is ast.Pow:
            if abs(left) > 1e10 or abs(right) > 1000:
                raise ValueError("Exponent or base too large for power operation")
            if left < 0 and isinstance(right, float) and not right.is_integer():
                raise ValueError("Negative base to fractional power is not supported")
                
        return _BINARY_OPS[op_type](left, right)
        
    elif isinstance(node, ast.UnaryOp):
        operand = _eval_node(node.operand)
        op_type = type(node.op)
        
        if op_type not in _UNARY_OPS:
            raise TypeError(f"Unsupported unary operator: {op_type.__name__}")
            
        return _UNARY_OPS[op_type](operand)
        
    elif isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name):
            raise TypeError("Function call must be a direct name")
        func_name = node.func.id
        if func_name not in _FUNCTIONS:
            raise TypeError(f"Unsupported function: {func_name}")
        if len(node.args) != 1:
            raise TypeError(f"Function {func_name} expects exactly 1 argument")
        
        arg_val = _eval_node(node.args[0])
        # Guard domains for functions
        if func_name == "sqrt" and arg_val < 0:
            raise ValueError("Cannot compute square root of a negative number")
        if (func_name == "log" or func_name == "ln") and arg_val <= 0:
            raise ValueError("Logarithm domain error")
        if func_name == "tan":
            # Guard against values that make tangent undefined (e.g. pi/2 + k*pi)
            cos_val = math.cos(arg_val)
            if abs(cos_val) < 1e-15:
                raise ValueError("Tangent is undefined")
            
        return _FUNCTIONS[func_name](arg_val)
        
    elif isinstance(node, ast.Name):
        const_name = node.id
        if const_name not in _CONSTANTS:
            raise TypeError(f"Unsupported variable or constant name: {const_name}")
        return _CONSTANTS[const_name]
        
    else:
        raise TypeError(f"Unsupported AST node type: {type(node).__name__}")


def safe_eval(expression: str) -> str:
    """Evaluate a mathematical expression string safely.

    Parses the expression into an Abstract Syntax Tree (AST) and walks it to
    perform the evaluation. Only basic arithmetic, powers, parenthesis, and
    trigonometric/logarithmic/sqrt functions are allowed.

    Args:
        expression: The math expression string to evaluate.

    Returns:
        The calculated result as a string, formatted cleanly.
        Returns "Error" if evaluation fails (e.g., SyntaxError, TypeError,
        ValueError, ZeroDivisionError, or OverflowError).
    """
    if not expression.strip():
        return "Error"
        
    try:
        # Parse expression to expression AST mode
        tree = ast.parse(expression, mode="eval")
        result = _eval_node(tree)
        
        # Check if float is actually an integer representation
        if isinstance(result, float):
            if math.isnan(result) or math.isinf(result):
                return "Error"
            if result.is_integer():
                result = int(result)
            else:
                # Round to avoid floating point precision representation issues
                # E.g. 0.1 + 0.2 -> 0.30000000000000004
                result = round(result, 12)
                
        return str(result)
    except Exception as e:
        logger.error(f"Failed to evaluate expression '{expression}': {e}")
        return "Error"
