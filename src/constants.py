

from .parser import (
    Program, ConstantDef, Assignment, ConstantRef,
    NumberLiteral, StringLiteral, ArrayLiteral,
)


class ConstantError(Exception):
    def __init__(self, message: str, name: str = None):
        self.name = name
        if name:
            super().__init__(f"Constant error for '{name}': {message}")
        else:
            super().__init__(f"Constant error: {message}")


def resolve_constants(program: Program):
    constants = {}

    for decl in program.declarations:
        if isinstance(decl, ConstantDef):
            if decl.name in constants:
                raise ConstantError(
                    "Duplicate constant definition", decl.name
                )
            constants[decl.name] = decl.value

    for decl in program.declarations:
        if isinstance(decl, Assignment):
            decl.value = _substitute(decl.value, constants)


def _substitute(value, constants):
    if isinstance(value, ConstantRef):
        if value.name not in constants:
            raise ConstantError("Undefined constant", value.name)
        return constants[value.name]
    if isinstance(value, ArrayLiteral):
        return ArrayLiteral(
            [_substitute(elem, constants) for elem in value.elements],
            value.line, value.col,
        )
    return value