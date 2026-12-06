"""Tests for snapshot_arg() covering previously uncovered code paths."""

import gc
import sys
import weakref

from inline_snapshot import snapshot
from inline_snapshot._core._global_state import snapshot_env
from inline_snapshot._core._snapshot.snapshot_data import SnapshotData
from inline_snapshot._core._snapshot_arg import snapshot_arg
from inline_snapshot.testing import Example
from tests.conftest import no_executing_context


def test_snapshot_arg_registry_does_not_retain_context():
    class Payload:
        pass

    def check(actual, expected=...):
        payload = Payload()
        payload_ref = weakref.ref(payload)
        value = snapshot_arg(expected)
        context_ref = weakref.ref(value._context)
        assert actual == value
        return payload_ref, context_ref

    with snapshot_env() as snapshot_state:
        payload_ref, context_ref = check(1, 1)
        gc.collect()

        assert payload_ref() is None
        assert context_ref() is None
        snapshot_data = next(iter(snapshot_state.snapshots.values()))
        assert isinstance(snapshot_data, SnapshotData)


def test_snapshot_arg_no_comparison():
    """_node is None and _new_value is CustomUndefined: _changes() returns early (line 168)."""
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg

def check_value(x, expected=...):
    snapshot_arg(expected)  # called but never compared

def test_a():
    check_value(5)  # expected not passed -> _node is None
""").run_inline(["--inline-snapshot=create"], reported_categories=set())


def test_snapshot_arg_create_positional():
    """Arg passed positionally: node = call_node.args[arg_pos] (line 133)."""
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg

def check_value(x, expected=...):
    assert x == snapshot_arg(expected)

def test_a():
    check_value(5, ...)
""").run_inline(
        ["--inline-snapshot=create"],
        changed_files=snapshot({"tests/test_something.py": """\
from inline_snapshot._core._snapshot_arg import snapshot_arg

def check_value(x, expected=...):
    assert x == snapshot_arg(expected)

def test_a():
    check_value(5, 5)
"""}),
    )


def test_snapshot_arg_default_value():
    """Arg passed positionally: node = call_node.args[arg_pos] (line 133)."""
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg

def check_value(x, expected=8):
    assert x == snapshot_arg(expected)

def test_a():
    check_value(8, 5)
    check_value(4)
    check_value(8,8)
""").run_inline(
        ["--inline-snapshot=fix,trim"],
        changed_files=snapshot({"tests/test_something.py": """\
from inline_snapshot._core._snapshot_arg import snapshot_arg

def check_value(x, expected=8):
    assert x == snapshot_arg(expected)

def test_a():
    check_value(8)
    check_value(4, expected=4)
    check_value(8)
"""}),
    )


def test_snapshot_kw_only_arg_default_value():
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg

def check_value(x,*, other=5, expected=8):
    assert x == snapshot_arg(expected)

def test_a():
    check_value(8, expected=5)
    check_value(4)
    check_value(8,expected=8)
""").run_inline(
        ["--inline-snapshot=fix,trim"],
        changed_files=snapshot({"tests/test_something.py": """\
from inline_snapshot._core._snapshot_arg import snapshot_arg

def check_value(x,*, other=5, expected=8):
    assert x == snapshot_arg(expected)

def test_a():
    check_value(8)
    check_value(4, expected=4)
    check_value(8)
"""}),
    )


def test_snapshot_no_argument():
    """Arg passed positionally: node = call_node.args[arg_pos] (line 133)."""
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg

def check_value(x):
    expected=8
    assert x == snapshot_arg(expected)

def test_a():
    check_value(8)
""").run_inline(
        ["--inline-snapshot=fix,create"],
        changed_files=snapshot({}),
        raises=snapshot(
            "UsageError: the argument of snapshot_arg(...) has to be an argument of the calling function"
        ),
        reported_categories=set(),
    )


def test_snapshot_no_default():
    """Arg passed positionally: node = call_node.args[arg_pos] (line 133)."""
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg

def check_value(x,expected):
    assert x == snapshot_arg(expected)

def test_a():
    check_value(8,5)
""").run_inline(
        ["--inline-snapshot=fix"],
        changed_files=snapshot({"tests/test_something.py": """\
from inline_snapshot._core._snapshot_arg import snapshot_arg

def check_value(x,expected):
    assert x == snapshot_arg(expected)

def test_a():
    check_value(8,8)
"""}),
    )


def test_snapshot_invalid_default():
    """Arg passed positionally: node = call_node.args[arg_pos] (line 133)."""
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg

def check_value(x,expected=1+1):
    assert x == snapshot_arg(expected)

def test_a():
    check_value(8,5)
