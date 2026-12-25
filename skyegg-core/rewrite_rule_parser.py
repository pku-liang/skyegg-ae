"""Parse preprocessed S-expression rewrite rules into egglog rules."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path
import re
from typing import Literal, TypeAlias, TypeGuard

import egglog

from term import LitTerm, Term


REWRITE_RULES_PATH = Path(__file__).resolve().parent / "rewrites.rules"

_RULE_TYPE_WIDTHS = {
    "float": ("f16", "f32", "f64"),
    "int": ("i16",),
}
_TYPE_ATTRIBUTE = re.compile(r"^\s*[;#]\s*skyegg\.type\s*:\s*(float|int)\s*$")
_ACTION_ATTRIBUTE = re.compile(
    r"^\s*[;#]\s*skyegg\.action\s*:\s*(enable|reduce|subsume)\s*$"
)
_INTEGER = re.compile(r"^-?\d+$")
_FLOAT = re.compile(r"^-?(?:\d+\.\d*|\d*\.\d+)(?:[eE][+-]?\d+)?$|^-?\d+[eE][+-]?\d+$")
_RATIONAL = re.compile(r"^-?\d+/\d+$")

_UNARY_OPERATORS = {
    "~": Term.neg,
    "sqrt": Term.sqrt,
    "cbrt": Term.cbrt,
    "fabs": Term.abs,
    "exp": Term.exp,
    "log": Term.log,
}
_BINARY_OPERATORS = {
    "+": Term.add,
    "-": Term.sub,
    "*": Term.mul,
    "/": Term.div,
    "pow": Term.pow,
}

SExpr: TypeAlias = str | tuple[str, tuple["SExpr", ...]]


class RewriteRuleParseError(ValueError):
    """A rewrite resource is malformed or violates its type declaration."""


class _UnsupportedExpression(Exception):
    """A syntactically valid expression has no SkyEgg Term mapping."""


def _parse_sexpr(text: str) -> SExpr:
    tokens = re.findall(r"\(|\)|[^\s()]+", text)
    position = 0

    def parse_one() -> SExpr:
        nonlocal position
        if position >= len(tokens):
            raise RewriteRuleParseError("unexpected end of expression")

        token = tokens[position]
        position += 1
        if token != "(":
            if token == ")":
                raise RewriteRuleParseError("unexpected ')'")
            return token

        if position >= len(tokens) or tokens[position] in ("(", ")"):
            raise RewriteRuleParseError("an expression must start with an operator")
        operator = tokens[position]
        position += 1
        operands: list[SExpr] = []
        while position < len(tokens) and tokens[position] != ")":
            operands.append(parse_one())
        if position >= len(tokens):
            raise RewriteRuleParseError("missing ')'")
        position += 1
        return operator, tuple(operands)

    expression = parse_one()
    if position != len(tokens):
        raise RewriteRuleParseError("multiple expressions on one side of a rule")
    return expression


def _variables(expression: SExpr) -> set[str]:
    if isinstance(expression, str):
        return {expression[1:]} if expression.startswith("?") else set()
    return set().union(*(_variables(operand) for operand in expression[1]))


def _is_variable(expression: SExpr) -> TypeGuard[str]:
    return isinstance(expression, str) and expression.startswith("?")


def _proper_subexpressions(expression: SExpr) -> list[SExpr]:
    if isinstance(expression, str):
        return []
    result: list[SExpr] = []
    for operand in expression[1]:
        result.append(operand)
        result.extend(_proper_subexpressions(operand))
    return result


def _resolve(expression: SExpr, substitutions: dict[str, SExpr]) -> SExpr:
    while _is_variable(expression) and expression in substitutions:
        expression = substitutions[expression]
    return expression


def _occurs(variable: str, expression: SExpr, substitutions: dict[str, SExpr]) -> bool:
    expression = _resolve(expression, substitutions)
    if expression == variable:
        return True
    if isinstance(expression, str):
        return False
    return any(_occurs(variable, operand, substitutions) for operand in expression[1])


def _unify(lhs: SExpr, rhs: SExpr, substitutions: dict[str, SExpr]) -> bool:
    lhs = _resolve(lhs, substitutions)
    rhs = _resolve(rhs, substitutions)
    if lhs == rhs:
        return True

    if _is_variable(lhs):
        assert isinstance(lhs, str)
        if _occurs(lhs, rhs, substitutions):
            return False
        substitutions[lhs] = rhs
        return True
    if _is_variable(rhs):
        assert isinstance(rhs, str)
        if _occurs(rhs, lhs, substitutions):
            return False
        substitutions[rhs] = lhs
        return True

    if isinstance(lhs, str) or isinstance(rhs, str):
        return False
    if lhs[0] != rhs[0] or len(lhs[1]) != len(rhs[1]):
        return False
    return all(
        _unify(lhs_operand, rhs_operand, substitutions)
        for lhs_operand, rhs_operand in zip(lhs[1], rhs[1])
    )


def _has_parent_child_cycle_risk(lhs: SExpr, rhs: SExpr) -> bool:
    """Whether either rewrite root can unify with the other's descendant."""

    return any(
        _unify(rhs, descendant, {}) for descendant in _proper_subexpressions(lhs)
    ) or any(_unify(lhs, descendant, {}) for descendant in _proper_subexpressions(rhs))


