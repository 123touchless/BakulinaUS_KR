

from .parser import (
    Program, Assignment, NumberLiteral, StringLiteral, ArrayLiteral,
)


def to_toml(program: Program) -> str:
    lines = []
    for decl in program.declarations:
        if isinstance(decl, Assignment):
            key = decl.name
            val = _translate_value(decl.value)
            lines.append(f'{key} = {val}')
    return '\n'.join(lines) + '\n' if lines else ''


def _translate_value(value) -> str:
    if isinstance(value, NumberLiteral):
        return value.value
    if isinstance(value, StringLiteral):
        return f'"{value.value}"'
    if isinstance(value, ArrayLiteral):
        elements = ', '.join(
            _translate_value(elem) for elem in value.elements
        )
        return f'[{elements}]'
    raise ValueError(f"Unknown value type: {type(value)}")