""").run_inline(
        ["--inline-snapshot=fix"],
        changed_files=snapshot({}),
        raises=snapshot(
            "UsageError: snapshot_arg() only supports literal default values. unsupported default `1 + 1` for parameter 'expected'."
        ),
        reported_categories=set(),
    )


def test_snapshot_as_argument():
    """Arg passed positionally: node = call_node.args[arg_pos] (line 133)."""
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg
from inline_snapshot import snapshot

def check_value(x,expected):
    assert x == snapshot_arg(expected)

def test_a():
    check_value(8,snapshot(5))
""").run_inline(
        ["--inline-snapshot=fix"],
        changed_files=snapshot({"tests/test_something.py": """\
from inline_snapshot._core._snapshot_arg import snapshot_arg
from inline_snapshot import snapshot

def check_value(x,expected):
    assert x == snapshot_arg(expected)

def test_a():
    check_value(8,snapshot(8))
"""}),
    )


def test_snapshot_arg_fix_positional():
    """Fix a snapshot passed positionally: line 133 + line 184."""
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg

def check_value(x, expected=5):
    assert x == snapshot_arg(expected)

def test_a():
    check_value(6, 5)
""").run_inline(
        ["--inline-snapshot=fix"],
        changed_files=snapshot({"tests/test_something.py": """\
from inline_snapshot._core._snapshot_arg import snapshot_arg

def check_value(x, expected=5):
    assert x == snapshot_arg(expected)

def test_a():
    check_value(6, 6)
"""}),
    )


def test_snapshot_arg_fix_keyword():
    """Arg passed as keyword: lines 136-137 + line 184."""
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg

def check_value(x, expected=...,as_str=...):
    assert x == snapshot_arg(expected)
    assert str(x) == snapshot_arg(as_str)

def test_a():
    check_value(6, expected=5,as_str="a")
""").run_inline(
        ["--inline-snapshot=fix"],
        changed_files=snapshot({"tests/test_something.py": """\
from inline_snapshot._core._snapshot_arg import snapshot_arg

def check_value(x, expected=...,as_str=...):
    assert x == snapshot_arg(expected)
    assert str(x) == snapshot_arg(as_str)

def test_a():
    check_value(6, expected=6,as_str="6")
"""}),
    )


def test_repeated_snapshot_arg_uses_fresh_facades_with_shared_data():
    def check(expected=...):
        return snapshot_arg(expected)

    with snapshot_env() as snapshot_state:
        values = [check() for _ in range(2)]

        assert values[0] is not values[1]
        assert values[0]._context is not values[1]._context
        assert values[0]._data is values[1]._data
        assert list(snapshot_state.snapshots.values()) == [values[0]._data]


def test_snapshot_arg_repeated_without_comparison():
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg

def check_value(x, expected=...):
    snapshot_arg(expected)  # no comparison, just trigger the re-eval path

def test_a():
    for v in [1, 2]:
        check_value(v)
""").run_inline(["--inline-snapshot=create"], reported_categories=set())


def test_snapshot_arg_wrong_arg_type():
    """Non-Name argument (attribute access): raises UsageError (line 91)."""
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg

class Obj:
    val = 5

def my_func(x):
    assert 5 == snapshot_arg(x.val)

def test_a():
    my_func(Obj())
""").run_inline(
        ["--inline-snapshot=create"],
        raises=snapshot(
            "UsageError: snapshot_arg() can only be called with function argument of the calling function as argument"
        ),
        reported_categories=set(),
    )


def test_snapshot_arg_disable():
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg


def my_func(x):
    s= snapshot_arg(x)
    assert isinstance(s,int)
    assert s==2

def test_a():
    my_func(2)
""").run_inline(["--inline-snapshot=disable"], reported_categories=set())


def test_snapshot_arg_disable_missing_value():
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg


def my_func(expected=...):
    snapshot_arg(expected)

def test_a():
    my_func()
""").run_inline(
        ["--inline-snapshot=disable"],
        raises=snapshot(
            "AssertionError: your snapshot is missing a value run pytest with --inline-snapshot=create"
        ),
        reported_categories=set(),
    )


def test_snapshot_arg_module_level():
    """snapshot_arg called at module level: raises UsageError (line 116)."""
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg

x = 5
y = snapshot_arg(x)

def test_a():
    pass
""").run_inline(
        ["--inline-snapshot=create"],
        raises=snapshot("UsageError: snapshot_arg() can only be used inside functions"),
        reported_categories=set(),
    )


def test_without_executing():
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg

def check_value(x, expected=...):
    assert x == snapshot_arg(expected)

def test_a():
    check_value(5, expected=8)
""").run_inline(
        ["--inline-snapshot=short-report"],
        context_managers=[no_executing_context()],
        report=snapshot("""\
FAIL: some snapshots in this test have incorrect values.
If you just created this value with --inline-snapshot=create, the value is now \n\
created and you can ignore this message.
"""),
        raises=snapshot("AssertionError"),
        reported_categories=set(),
    )


