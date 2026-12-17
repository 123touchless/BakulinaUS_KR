

import argparse
import sys
from .lexer import tokenize, LexerError
from .parser import parse, ParseError
from .constants import resolve_constants, ConstantError
from .translator import to_toml


def main():
    arg_parser = argparse.ArgumentParser(
        description='Транслятор учебного конфигурационного языка в TOML'
    )
    arg_parser.add_argument(
        '--input', '-i', required=True, help='Входной файл (.ucfg)'
    )
    arg_parser.add_argument(
        '--output', '-o', required=True, help='Выходной файл (.toml)'
    )
    args = arg_parser.parse_args()

    try:
        with open(args.input, 'r', encoding='utf-8') as f:
            source = f.read()

        tokens = tokenize(source)
        ast = parse(tokens)
        resolve_constants(ast)
        toml_output = to_toml(ast)

        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(toml_output)

        print(f"Successfully translated {args.input} -> {args.output}")

    except (LexerError, ParseError, ConstantError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except FileNotFoundError as e:
        print(f"File not found: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()