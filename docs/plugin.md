

inline-snapshot provides a plugin architecture based on [pluggy](https://pluggy.readthedocs.io/en/latest/index.html) that can be used to extend and customize it.

## Overview

Plugins allow you to customize how inline-snapshot generates code for your snapshots. The primary use case is implementing custom representation logic through the `@customize` hook, which controls how Python objects are converted into source code.

### When to Use Plugins

You should consider creating a plugin when:

- You find yourself manually editing snapshots after they are generated
- You want to use custom constructors or factory methods in your snapshots
- You need to reference local/global variables instead of hardcoding values
- You want to store certain values in external files based on specific criteria
- You need special code representations for your custom types

### Plugin Capabilities

Plugins can:

- **Customize code generation**: Control how objects appear in snapshot code (e.g., use `Color.RED` instead of `Color(255, 0, 0)`)
- **Reference variables**: Use existing local or global variables in snapshots instead of literals
- **External storage**: Automatically store large or sensitive values in external files
- **Import management**: Automatically add necessary import statements to test files

## Plugin Discovery

inline-snapshot loads plugins at the beginning of the session.
It searches for plugins in:

* installed packages with an `inline-snapshot` entry point
* your pytest `conftest.py` files

### Loading Plugins from conftest.py

Loading plugins from `conftest.py` files is the recommended way when you want to change the behavior of inline-snapshot in your own project.

Simply use `@customize` on functions directly in your `conftest.py`:

``` python
from inline_snapshot.plugin import customize


@customize
def my_handler(value, builder):
    # your logic
    pass
```

All customizations defined in your `conftest.py` are active globally for all your tests.

### Registering storage backends

Implement `register_storages` to make a storage backend available to
`external("custom:value.txt")` and `outsource(value, storage="custom")`:

``` python title="conftest.py"
from inline_snapshot.plugin import hookimpl
from my_package.storage import MyStorage


@hookimpl
def register_storages(storage_dir):
    return {"custom": MyStorage(storage_dir / "custom")}
```

The hook returns a mapping from names to storage instances. `storage_dir` is the
configured storage directory, or `.inline-snapshot` under the project root by
default. Names must be nonempty words containing only ASCII letters (`a-z`,
`A-Z`) and are case-sensitive. They must be unique across plugins; `hash` and `uuid` are reserved for
the built-in backends. A duplicate name raises an error.

The hook also works in installed plugins and nested `conftest.py` files. Each
implementation is called once, including implementations registered after the
session has been configured.

Derive your backend from `Storage` and use `ExternalLocation` from
`inline_snapshot.plugin`. Backends provide `load`, `store`, `delete`,
`new_location`, `find_unused_externals`, and optionally `check_externals`.
`load` is a context manager yielding a local file path. Use `StorageLookupError`
from `inline_snapshot.plugin` to report missing or ambiguous stored files.

`new_location(location, file_path)` prepares the destination during comparison,
including report mode, before any change is accepted. It must not persist data
or reserve persistent resources. Return the existing location or one with a new
stem, preserving the storage name, format suffix, and source metadata.

`store(location, file_path)` persists the data only after the change is accepted.
It must copy or upload the complete contents before returning, since the input
file is temporary. Mutable backends overwrite data at the prepared location;
content-addressed backends choose a new location when contents change and may
reuse identical existing data. Neither method may modify or delete the input
file.

`find_unused_externals()` is called only when trimming is requested and allowed.
It lists candidates; inline-snapshot applies deletions after acceptance.
`check_externals()` still runs during normal reporting.

Backends can optionally override `lazy_compare(location, other)` to receive a
`StorageValue`:

- `other.value` is the original Python value.
- `other.data` is a `Path` to its serialized contents. Serialization happens on
  first access only; later accesses return the same path. If an update is needed,
  inline-snapshot reuses that file.

If a backend does not override `lazy_compare`, inline-snapshot decodes the stored
file and compares it with the Python value, without serializing that value.
The base `Storage.lazy_compare` method raises `NotImplementedError`;
inline-snapshot calls it only when a backend overrides it.

Implement `lazy_compare` to short-circuit an expensive comparison. For example,
a backend using full SHA-256 digests as stems can compare the digest:

``` python
from hashlib import sha256

from inline_snapshot.plugin import Storage, StorageValue


class MyStorage(Storage):
    def lazy_compare(self, location, other: StorageValue) -> bool:
        digest = sha256(other.data.read_bytes()).hexdigest()
        return location.stem == digest
```

The temporary file is managed by inline-snapshot and remains valid for the
session. Backends must not modify or delete it.

In disabled snapshot mode, backends overriding `lazy_compare` receive the same comparison
wrapper, so their comparison rules still apply. Other backends continue to
return decoded values. The wrapper does not collect snapshot changes; a false
comparison fails normally. Comparing two external snapshots is not allowed.
Use `get_snapshot_value()` to extract its stored value.

### Creating a Plugin Package

To distribute inline-snapshot plugins as a package, register your plugin module using the `inline-snapshot` entry point in your `setup.py` or `pyproject.toml`:

=== "pyproject.toml (recommended)"
    ``` toml
    [project.entry-points.inline_snapshot]
    my_plugin = "my_package.plugin"
    ```

=== "setup.py"
    ``` python
    setup(
        name="my-inline-snapshot-plugin",
        entry_points={
            "inline_snapshot": [
                "my_plugin = my_package.plugin",
            ],
        },
    )
    ```

Your plugin module should contain functions decorated with `@customize`, just like in conftest.py:

``` python title="my_package/plugin.py"
from inline_snapshot.plugin import customize, Builder


@customize
def my_custom_handler(value, builder: Builder):
    # Your customization logic here
    if isinstance(value, YourCustomType):
        return builder.create_call(YourCustomType, [value.arg])
```

Once installed, the plugin will be automatically loaded by inline-snapshot.

### Plugin Specification

::: inline_snapshot.plugin
    options:
      heading_level: 3
      members: [InlineSnapshotPluginSpec]
      show_root_heading: false
      show_bases: false
      show_source: false



## Customize Examples

The following examples demonstrate common use cases for the `@customize` hook. Each example shows how to implement custom representation logic for different scenarios.

The [customize][inline_snapshot.plugin.InlineSnapshotPluginSpec.customize] hook controls how inline-snapshot generates your snapshots.
You should use it when you find yourself manually editing snapshots after they were created by inline-snapshot.

The hook can accept a `snapshot_value` argument. It contains the corresponding
existing snapshot value when inline-snapshot compares against one, and `...`
when there is no corresponding snapshot value (for example `snapshot()`, a
new list item, or a new dict key). Check `snapshot_value is ...` to detect
those cases.

For nested nodes you construct explicitly with `builder.create_*()`,
inline-snapshot may not know the corresponding original runtime value.
Changes to such nodes inherit their `fix` or `update` category from the nearest
parent with a known original value. This also applies to matcher nodes: matching
the old snapshot does not by itself make their replacement an `update`.


### Custom constructor methods
One use case might be that you have a dataclass with a special constructor function that can be used for specific instances of this dataclass, and you want inline-snapshot to use this constructor when possible.

<!-- inline-snapshot-lib-set: rect.py -->
``` python title="rect.py"
from dataclasses import dataclass


@dataclass
class Rect:
    width: int
    height: int

    @staticmethod
    def make_square(size):
        return Rect(size, size)
```

You can define a hook in your `conftest.py` that checks if your value is a square and calls the correct constructor function.

<!-- inline-snapshot-lib-set: conftest.py -->
``` python title="conftest.py"
from rect import Rect
from inline_snapshot.plugin import customize
from inline_snapshot.plugin import Builder


@customize
def square_handler(value, builder: Builder):
    if isinstance(value, Rect) and value.width == value.height:
        return builder.create_call(Rect.make_square, [value.width])
```

This allows you to influence the code that is created by inline-snapshot.

<!-- inline-snapshot: create fix first_block outcome-passed=1 -->
``` python title="test_square.py"
from rect import Rect
from inline_snapshot import snapshot


def test_square():
    assert Rect.make_square(5) == snapshot(Rect.make_square(5))  # (1)!
    assert Rect(1, 1) == snapshot(Rect.make_square(1))  # (2)!
    assert Rect(1, 2) == snapshot(Rect(width=1, height=2))  # (3)!
    assert [Rect(3, 3), Rect(4, 5)] == snapshot(
        [Rect.make_square(3), Rect(width=4, height=5)]
    )  # (4)!
```

1. Your handler is used because you created a square
2. Your handler is used because you created a Rect that happens to have the same width and height
3. Your handler is not used because width and height are different
4. The handler is applied recursively to each Rect inside the list - the first is converted to `make_square()` while the second uses the regular constructor

### dirty-equals expressions
It can also be used to instruct inline-snapshot to use specific dirty-equals expressions for specific values.

<!-- inline-snapshot-lib-set: conftest.py -->
``` python title="conftest.py"
from inline_snapshot.plugin import customize
from inline_snapshot.plugin import Builder
from dirty_equals import IsNow


@customize
def is_now_handler(value):
    if value == IsNow():
        return IsNow
```

As explained in the [customize hook specification][inline_snapshot.plugin.InlineSnapshotPluginSpec.customize], you can return types other than Custom objects.
inline-snapshot includes a built-in handler in its default plugin that converts dirty-equals expressions back into source code, which is why you can return `IsNow` directly without using the builder.
This approach is much simpler than using `builder.create_call()` for complex dirty-equals expressions.

<!-- inline-snapshot: create fix first_block outcome-passed=1 -->
``` python title="test_is_now.py"
from datetime import datetime
from dirty_equals import IsNow  # (1)!
from inline_snapshot import snapshot


def test_is_now():
    assert datetime.now() == snapshot(IsNow)
```

1. inline-snapshot also creates the imports when they are missing

!!! important
    inline-snapshot will never change the dirty-equals expressions in your code because they are [unmanaged](eq_snapshot.md#unmanaged-snapshot-values).
    Using `@customize` with dirty-equals is a one-way ticket. Once the code is created, inline-snapshot does not know if it was created by inline-snapshot itself or by the user and will not change it when you change the `@customize` implementation, because it has to assume that it was created by the user.


### Conditional external objects

`create_external` can be used to store values in external files if a specific criterion is met.

<!-- inline-snapshot-lib-set: conftest.py -->
``` python title="conftest.py"
from inline_snapshot.plugin import customize
from inline_snapshot.plugin import Builder


@customize
def long_string_handler(value, builder: Builder):
    if isinstance(value, str) and value.count("\n") > 5:
        return builder.create_external(value)
```

<!-- inline-snapshot: create fix first_block outcome-passed=1 outcome-errors=1 -->
``` python title="test_long_strings.py"
from inline_snapshot import external, snapshot


def test_long_strings():
    assert "a\nb\nc" == snapshot(
        """\
a
b
c\
"""
    )
    assert "a\n" * 50 == snapshot(
        external("uuid:e3e70682-c209-4cac-a29f-6fbed82c07cd.txt")
    )
```

### Reusing local variables

There are times when your local or global variables become part of your snapshots, like UUIDs or user names.
Customize hooks accept `local_vars` and `global_vars` as arguments that can be used to generate the code.

<!-- inline-snapshot-lib-set: conftest.py -->
``` python title="conftest.py"
from inline_snapshot.plugin import customize
from inline_snapshot.plugin import Builder


@customize
def local_var_handler(value, builder, local_vars):
    for var_name, var_value in local_vars.items():
        if var_name.startswith("v_") and var_value == value:
            return builder.create_code(var_name)
```

We check all local variables to see if they match our naming convention and are equal to the value that is part of our snapshot, and return the local variable if we find one that fits the criteria.


<!-- inline-snapshot: create fix first_block outcome-passed=1 -->
``` python title="test_user.py"
from inline_snapshot import snapshot


def get_data(user):
    return {"user": user, "age": 55}


def test_user():
    v_user = "Bob"
    some_number = 50 + 5

    assert get_data(v_user) == snapshot({"user": v_user, "age": 55})
```

inline-snapshot uses `v_user` because it met the criteria in your customization hook, but not `some_number` because it does not start with `v_`.
You can also do this only for specific types of objects or for a whitelist of variable names.
It is up to you to set the rules that work best in your project.

!!! note
    It is not recommended to check only for the value because this might result in local variables which become part of the snapshot just because they are equal to the value and not because they should be there (see `age=55` in the example above).
    This is also the reason why inline-snapshot does not provide default customizations that check your local variables.
    The rules are project-specific and what might work well for one project can cause problems for others.

### Creating special code

Let's say that you have an array of secrets which are used in your code.

<!-- inline-snapshot-lib: my_secrets.py -->
``` python title="my_secrets.py"
secrets = ["some_secret", "some_other_secret"]
```

<!-- inline-snapshot-lib: get_data.py -->
``` python title="get_data.py"
from my_secrets import secrets


def get_data():
    return {"data": "large data block", "used_secret": secrets[1]}
```

The problem is that `--inline-snapshot=create` puts your secret into your test.

<!-- inline-snapshot: create first_block outcome-passed=1 -->
``` python
from get_data import get_data
from inline_snapshot import snapshot


def test_my_class():
    assert get_data() == snapshot(
        {"data": "large data block", "used_secret": "some_other_secret"}
    )
```

Maybe this is not what you want because the secret is a different one in CI or for every test run or the raw value leads to unreadable tests.
What you can do now, instead of replacing `"some_other_secret"` with `secrets[1]` by hand, is to tell inline-snapshot in your *conftest.py* how it should generate this code.

<!-- inline-snapshot-lib-set: conftest.py -->
``` python title="conftest.py"
from my_secrets import secrets
from inline_snapshot.plugin import customize, Builder, ImportFrom


@customize
def secret_handler(value, builder: Builder):
    for i, secret in enumerate(secrets):
        if value == secret:
            return builder.create_code(
                f"secrets[{i}]",
                imports=[ImportFrom("my_secrets", "secrets")],
            )
```

The [`create_code()`][inline_snapshot.plugin.Builder.create_code] method takes the desired code representation. The `imports` parameter adds the necessary import statements.

inline-snapshot will now create the correct code and import statement when you run your tests with `--inline-snapshot=update`.

<!-- inline-snapshot: update outcome-passed=1 -->
``` python hl_lines="4 5 9"
from get_data import get_data
from inline_snapshot import snapshot

from my_secrets import secrets


def test_my_class():
    assert get_data() == snapshot(
        {"data": "large data block", "used_secret": secrets[1]}
    )
```

!!! question "why update?"
    `"some_other_secret"` was already a correct value for your assertion and `--inline-snapshot=fix` only changes code when the current value is not correct and needs to be fixed. `update` is the category for all other changes where inline-snapshot wants to generate different code which represents the same value as the code before.

    You only have to use `update` when you changed your customizations and want to use the new code representations in your existing tests. The new representation is also used by `create` or `fix` when you write new tests.

    The `update` category is not enabled by default for `--inline-snapshot=review/report`.
    You can read [here](categories.md#update) more about it.









## Reusing existing imports

Use [`builder.create_import_reference(module, name)`][inline_snapshot.plugin.Builder.create_import_reference]
when a customization needs to reference an imported class, function, or other object.
It returns a node that can be passed to methods such as `builder.create_call()`.

For example, `builder.create_import_reference("pandas", "DataFrame")` adapts to imports
visible at the snapshot:

| Existing import | Generated reference |
| --- | --- |
| `import pandas as pd` | `pd.DataFrame` |
| `from pandas import DataFrame as DF` | `DF` |
| `import pandas` | `pandas.DataFrame` |
| No matching import | `DataFrame`, adding `from pandas import DataFrame` |

Directly imported names take precedence over module references. Local imports are
also recognized, and references shadowed by another value are ignored. Ordinary
assignments are not treated as imports.

Specify `style="import"` to request `import pandas` and the reference
`pandas.DataFrame`, or `style="import-from"` to request `from pandas import DataFrame`
and the reference `DataFrame`. These options apply when no matching import is
visible; existing references are reused by default.
With `style="import", import_as="pd"`, the helper requests `import pandas as pd`.
With `style="import-from", import_as="DF"`, it requests
`from pandas import DataFrame as DF`. If only `import_as` is specified, the alias
applies to the imported name, using `import-from` style.

Set `enforce=True` to require the selected style and alias even when a different
matching import is visible. For example,
`builder.create_import_reference("pandas", "DataFrame", style="import", import_as="pd", enforce=True)`
requests `import pandas as pd` and generates `pd.DataFrame` even if `DataFrame`
is already imported directly. With `enforce=False` (the default), that existing
`DataFrame` reference would be reused.

Requested imports that already exist are not duplicated. If the required binding
is occupied by a different value, the helper raises `UsageError`; choose another
alias or import style to avoid the conflict.

The lower-level `Import` and `ImportFrom` objects also accept an optional
`asname` argument for use with `builder.create_code(..., imports=[...])`.

## Reference
::: inline_snapshot.plugin
    options:
      heading_level: 3
      members: [hookimpl,customize,Builder,Custom,Import,ImportFrom,Storage,StorageValue,ExternalLocation,StorageLookupError]
      show_root_heading: false
      show_bases: false
      show_source: false