def test_context_manager():
    """Arg passed positionally: node = call_node.args[arg_pos] (line 133)."""
    e = Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg
from contextlib import contextmanager

@contextmanager
def manager(*,expected=...,other=...):
    assert 5 == snapshot_arg(expected)
    yield
    assert 5 == snapshot_arg(other)

def test_a():
    with manager():
        pass
""")
    if sys.version_info < (3, 11):
        e.run_inline(
            ["--inline-snapshot=create"],
            changed_files=snapshot({}),
            raises="RuntimeError: I did not found the calling code (context managers are not supported on cpython <3.11)",
            reported_categories=set(),
        )
    else:
        e.run_inline(
            ["--inline-snapshot=create"],
            changed_files=snapshot({"tests/test_something.py": """\
from inline_snapshot._core._snapshot_arg import snapshot_arg
from contextlib import contextmanager

@contextmanager
def manager(*,expected=...,other=...):
    assert 5 == snapshot_arg(expected)
    yield
    assert 5 == snapshot_arg(other)

def test_a():
    with manager(expected=5, other=5):
        pass
"""}),
        )


def test_snapshot_arg_method_fix_positional():
    """Method: fix a snapshot that was already inserted positionally.
    Regression: without self-offset correction, call_node.args[arg_pos] would
    pick the wrong element and the wrong node would be updated."""
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg

class Checker:
    def check(self, input, expected=...):
        assert input.lower() == snapshot_arg(expected)

def test_a():
    Checker().check("Hello", "world")
""").run_inline(
        ["--inline-snapshot=fix"],
        changed_files=snapshot({"tests/test_something.py": """\
from inline_snapshot._core._snapshot_arg import snapshot_arg

class Checker:
    def check(self, input, expected=...):
        assert input.lower() == snapshot_arg(expected)

def test_a():
    Checker().check("Hello", "hello")
"""}),
    )


def test_snapshot_arg_constructor_fix_positional():
    """Constructor: fix a snapshot that was already inserted positionally."""
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg

class Checker:
    def __init__(self, input, expected=...):
        assert input.lower() == snapshot_arg(expected)

def test_a():
    Checker("Hello", "world")
""").run_inline(
        ["--inline-snapshot=fix"],
        changed_files=snapshot({"tests/test_something.py": """\
from inline_snapshot._core._snapshot_arg import snapshot_arg

class Checker:
    def __init__(self, input, expected=...):
        assert input.lower() == snapshot_arg(expected)

def test_a():
    Checker("Hello", "hello")
"""}),
    )


def test_snapshot_arg_staticmethod_fix_positional():
    """@staticmethod: no self, so arg_pos must NOT be decremented.
    Regression guard: the self-offset correction must not apply to @staticmethod."""
    Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg

class Checker:
    @staticmethod
    def check(input, expected=...):
        assert input.lower() == snapshot_arg(expected)

def test_a():
    Checker.check("Hello", "world")
""").run_inline(
        ["--inline-snapshot=fix"],
        changed_files=snapshot({"tests/test_something.py": """\
from inline_snapshot._core._snapshot_arg import snapshot_arg

class Checker:
    @staticmethod
    def check(input, expected=...):
        assert input.lower() == snapshot_arg(expected)

def test_a():
    Checker.check("Hello", "hello")
"""}),
    )


def test_multiple_context_managers():
    """Arg passed positionally: node = call_node.args[arg_pos] (line 133)."""
    e = Example("""\
from inline_snapshot._core._snapshot_arg import snapshot_arg
from contextlib import contextmanager

@contextmanager
def manager(*,expected=...,other=...):
    assert 5 == snapshot_arg(expected)
    yield
    assert 5 == snapshot_arg(other)

def test_a():
    with manager(), manager():
        pass
""")
    if sys.version_info < (3, 11):
        e.run_inline(
            ["--inline-snapshot=create"],
            changed_files=snapshot({}),
            raises="RuntimeError: I did not found the calling code (context managers are not supported on cpython <3.11)",
            reported_categories=set(),
        )
    else:
        e.run_inline(
            ["--inline-snapshot=create"],
            changed_files=snapshot({}),
            raises="UsageError: only one with context expression is allowed",
            reported_categories=set(),
        )


def test_unmanaged_capture_is_not_compared_with_default():
    Example("""\
from inline_snapshot import snapshot_arg
from inline_snapshot._core._unmanaged import declare_unmanaged


@declare_unmanaged
class Capture:
    def __init__(self):
        self.values = []

    def __eq__(self, value):
        self.values.append(value)
        return True


def check(expected=None):
    assert snapshot_arg(expected) == "captured output"


def test_capture():
    capture = Capture()
    check(capture)
    assert capture.values
    assert all(value == "captured output" for value in capture.values)
""").run_inline()
