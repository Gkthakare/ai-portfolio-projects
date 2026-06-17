from __future__ import annotations

import ast
import logging
import operator as op
from pathlib import Path

from langchain_core.tools import tool
from langchain_community.tools import DuckDuckGoSearchRun

logger = logging.getLogger(__name__)

_BINOPS = (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow)
_UNOPS = (ast.UAdd, ast.USub)


def _eval_arith(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _eval_arith(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, _UNOPS):
        v = _eval_arith(node.operand)
        return v if isinstance(node.op, ast.UAdd) else -v
    if isinstance(node, ast.BinOp) and isinstance(node.op, _BINOPS):
        a = _eval_arith(node.left)
        b = _eval_arith(node.right)
        fn = {ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul, ast.Div: op.truediv, ast.Pow: op.pow}[type(node.op)]
        return float(fn(a, b))
    raise ValueError("Unsupported expression")


def make_tools(workspace: Path) -> list:
    workspace = workspace.resolve()

    @tool
    def calculator(expression: str) -> str:
        """Evaluate a numeric arithmetic expression using + - * / ** and parentheses. Example: '(100000 / 5) * 1.18'."""
        try:
            tree = ast.parse(expression, mode="eval")
            return str(_eval_arith(tree))
        except Exception as e:  # noqa: BLE001
            logger.warning("Calculator error: %s", e)
            return f"Could not evaluate: {e}"

    @tool
    def read_workspace_file(relative_path: str) -> str:
        """Read a UTF-8 text file from the agent workspace. Use simple names like 'sample_notes.txt'."""
        target = (workspace / relative_path).resolve()
        try:
            target.relative_to(workspace)
        except ValueError:
            return "Access denied: path must stay inside workspace."
        if not target.is_file():
            return f"File not found: {relative_path}"
        return target.read_text(encoding="utf-8", errors="replace")

    search = DuckDuckGoSearchRun()
    return [search, calculator, read_workspace_file]
