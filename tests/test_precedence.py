import pytest

from sloperator.lexer import TokenType, tokenize
from sloperator.parser import parse
from sloperator.parser.ast import Binary, ExprStmt
from sloperator.runner import run_source


def parse_expression(source: str):
    (statement,) = parse(tokenize(source))
    assert isinstance(statement, ExprStmt)
    return statement.expression


@pytest.mark.parametrize(
    ("expression", "outer", "inner"),
    [
        ("2 + 3 * 4", TokenType.PLUS, TokenType.STAR),
        ("2 * 3 + 4", TokenType.PLUS, TokenType.STAR),
        ("20 - 6 / 2", TokenType.MINUS, TokenType.SLASH),
        ("20 / 2 - 5", TokenType.MINUS, TokenType.SLASH),
    ],
)
def test_multiplication_and_division_bind_tighter(expression, outer, inner):
    expr = parse_expression(f"{expression}✨")
    assert isinstance(expr, Binary) and expr.operator.type is outer
    children = (expr.left, expr.right)
    nested = [child for child in children if isinstance(child, Binary)]
    (child,) = nested
    assert child.operator.type is inner


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("2 + 3 * 4", "14"),
        ("2 * 3 + 4", "10"),
        ("20 - 6 / 2", "17"),
        ("20 / 2 - 5", "5"),
        ("1 + 2 * 3 - 4 / 2", "5"),
        ("(2 + 3) * 4", "20"),
    ],
)
def test_precedence_shows_in_results(expression, expected):
    result = run_source(f"hallucinate({expression})✨")
    assert result.stderr == ""
    assert result.stdout == f"{expected}\n"
