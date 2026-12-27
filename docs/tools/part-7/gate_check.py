"""Does ast.parse(feature_version=(3, 6)) really reject code that Python 3.6 cannot run?"""
import ast
import sys

CASES = [
    ('walrus', 'if (n := 10) > 5:\n    pass\n'),
    ('f"{x=}"', 'x = 1\nprint(f"{x=}")\n'),
    ('import dataclasses', 'from dataclasses import dataclass\n'),
    ('capture_output=', 'import subprocess\nsubprocess.run(["ls"], capture_output=True)\n'),
]


def passes(src):
    try:
        ast.parse(src, 'case', feature_version=(3, 6))
        return True
    except SyntaxError:
        return False


if __name__ == '__main__':
    for name, src in CASES:
        print('Python %d.%d' % sys.version_info[:2], name, 'PASSES the gate' if passes(src) else 'rejected')