def _as_term(
    expression: SExpr,
    *,
    rule_type: str,
    concrete_type: egglog.String,
    variables: dict[str, Term],
) -> Term:
    if isinstance(expression, str):
        if expression.startswith("?"):
            name = expression[1:]
            if not name:
                raise RewriteRuleParseError("empty variable name")
            return variables[name]

        if _INTEGER.fullmatch(expression):
            value = int(expression)
            if rule_type == "int":
                return Term.lit(LitTerm.int(egglog.i64(value)), concrete_type)
            return Term.lit(LitTerm.float(egglog.f64(float(value))), concrete_type)

        if _FLOAT.fullmatch(expression) or _RATIONAL.fullmatch(expression):
            if rule_type != "float":
                raise RewriteRuleParseError(
                    f"floating-point literal {expression!r} in an int rule"
                )
            float_value = (
                float(Fraction(expression))
                if _RATIONAL.fullmatch(expression)
                else float(expression)
            )
            return Term.lit(LitTerm.float(egglog.f64(float_value)), concrete_type)

        raise RewriteRuleParseError(f"invalid atom {expression!r}")

    operator, operands = expression
    if operator in _UNARY_OPERATORS:
        if len(operands) != 1:
            raise RewriteRuleParseError(f"operator {operator!r} expects one operand")
        return _UNARY_OPERATORS[operator](
            _as_term(
                operands[0],
                rule_type=rule_type,
                concrete_type=concrete_type,
                variables=variables,
            ),
            concrete_type,
        )

    if operator in _BINARY_OPERATORS:
        if len(operands) != 2:
            raise RewriteRuleParseError(f"operator {operator!r} expects two operands")
        lhs, rhs = (
            _as_term(
                operand,
                rule_type=rule_type,
                concrete_type=concrete_type,
                variables=variables,
            )
            for operand in operands
        )
        return _BINARY_OPERATORS[operator](lhs, rhs, concrete_type)

    raise _UnsupportedExpression(operator)


def parse_rewrite_rule_file(
    path: Path,
    action: Literal["enable", "reduce", "subsume"] | None = None,
    *,
    apply_subsume: bool = True,
) -> list[egglog.RewriteOrRule]:
    source = path.read_text(encoding="utf-8")
    rule_type: str | None = None
    rule_action: str | None = None
    source_rules: list[tuple[int, str, str, SExpr, SExpr]] = []

    for line_number, raw_line in enumerate(source.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith((";", "#")):
            match = _TYPE_ATTRIBUTE.fullmatch(line)
            if match:
                rule_type = match.group(1)
            action_match = _ACTION_ATTRIBUTE.fullmatch(line)
            if action_match:
                rule_action = action_match.group(1)
            continue

        if rule_type is None:
            raise RewriteRuleParseError(f"{path}:{line_number}: missing skyegg.type attribute")
        if rule_action is None:
            raise RewriteRuleParseError(f"{path}:{line_number}: missing skyegg.action attribute")

        if line.count("==>") != 1:
            raise RewriteRuleParseError(f"{path}:{line_number}: expected exactly one '==>'")
        lhs_text, rhs_text = (part.strip() for part in line.split("==>"))
        try:
            lhs = _parse_sexpr(lhs_text)
            rhs = _parse_sexpr(rhs_text)
        except RewriteRuleParseError as error:
            raise RewriteRuleParseError(f"{path}:{line_number}: {error}") from error

        if not _variables(rhs) <= _variables(lhs):
            raise RewriteRuleParseError(f"{path}:{line_number}: unbound variable on RHS")
        if isinstance(lhs, str):
            raise RewriteRuleParseError(f"{path}:{line_number}: LHS must be an operator expression")
        source_rules.append((line_number, rule_type, rule_action, lhs, rhs))

    rules: list[egglog.RewriteOrRule] = []
    variable_prefix = re.sub(r"\W", "_", path.stem)
    for line_number, rtype, raction, lhs, rhs in source_rules:
        if action is not None and raction != action:
            continue
        if raction == "reduce" and _has_parent_child_cycle_risk(lhs, rhs):
            raise RewriteRuleParseError(
                f"{path}:{line_number}: reduce rule can create a parent/child "
                "e-class cycle; remove it or mark it subsume"
            )
        variable_names = sorted(_variables(lhs))
        for type_name in _RULE_TYPE_WIDTHS[rtype]:
            concrete_type = egglog.String(type_name)
            variables = {
                name: egglog.var(f"{variable_prefix}_{line_number}_{type_name}_{name}", Term)
                for name in variable_names
            }
            try:
                lhs_term = _as_term(lhs, rule_type=rtype, concrete_type=concrete_type, variables=variables)
                rhs_term = _as_term(rhs, rule_type=rtype, concrete_type=concrete_type, variables=variables)
            except _UnsupportedExpression:
                break
            except RewriteRuleParseError as error:
                raise RewriteRuleParseError(f"{path}:{line_number}: {error}") from error
            rewrite_builder = egglog.rewrite(
                lhs_term, subsume=(raction == "subsume" and apply_subsume)
            )
            rules.append(rewrite_builder.to(rhs_term))

    return rules


def load_rewrite_rules(
    path: Path = REWRITE_RULES_PATH,
    action: Literal["enable", "reduce", "subsume"] | None = None,
    *,
    apply_subsume: bool = True,
) -> list[egglog.RewriteOrRule]:
    if path.is_dir():
        rules: list[egglog.RewriteOrRule] = []
        for p in sorted(path.glob("*.rules")):
            rules.extend(parse_rewrite_rule_file(p, action=action, apply_subsume=apply_subsume))
        return rules
    return parse_rewrite_rule_file(path, action=action, apply_subsume=apply_subsume)
