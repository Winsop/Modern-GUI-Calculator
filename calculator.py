"""Core Calculator Engine logic.

This module owns the current expression string, manages updates, and triggers
safe AST-based evaluation. It has no references to the GUI.
"""

import re
import logging
from utils import safe_eval

logger = logging.getLogger(__name__)

class CalculatorEngine:
    """Owns the current expression string and evaluates it safely.

    Attributes:
        expression (str): the current input, built one character at a time.
    """

    def __init__(self) -> None:
        self.expression: str = ""
        self._is_error_state: bool = False

    def input(self, value: str) -> str:
        """Append a digit/operator/decimal point to the expression.

        Guards against: multiple decimals in one number, consecutive operators.
        Returns the updated expression string for display.
        """
        # If we are in an error state, clear the screen for new input
        if self._is_error_state or self.expression == "Error":
            self.expression = ""
            self._is_error_state = False

        operators = {'+', '−', '×', '÷', '^'}

        # Guard: Decimal point check (prevent multiple decimals in a single number block)
        if value == '.':
            # Split expression by non-digit/non-dot characters to find the active number
            tokens = re.split(r'[^0-9.]', self.expression)
            last_token = tokens[-1] if tokens else ""
            if '.' in last_token:
                logger.warning("Guard triggered: Multiple decimals in a single number block.")
                return self.expression
            # If the expression is empty or ends with an operator, prepend '0'
            if not self.expression or self.expression[-1] in operators or self.expression[-1] == '(':
                self.expression += "0"
            self.expression += "."
            return self.expression

        # Guard: Consecutive operators
        if value in operators:
            if self.expression:
                last_char = self.expression[-1]
                # If last char is an operator
                if last_char in operators:
                    # Let '−' act as a unary negative after '×' or '÷' or '^'
                    if last_char in {'×', '÷', '^'} and value == '−':
                        self.expression += value
                    else:
                        # Replace last operator.
                        # If the expression ends with something like '×−', replace both with the new operator
                        if len(self.expression) >= 2 and self.expression[-2] in {'×', '÷', '^'} and last_char == '−':
                            self.expression = self.expression[:-2] + value
                        else:
                            self.expression = self.expression[:-1] + value
                else:
                    self.expression += value
            else:
                # Expression is empty, only allow unary '−'
                if value == '−':
                    self.expression += value
                else:
                    logger.warning(f"Guard triggered: Expression cannot start with operator '{value}'.")
                    return self.expression
        else:
            # For digits, parentheses, constants, functions: just append
            if value != '.':
                self.expression += value

        return self.expression

    def backspace(self) -> str:
        """Remove the last character. Returns the updated expression."""
        if self._is_error_state or self.expression == "Error":
            self.expression = ""
            self._is_error_state = False
            return self.expression

        if not self.expression:
            return ""

        # Handle deleting functions like 'sin(', 'cos(', 'tan(', 'log(', 'ln(', 'sqrt('
        # If the expression ends with one of these function calls, delete the entire keyword
        func_patterns = [r'sin\($', r'cos\($', r'tan\($', r'log\($', r'ln\($', r'sqrt\($']
        matched = False
        for pattern in func_patterns:
            if re.search(pattern, self.expression):
                self.expression = re.sub(pattern, '', self.expression)
                matched = True
                break

        if not matched:
            self.expression = self.expression[:-1]

        return self.expression

    def clear(self) -> str:
        """Reset the expression to empty. Returns the empty string."""
        self.expression = ""
        self._is_error_state = False
        return ""

    def calculate(self) -> str:
        """Evaluate the current expression safely (do NOT use raw eval()).

        Use Python's ast module to parse the expression and walk the tree,
        allowing only Num/BinOp/UnaryOp with +, -, *, /, ** and parentheses —
        reject any other node type. Handles division-by-zero and malformed
        expressions by returning a clear error string ("Error") rather than
        raising to the UI layer.
        Returns the result as a string, and resets self.expression to it
        (so the result becomes the start of the next expression).
        """
        if not self.expression or self._is_error_state:
            self.expression = "Error"
            self._is_error_state = True
            return self.expression

        # Formulate expression for python AST parsing
        expr_to_eval = self.expression
        
        # Replace display operators with Python counterparts
        expr_to_eval = expr_to_eval.replace('÷', '/')
        expr_to_eval = expr_to_eval.replace('×', '*')
        expr_to_eval = expr_to_eval.replace('−', '-')
        expr_to_eval = expr_to_eval.replace('^', '**')
        expr_to_eval = expr_to_eval.replace('√', 'sqrt')
        expr_to_eval = expr_to_eval.replace('π', 'pi')
        
        # Auto-balance parentheses if user left them open
        open_parens = expr_to_eval.count('(')
        close_parens = expr_to_eval.count(')')
        if open_parens > close_parens:
            expr_to_eval += ')' * (open_parens - close_parens)

        logger.info(f"Evaluating raw: '{self.expression}' -> parsed: '{expr_to_eval}'")
        
        result = safe_eval(expr_to_eval)
        
        if result == "Error":
            self._is_error_state = True
        
        self.expression = result
        return self.expression
