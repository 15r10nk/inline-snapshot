import itertools
import math
import sys

import pytest

from inline_snapshot import Is
from inline_snapshot import snapshot
from inline_snapshot.testing import Example

FLOAT_PARTS = [0.0, 1.0, float("nan"), float("inf"), float("-inf")]
COMPLEX_VALUES = [
    complex(real, imag)
    for real, imag in itertools.product(FLOAT_PARTS, repeat=2)
    if not (math.isfinite(real) and math.isfinite(imag))
]


@pytest.mark.parametrize("dirty_equals", [True, False])
@pytest.mark.parametrize("flag,original", [("create", ""), ("fix", "None")])
@pytest.mark.parametrize("value", [*FLOAT_PARTS[2:], *COMPLEX_VALUES])
def test_non_finite_numbers(monkeypatch, dirty_equals, flag, original, value):
    if not dirty_equals:
        monkeypatch.setitem(sys.modules, "dirty_equals", None)

    if type(value) is float:
        expression = f"float({str(value)!r})"
    else:
        expression = f"complex({str(value)!r})"

    if type(value) is float and dirty_equals:
        expected = {
            "nan": "IsFloatNan",
            "inf": "IsFloatInfPos",
            "-inf": "IsFloatInfNeg",
        }[str(value)]
        imports = f"from dirty_equals import {expected}"
    else:
        expected = f'HasRepr({type(value).__name__}, "{value!r}")'
        imports = "from inline_snapshot import HasRepr"

    Example(f"""\
from inline_snapshot import snapshot

def test_number():
    assert {expression} == snapshot({original})
    assert [{expression}] == snapshot({f'[{original}]' if original else ''})
""").run_inline(
        [f"--inline-snapshot={flag}"],
        changed_files=Is({"tests/test_something.py": f"""\
from inline_snapshot import snapshot

{imports}

def test_number():
    assert {expression} == snapshot({expected})
    assert [{expression}] == snapshot([{expected}])
"""}),
    ).run_inline().run_inline(
        ["--inline-snapshot=disable"], reported_categories=set()
    )


def test_non_finite_numbers_fresh_process():
    Example("""\
from inline_snapshot import snapshot

def test_number():
    assert float("nan") == snapshot()
    assert float("inf") == snapshot()
    assert float("-inf") == snapshot()
    assert complex(1, float("inf")) == snapshot()
    assert complex(float("nan"), float("-inf")) == snapshot()
    assert 1.5 == snapshot()
    assert 1 + 2j == snapshot()
""").run_inline(
        ["--inline-snapshot=create"],
        changed_files=snapshot({"tests/test_something.py": """\
from inline_snapshot import snapshot

from dirty_equals import IsFloatInfNeg
from dirty_equals import IsFloatInfPos
from dirty_equals import IsFloatNan
from inline_snapshot import HasRepr

def test_number():
    assert float("nan") == snapshot(IsFloatNan)
    assert float("inf") == snapshot(IsFloatInfPos)
    assert float("-inf") == snapshot(IsFloatInfNeg)
    assert complex(1, float("inf")) == snapshot(HasRepr(complex, "(1+infj)"))
    assert complex(float("nan"), float("-inf")) == snapshot(HasRepr(complex, "(nan-infj)"))
    assert 1.5 == snapshot(1.5)
    assert 1 + 2j == snapshot((1 + 2j))
"""}),
    ).run_pytest().run_pytest(
        ["--inline-snapshot=disable"]
    )
