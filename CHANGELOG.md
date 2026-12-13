
<a id='changelog-0.38.0'></a>
# v0.38.0 — 2026-12-13

## Added

- Add `Builder.create_import_reference(module, name, *, style="import-from", import_as=None, enforce=False)` to reuse visible import aliases, with a preferred style and alias for new imports. Set `enforce=True` to require the selected import form instead of reusing existing references.
- Support `asname` aliases in `Import` and `ImportFrom` customization helpers.

## Fixed

- Avoid comparing unmanaged `snapshot_arg()` values with parameter defaults when preparing source changes, preserving values captured by stateful equality matchers.

<a id='changelog-0.37.1'></a>
# v0.37.1 — 2026-12-06

## Fixed

- Handle non-finite float and complex snapshots with executable representations. Use dirty-equals matchers for non-finite floats when installed, and `HasRepr` for complex values and as a fallback without dirty-equals.

<a id='changelog-0.37.0'></a>
# v0.37.0 — 2026-11-18

## Added

- Added `is_snapshot()` so extensions can recognize inline and external snapshot objects.

<a id='changelog-0.36.2'></a>
# v0.36.2 — 2026-11-09

## Fixed

- Reduce memory use in active snapshot modes by eagerly recording snapshot changes without retaining completed test frames until the final report.

<a id='changelog-0.36.1'></a>
# v0.36.1 — 2026-10-12

## Changed

- Defer generating source representations until they are needed, improving performance when comparing matching snapshots with updates disabled.

- Speed up snapshot conversion for literal constants, especially in large lists and dictionaries.
- Built-in literal values are always managed; attempting to register their types as unmanaged raises `TypeError`.
- Scope unmanaged type registrations to the current snapshot context, inheriting registrations from the parent context.

- Speed up snapshot comparisons by avoiding unnecessary deep copies of immutable built-in values.

- Speed up snapshot conversion by reading AST constant values directly instead of compiling and evaluating them.

## Fixed

- Respect `show-updates` in the short report, hiding snapshot representation change messages when it is disabled.

<a id='changelog-0.36.0'></a>
# 0.36.0 — 2026-10-02

## Added

- The `customize` hook now receives a `snapshot_value` argument with the
  corresponding existing snapshot value, or `...` when there is no
  corresponding snapshot.

<a id='changelog-0.35.4'></a>
# 0.35.4 — 2026-08-11

## Fixed

- Prevented `--inline-snapshot=trim` from changing snapshots when a test body
  fails or pytest is limited with `-k`, a test path, or a test node ID. Skipped
  tests and fixture teardown errors do not prevent trimming. A message now
  explains why trimming was disabled when it was requested implicitly. An
  explicit `--inline-snapshot=trim` overrides this safeguard.

- Fixed a crash during session finalization when pytest's capture plugin is disabled.

<a id='changelog-0.35.3'></a>
# 0.35.3 — 2026-07-27

## Added

- Added `Builder.create_set()` for creating set expressions in customization
  functions.

## Fixed

- Fixed set snapshot serialization to be deterministic for partially ordered values
  such as incomparable `frozenset` members.

- Fixed a crash when an unknown `--inline-snapshot` flag is provided, without running report finalization or modifying external snapshot tracking files.

<a id='changelog-0.35.2'></a>
# 0.35.2 — 2026-07-16

## Fixed

- fix passing `PYTHONPATH`, `PYTHONWARNINGS`, and `PYTHONDONTWRITEBYTECODE`
  while running the test suite.

<a id='changelog-0.35.1'></a>
# 0.35.1 — 2026-07-16

## Fixed

- fix passing `PYTEST_DISABLE_PLUGIN_AUTOLOAD` and `PYTEST_PLUGINS` while running the test suite.

<a id='changelog-0.35.0'></a>
# 0.35.0 — 2026-07-15

## Changed

- inline-snapshot now tracks source files that use `external()` in `.inline-snapshot/files_using_external.txt` (inside `storage-dir`) and uses this tracked list to detect and trim unused external snapshots.
- The `tool.inline-snapshot.test-dir` configuration option is only used as a compatibility fallback when `files_using_external.txt` does not exist yet.

- Documentation examples now use rich terminal snapshots to show pytest output with colors and formatting.

<a id='changelog-0.34.2'></a>
# 0.34.2 — 2026-06-19

## Fixed

- Fixed snapshot updates when pytest reuses stale assertion-rewrite cache files after a test folder is moved, which could leave cached code objects pointing at the old source path ([#369](https://github.com/15r10nk/inline-snapshot/issues/369)).

<a id='changelog-0.34.1'></a>
# 0.34.1 — 2026-06-05

## Fixed

- Fixed `snapshot_arg()` to use the `fix` category (instead of `create`) when creating an argument with an existing non-ellipsis default argument value.

<a id='changelog-0.34.0'></a>
# 0.34.0 — 2026-05-29

## Added

- `get_snapshot_value()` now accepts a `which` parameter (`"new"` or `"old"`) to select whether to return the new (just-compared) or the old (previously stored) snapshot value ([#336](https://github.com/15r10nk/inline-snapshot/issues/336)).

## Fixed

- `Example.run_pytest`: deterministic test order by using `-p no:ranodmly`

<a id='changelog-0.33.0'></a>
# 0.33.0 — 2026-05-12

## Added

- [`snapshot_arg()`](https://15r10nk.github.io/inline-snapshot/latest/snapshot_arg), which lets you move `snapshot()` calls from the call site into the helper function itself.

- **Example.format()**: new method to format a Python file in the example using Black.

- **Example.is_formatted()**: new method to check whether a Python file in the example is already Black-formatted.

## Changed

- **Example.run_inline**: exception strings in `raises` are now formatted the same way `inline_snapshot.extra.raises` does, which is shorter for small assertions like `raises=snapshot("UsageError: default value cannot be a Custom value")`.

- **Example.run_inline**: the `raises`, `stderr`, and `changed_files` arguments are now handled with `snapshot_arg()`, so `snapshot()` is no longer needed at the call site. `raises` defaults to `"<no exception>"` and `changed_files` defaults to `{}`.

- **Example.run_inline**: the `reported_categories` argument is now handled with `snapshot_arg()` and its type changed from `list[Category]` to `set[Category]`. It is now only asserted when the reported categories differ from the CLI flags passed via `args`.

- **Example.run_pytest**: the `returncode`, `error`, `stderr`, `changed_files`, and `outcomes` arguments are now handled with `snapshot_arg()`, so `snapshot()` is no longer needed at the call site. `returncode` defaults to `0`, `changed_files` defaults to `{}`, and `outcomes` defaults to `{"passed": 1}`.

- **Example.run_pytest**: the `error` assertion is now only performed on Python ≥ 3.11.

- **Example.run_pytest**: stdout and stderr are now printed as Rich panels instead of plain text.

- **extra.raises**: the `exception` argument is now handled with `snapshot_arg()`, so `snapshot()` is no longer needed at the call site.

- **extra.prints**: the `stdout` and `stderr` arguments are now handled with `snapshot_arg()`, so `snapshot()` is no longer needed at the call site.

- **extra.warns**: the `expected_warnings` argument is now handled with `snapshot_arg()`, so `snapshot()` is no longer needed at the call site.

- **extra.Transformed** and **extra.transformation**: the `value` argument is now handled with `snapshot_arg()`.

## Fixed

- Fixed `repr(external_file(...))` to use a path relative to the calling file instead of the absolute path, which also fixes incorrect reprs on Windows.

<a id='changelog-0.32.7'></a>
# 0.32.7 — 2026-04-23

## Fixed

- Fixed snapshot comparison for dicts where keys are dataclass instances (or other custom objects used as dict keys), which previously caused corrupted snapshots — either collapsing multiple entries into one or appending duplicate keys on subsequent runs ([#363](https://github.com/15r10nk/inline-snapshot/issues/363)).
- Fixed tuple snapshot updates to compare elements positionally rather than using sequence alignment, so existing expressions (e.g. `3 + 3`) are preserved when elements are removed from or added to a tuple.

<a id='changelog-0.32.6'></a>
# 0.32.6 — 2026-04-10

## Fixed

- Pydantic models, attrs and dataclasses with `NewType`-typed fields now generate correct snapshots that wrap the field value with the `NewType` constructor (e.g. `Something(some_id=SomeID(1))` instead of `Something(some_id=1)`). This could only be fixed for Python >= 3.10.

<a id='changelog-0.32.5'></a>
# 0.32.5 — 2026-03-13

## Fixed

- Fixed a bug where tuples used as snapshot keys caused problems because they had the same hash value ([#358](https://github.com/15r10nk/inline-snapshot/issues/358))

<a id='changelog-0.32.4'></a>
# 0.32.4 — 2026-03-01

## Added

- Added `context_managers` parameter to `Example.run_inline()`, allowing tests to inject context managers (e.g. `unittest.mock.patch`) that are active during `show_report()`.

## Fixed

- Fixed `UsageError("unmanaged values cannot be compared with snapshots")` raised during session teardown when using `-k` to filter tests ([#355](https://github.com/15r10nk/inline-snapshot/issues/355)). This was caused by inline-snapshot trying to update snapshots that were never compared. This is a rare edge case that caused problems when matchers were used, so it has been removed.

<a id='changelog-0.32.3'></a>
# 0.32.3 — 2026-02-24

## Changed

- Improved performance of `snapshot()` by using lazy evaluation.

## Fixed

- Fixed code generation for Call objects created with `builder.create_call()`.
- use the handler for datetime types only for the concrete types and not the subclasses.

<a id='changelog-0.32.2'></a>
# 0.32.2 — 2026-02-21

## Fixed

- Tuples in snapshots were converted internally into lists if they were evaluated more than once ([#349](https://github.com/15r10nk/inline-snapshot/issues/349))

<a id='changelog-0.32.1'></a>
# 0.32.1 — 2026-02-17

## Fixed

- Fixed handling of `datetime` and `time` objects with timezone information. The `tzinfo` parameter is now properly included in snapshots, and `timezone.utc` is represented with the correct import (`from datetime import timezone`).

- Fixed customize hook registration to properly check if objects are functions before inspecting the `inline_snapshot_impl` attribute, preventing potential attribute errors when scanning conftest modules.

<a id='changelog-0.32.0'></a>
# 0.32.0 — 2026-02-13

## Removed

- removed support for python 3.8 because it is end-of-life

## Added

- `pathlib.Path/PurePath` values are now never stored as `Posix/WindowsPath` or their Pure variants, which improves the writing of platform independent tests.

- Support for [import statement generation](https://15r10nk.github.io/inline-snapshot/latest/plugin/#inline_snapshot.plugin.Builder.create_code) for all types and user-customized code.
- Added a new way to customize snapshot creation with [`@customize`](https://15r10nk.github.io/inline-snapshot/latest/plugin/#inline_snapshot.plugin.InlineSnapshotPluginSpec.customize).
- Added a [plugin system](https://15r10nk.github.io/inline-snapshot/latest/plugin/#creating-a-plugin-package) which allows you to reuse customizations across multiple projects.
- Added support for [conditional external](https://15r10nk.github.io/inline-snapshot/latest/plugin/#conditional-external-objects) storage to automatically store values in external files based on custom criteria (e.g., string length, data size).
- Added built-in handlers for `datetime.datetime`, `date`, `time`, and `timedelta` that generate clean snapshots with proper imports.
- Generates `__file__` instead of the filename string of the current source file.
- Uses dirty-equals `IsNow()` instead of the current datetime when the time value equals the current time.

## Deprecated

- Deprecated `@customize_repr` which can be replaced with `@customize`.

## Fixed

- `raises` catches BaseException instead of Exception. This ensures that SystemExit and KeyboardInterrupt are also caught.

- pytest --color flag is now respected

<a id='changelog-0.31.1'></a>
# 0.31.1 — 2025-11-07

## Fixed

- Format commands with pipelines (using `|`) now properly fail when any command in the pipeline returns a non-zero exit code ([#320](https://github.com/15r10nk/inline-snapshot/issues/320)). Previously, only the last command's exit code was considered, which could allow formatting to succeed even when intermediate commands failed.

<a id='changelog-0.31.0'></a>
# 0.31.0 — 2025-10-27

## Changed

- **BREAKING CHANGE:** An exception is now raised when you use `external()` in files that are not inside your `tests/` directory (or any other directory that you can configure with [tool.inline-snapshot.test-dir](https://15r10nk.github.io/inline-snapshot/latest/configuration/#test-dir)).

- Users are now notified if they use the same UUID for multiple external snapshots, which can happen when copying one test as a template for a new test. The snapshots should be reset to an empty `external()` and recreated with inline-snapshot.

## Fixed

- Updated `--snapshot` flag to `--inline-snapshot` in session hints ([#316](https://github.com/15r10nk/inline-snapshot/issues/316)).

- The lookup for external snapshots has been improved ([#292](https://github.com/15r10nk/inline-snapshot/issues/292)).

<a id='changelog-0.30.1'></a>
# 0.30.1 — 2025-10-20

## Fixed

- Disable ensure ascii in json.dump to support non-ASCII characters in external files

<a id='changelog-0.30.0'></a>
# 0.30.0 — 2025-10-15

## Added

- The `test-dir` config option can now also be a list of paths ([#307](https://github.com/15r10nk/inline-snapshot/issues/307))

- added Python 3.14 support

<a id='changelog-0.29.4'></a>
# 0.29.4 — 2025-10-13

## Changed

- `External.run_inline()` now uses the same logic as `External.run_pytest`.

## Fixed

- inline-snapshot now supports different Python file encodings and recognizes encoding comments such as `# -*- coding: windows-1251 -*-` ([#305](https://github.com/15r10nk/inline-snapshot/issues/305)).

<a id='changelog-0.29.3'></a>
# 0.29.3 — 2025-10-04

## Fixed

- xdist is now detected properly.

<a id='changelog-0.29.2'></a>
# 0.29.2 — 2025-10-01

## Fixed

- fixed string formatting with black which caused invalid snapshots ([#301](https://github.com/15r10nk/inline-snapshot/issues/301))

    ``` python
    assert " a " == snapshot("a")
    ```

<a id='changelog-0.29.1'></a>
# 0.29.1 — 2025-09-24

## Changed

- `Example.run_inline` can now be used with `["--inline-snapshot=disable"]`.

## Fixed

- `--inline-snapshot=report` now shows the same changes for external snapshots as `--inline-snapshot=review` ([#298](https://github.com/15r10nk/inline-snapshot/issues/298)).
- Fixed a crash when generating reports for `external_file("some_non_existing_file.txt")`.

<a id='changelog-0.29.0'></a>
# 0.29.0 — 2025-09-15

## Fixed

- handle in cases where `pytest_unconfigure` is called but not `pytest_configure` ([#293](https://github.com/15r10nk/inline-snapshot/issues/293))

<a id='changelog-0.28.0'></a>
# 0.28.0 — 2025-08-24

## Added

- Added [`get_snapshot_value()`](https://15r10nk.github.io/inline-snapshot/latest/get_snapshot_value/), which removes all snapshot-specific wrappers and returns only the value of the snapshot.

<a id='changelog-0.27.2'></a>
# 0.27.2 — 2025-08-11

## Changed

- Improved documentation for `inline_snapshot.testing.Example`.

## Fixed

- inline-snapshot generates no longer triple quoted strings when it fixes cases like this ([#281](https://github.com/15r10nk/inline-snapshot/issues/281)):
    ``` python
    from inline_snapshot import snapshot


    def test_a():
        assert "" == snapshot(
            """
    a
    b\
    """
        )
    ```

<a id='changelog-0.27.1'></a>
# 0.27.1 — 2025-08-08

## Fixed

- Added explicit type hints to the `outsource()` function

<a id='changelog-0.27.0'></a>
# 0.27.0 — 2025-08-05

## Added

- Added [`inline_snapshot.extra.Transformed`](https://15r10nk.github.io/inline-snapshot/latest/extra/#inline_snapshot.extra.Transformed) and [`inline_snapshot.extra.transformation`](https://15r10nk.github.io/inline-snapshot/latest/extra/#inline_snapshot.extra.transformation) which can be used to transform values inside of snapshots.

- exposed `@declare_unmanaged` which allows you to create your own unmanaged types.

<a id='changelog-0.26.0'></a>
# 0.26.0 — 2025-07-31

## Changed

- You now have to specify `test-dir` in your pyproject.toml when you save your tests in a folder other than `tests/` in your project root ([#272](https://github.com/15r10nk/inline-snapshot/issues/272)).

## Fixed

- `pyproject.toml` is now also located based on the current directory and the `pytest-root`, which solves problems when you use inline-snapshot with uv-workspaces ([#272](https://github.com/15r10nk/inline-snapshot/issues/272)).

<a id='changelog-0.25.3'></a>
# 0.25.3 — 2025-07-27

## Fixed

- cleanup temporary path

<a id='changelog-0.25.2'></a>
# 0.25.2 — 2025-07-25

## Fixed

- Terminal with is preserved ([#212](https://github.com/15r10nk/inline-snapshot/issues/212))
- solved incompatibility with pytest\_pretty ([#265](https://github.com/15r10nk/inline-snapshot/issues/265))

- improved performance by checking for `"external"` in the code string before parsing the code and checking the AST ([#272](https://github.com/15r10nk/inline-snapshot/issues/272)).

<a id='changelog-0.25.1'></a>
# 0.25.1 — 2025-07-24

## Changed

- Removed unnecessary uuid7 dependency introduced in 0.25.0

## Fixed

- `external_file()` now follows the aliases defined by `register_format_alias()`.

<a id='changelog-0.25.0'></a>
# 0.25.0 — 2025-07-23

## Added

- New `external()` implementation with support for different data formats.
- Ability to declare custom external formats with `@register_format`.
- `external()` can now be used without `snapshot()`, such as `assert "long text" == external()` or inside snapshots like dirty-equals.

## Changed

- **BREAKING CHANGE**: You now have to declare format aliases if you used `outsource()` with a different suffix than `.txt` or `.bin` in the past.

    ``` python
    from inline_snapshot import register_format_alias, external

    # Can be declared in conftest.py
    register_format_alias(".html", ".txt")


    def test_html():
        assert outsource("<html></html>", suffix=".html") == snapshot()
    ```

<a id='changelog-0.24.0'></a>
# 0.24.0 — 2025-07-15

## Added

- Add/fix reproducible standard repr for functions

- added `llms.txt` to make the documentation for llms more accessible.

## Changed

- Improved the explanation of what it means when snapshots are disabled in CI runs ([#226](https://github.com/15r10nk/inline-snapshot/issues/226)).

- Added extra information to the reported failure when snapshots are fixed or created ([#240](https://github.com/15r10nk/inline-snapshot/issues/240)).

## Fixed

- fixed the representation of empty strings in sub-snapshots from triple-quotes to single-quotes `assert ""==snapshot({5: ""})[5]` ([#258](https://github.com/15r10nk/inline-snapshot/issues/258)).

- fix: changed format-command default to `""` ([#256](https://github.com/15r10nk/inline-snapshot/issues/256)).

<a id='changelog-0.23.2'></a>
# 0.23.2 — 2025-05-28

## Fixed

- The `readline` module doesn't have to be installed on non-windows systems.

<a id='changelog-0.23.1'></a>
# 0.23.1 — 2025-05-26

## Changed

- changed how the `Snapshot[T]` type is implemented.

## Fixed

- command line flags work again in CI ([#242](https://github.com/15r10nk/inline-snapshot/issues/242))

<a id='changelog-0.23.0'></a>
# 0.23.0 — 2025-04-25

## Changed

- snapshot updates are now disabled by default. They be enabled with `show-updates=true` in your config. This is done because they can confuse new inline-snapshot users and does not fit the way how most users work with inline-snapshot. updates will become much more useful when ([#177](https://github.com/15r10nk/inline-snapshot/issues/177)) is implemented.

<a id='changelog-0.22.3'></a>
# 0.22.3 — 2025-04-14

## Fixed

- A pycharm environment is no longer incorrectly recognized as a CI environment.

<a id='changelog-0.22.2'></a>
# 0.22.2 — 2025-04-14

## Fixed

- show correct diff when `pytest --inline-snapshot=report -vv` is used ([#231](https://github.com/15r10nk/inline-snapshot/issues/231))

<a id='changelog-0.22.1'></a>
# 0.22.1 — 2025-04-11

## Fixed

- The environment variable `INLINE_SNAPSHOT_DEFAULT_FLAGS` now takes precedence over all default flags defined in *pyproject.toml*.

- inline-snapshot can now be used in combination with `pytester.runpytest()`

<a id='changelog-0.22.0'></a>
# 0.22.0 — 2025-04-03

## Added

- You can now use the config option `skip-snapshot-updates-for-now` to skip the reporting of updates.
  But be aware that this option might not be there forever. Please create an issue if you think that the creation of snapshots can be improved.

<a id='changelog-0.21.3'></a>
# 0.21.3 — 2025-04-02

## Fixed

- Allowed inline-snapshot to work when pytest-xdist is disabled with `-n 0`.

<a id='changelog-0.21.2'></a>
# 0.21.2 — 2025-03-31

## Fixed

- `repr(Is(x))` returns the same value as `repr(x)` to provide nice pytest outputs ([#217](https://github.com/15r10nk/inline-snapshot/issues/217))

<a id='changelog-0.21.1'></a>
# 0.21.1 — 2025-03-29

## Changed

- trailing white spaces in multi-line strings are now terminated with an `\n\`.
    ``` python
    def test_something():
        assert "a   \nb\n" == snapshot(
            """\
    a   \n\
    b
    """
        )
    ```

<a id='changelog-0.21.0'></a>
# 0.21.0 — 2025-03-28

## Changed

- inline-snapshot uses now `--inline-snapshot=disable` during CI runs by default.
    This improves performance because `snapshot()` is then equal to:
    ``` python
    def snapshot(x):
        return x
    ```
    It also has benefits for the accuracy of your tests as it is less likely that inline snapshot will affect your tests in CI.

- The default flags have changed for cpython >= 3.11:
    * `--inline-snapshot=create,review` is used in an interactive terminal and
    * `--inline-snapshot=report` otherwise.

- The categories in the terminal output are now links to the documentation if it is supported by the terminal.

## Fixed

- Hide update section if the diff is empty because the change is reverted by the format-command.

<a id='changelog-0.20.10'></a>
# 0.20.10 — 2025-03-26

## Fixed

- Use of the correct snapshot category (update/fix) when deleting dataclass arguments.

<a id='changelog-0.20.9'></a>
# 0.20.9 — 2025-03-23

## Fixed

- `--inline-snapshot=create` preserves test failures now.

<a id='changelog-0.20.8'></a>
# 0.20.8 — 2025-03-20

## Fixed

- inline-snapshot now also works if you use `--no-summary` (which pycharm does if you run your tests from the IDE).

<a id='changelog-0.20.7'></a>
# 0.20.7 — 2025-03-14

## Changed

- Tests with failed snapshot comparisons now always result in a pytest `Error`, even if snapshots have been fixed or created.

<a id='changelog-0.20.6'></a>
# 0.20.6 — 2025-03-13

## Fixed

- Do not skip snapshots in conditional marked xfail tests.
  ``` python
  @pytest.mark.xfail(False, reason="...")
  def test_a():
      assert 5 == snapshot(3)  # <- this will be fixed


  @pytest.mark.xfail(True, reason="...")
  def test_b():
      assert 5 == snapshot(3)  # <- this not
  ```

<a id='changelog-0.20.5'></a>
# 0.20.5 — 2025-03-04

## Fixed

- correct normalization of "python3.9" to "python" in tests

<a id='changelog-0.20.4'></a>
# 0.20.4 — 2025-03-03

## Fixed

- Prevent a crash if a value cannot be copied and a UsageError is raised.

<a id='changelog-0.20.3'></a>
# 0.20.3 — 2025-02-28

## Fixed

- Use the black API directly to format python code.
  This solves issues with the upcoming click 8.2.0 ([#202](https://github.com/15r10nk/inline-snapshot/issues/202)) and problems in multithreading (https://github.com/15r10nk/inline-snapshot/pull/193#issuecomment-2660393512).

<a id='changelog-0.20.2'></a>
# 0.20.2 — 2025-02-13

## Fixed

- snapshots inside tests which are marked as xfail are now ignored ([#184](https://github.com/15r10nk/inline-snapshot/issues/184))

- Fixed a crash caused by the following code:

   ``` python
   snapshot(tuple())
   # or
   snapshot(dict())
   ```

<a id='changelog-0.20.1'></a>
# 0.20.1 — 2025-02-04

## Fixed

- Fixed a windows bug with the readline module ([#189](https://github.com/15r10nk/inline-snapshot/issues/189))

<a id='changelog-0.20.0'></a>
# 0.20.0 — 2025-02-01

## Changed

- pytest assert rewriting works now together with inline-snapshot if you use `cpython>=3.11`

- `...` is now a special value to *create* snapshot values.
   The value change in `assert [5,4] == snapshot([5,...])` is now a *create* (previously it was a *fix*)

## Fixed

- fixed some issues with dataclass arguments

- fixed an issue where --inline-snapshot=review discarded the user input and never formatted
  the code if you used cpython 3.13.

<a id='changelog-0.19.3'></a>
# 0.19.3 — 2025-01-15

## Fixed

- raise no assertion for positional arguments inside constructor methods.

<a id='changelog-0.19.2'></a>
# 0.19.2 — 2025-01-15

## Fixed

- fixed a crash when you changed the snapshot to use a custom constructor method for dataclass/pydantic models.

    example:
    ``` python
    from inline_snapshot import snapshot
    from pydantic import BaseModel


    class A(BaseModel):
        a: int

        @classmethod
        def from_str(cls, s):
            return cls(a=int(s))


    def test_something():
        assert A(a=2) == snapshot(A.from_str("1"))
    ```

<a id='changelog-0.19.1'></a>
# 0.19.1 — 2025-01-12

## Added

- added the optional `inline-snapshot[dirty-equals]` dependency to depend on the dirty-equals version which works in combination with inline-snapshot.

## Fixed

- snapshots with pydantic models can now be compared multiple times

    ``` python
    class A(BaseModel):
        a: int


    def test_something():
        for _ in [1, 2]:
            assert A(a=1) == snapshot(A(a=1))
    ```

<a id='changelog-0.19.0'></a>
# 0.19.0 — 2025-01-10

## Added

- You can now specify which tool you want to use to format your code by setting a `format-command` in your [configuration](https://15r10nk.github.io/inline-snapshot/latest/configuration/#format-command).

## Changed

- **BREAKING-CHANGE** you have to install `inline-snapshot[black]` now if you want to format your code like in the previous versions. This option is not required if you use a `format-command`.

## Fixed

- Load default config values even if `[tool.inline-snapshot]` is missing.
  This makes the documented default shortcuts `--review` and `--fix` work.

<a id='changelog-0.18.2'></a>
# 0.18.2 — 2025-01-02

## Changed

- added `[dependency-groups]` to *pyproject.toml* and use uv and pytest to run tests in CI.

## Fixed

- use '.model_fields' on pydantic model class and not instance. This fixes a deprecation warning in the upcoming pydantic v2.11 ([#169](https://github.com/15r10nk/inline-snapshot/issues/169))

<a id='changelog-0.18.1'></a>
# 0.18.1 — 2024-12-22

## Fixed

- uv is now only used during test time if you run the inline-snapshot tests with `pytest --use-uv`
  This solves a problem if you want to package inline-snapshot in distributions ([#165](https://github.com/15r10nk/inline-snapshot/issues/165))

<a id='changelog-0.18.0'></a>
# 0.18.0 — 2024-12-21

## Added

- Support for a new `storage-dir` configuration option, to tell inline-snapshot where to store data files such as external snapshots.

## Fixed

- pydantic v1 is supported again. pydantic v1 & v2 create now the same snapshots. You can use `.dict()` to get the same snapshots like in inline-snapshot-0.15.0 for pydantic v1.

    ``` python
    class M(BaseModel):
        name: str


    def test_pydantic():
        m = M(name="Tom")
        assert m == snapshot(M(name="Tom"))
        assert m.dict() == snapshot({"name": "Tom"})
    ```

- Find `pyproject.toml` file in parent directories, not just next to the Pytest configuration file.

<a id='changelog-0.17.1'></a>
# 0.17.1 — 2024-12-17

## Fixed

- Code generation for sets is now deterministic.
  ``` python
  def test():
      assert {1j, 2j, 1, 2, 3} == snapshot({1, 1j, 2, 2j, 3})
  ```

<a id='changelog-0.17.0'></a>
# 0.17.0 — 2024-12-14

## Added

- [attrs](https://www.attrs.org/en/stable/index.html) can now contain unmanaged values

    ``` python
    import datetime as dt
    import uuid
    import attrs
    from dirty_equals import IsDatetime
    from inline_snapshot import Is, snapshot


    @attrs.define
    class Attrs:
        ts: dt.datetime
        id: uuid.UUID


    def test():
        id = uuid.uuid4()

        assert Attrs(dt.datetime.now(), id) == snapshot(
            Attrs(ts=IsDatetime(), id=Is(id))
        )
    ```

<a id='changelog-0.16.0'></a>
# 0.16.0 — 2024-12-12

## Added

- [`inline_snapshot.extra.warns`](https://15r10nk.github.io/inline-snapshot/latest/extra/#inline_snapshot.extra.warns) to captures warnings and compares them against expected warnings.
    ``` python
    def test_warns():
        with warns(snapshot([(8, "UserWarning: some problem")]), include_line=True):
            warn("some problem")
    ```

<a id='changelog-0.15.1'></a>
# 0.15.1 — 2024-12-10

## Fixed

- solved a bug caused by a variable inside a snapshot ([#148](https://github.com/15r10nk/inline-snapshot/issues/148))

<a id='changelog-0.15.0'></a>
# 0.15.0 — 2024-12-10

## Added

- snapshots [inside snapshots](https://15r10nk.github.io/inline-snapshot/latest/eq_snapshot/#inner-snapshots) are now supported.

    ``` python
    assert get_schema() == snapshot(
        [
            {
                "name": "var_1",
                "type": snapshot("int") if version < 2 else snapshot("string"),
            }
        ]
    )
    ```

- [runtime values](https://15r10nk.github.io/inline-snapshot/latest/eq_snapshot/#is) can now be part of snapshots.

    ``` python
    from inline_snapshot import snapshot, Is

    current_version = "1.5"
    assert request() == snapshot(
        {"data": "page data", "version": Is(current_version)}
    )
    ```

- [f-strings](https://15r10nk.github.io/inline-snapshot/latest/eq_snapshot/#f-strings) can now also be used within snapshots, but are currently not *fixed* by inline-snapshot.

## Changed

- *dirty-equals* expressions are now treated like *runtime values* or *snapshots* within snapshots and are not modified by inline-snapshot.

## Fixed

- inline-snapshot checks now if the given command line flags (`--inline-snapshot=...`) are valid

- `Example(...).run_pytest(raise=snapshot(...))` uses now the flags from the current run and not the flags from the Example.

<a id='changelog-0.14.2'></a>
# 0.14.2 — 2024-12-07

## Fixed

- do not crash when handling raw f-strings (`rf""`,`RF""`,...) ([#143](https://github.com/15r10nk/inline-snapshot/issues/143))

<a id='changelog-0.14.1'></a>
# 0.14.1 — 2024-12-04

## Fixed

- Don't crash for snapshots like `snapshot(f"")` ([#139](https://github.com/15r10nk/inline-snapshot/issues/139))
  It first appeared with pytest-8.3.4, but already existed before for cpython-3.11.
  f-strings in snapshots are currently not official supported, but they should not lead to crashes.

- skip formatting if black returns an error ([#138](https://github.com/15r10nk/inline-snapshot/issues/138))

<a id='changelog-0.14.0'></a>
# 0.14.0 — 2024-11-10

## Removed

- removed the `"Programming Language :: Python :: Implementation :: PyPy"` classifier which was incorrect, because inline-snapshot cannot fix snapshots on pypy.
  inline-snapshot now enforces `--inline-snapshot=disable` when used with an implementation other than cpython, which allows it to be used in packages that want to support pypy.

## Added

- command line shortcuts can be defined to simplify your workflows. `--review` and `--fix` are defined by default. See the [documentation](https://15r10nk.github.io/inline-snapshot/latest/configuration/) for details.

## Changed

- `--inline-snapshot=create/fix/trim/update` will no longer show reports for other categories.
  You can use `--inline-snapshot=create,report` if you want to use the old behaviour.

<a id='changelog-0.13.4'></a>
# 0.13.4 — 2024-11-07

## Changed

- use tomli instead of toml ([#130](https://github.com/15r10nk/inline-snapshot/issues/130))

<a id='changelog-0.13.3'></a>
# 0.13.3 — 2024-09-24

## Fixed

- removed non-optional dirty-equals dependency ([#118](https://github.com/15r10nk/inline-snapshot/issues/118))

<a id='changelog-0.13.2'></a>
# 0.13.2 — 2024-09-24

## Changed

- star-expressions in list or dicts where never valid and cause a warning now.
    ```
        other=[2]
        assert [5,2]==snapshot([5,*other])
    ```

## Fixed

- A snapshot which contains an dirty-equals expression can now be compared multiple times.

    ``` python
    def test_something():
        greeting = "hello"
        for name in ["alex", "bob"]:
            assert (name, greeting) == snapshot((IsString(), "hello"))
    ```
## v0.13.1 (2024-09-18)

### Fix

- Use tomllib instead of PyPI toml on Python 3.11 and later

## v0.13.0 (2024-09-10)

### Feat

- added extra.prints
- 3.13 support
- strings with one line-break at the end become no multiline strings

## v0.12.1 (2024-08-05)

### Fix

- add license to project metadata and some other fixes in pyproject.toml ([#104](https://github.com/15r10nk/inline-snapshot/issues/104))

## v0.12.0 (2024-07-22)

### Feat

- implement extra.raises
- added inline_snapshot.testing.Example which can be used to test 3rd-party extensions

## v0.11.0 (2024-07-07)

### Feat

- check if the result of copy.deepcopy() is equal to the copied value
- support for `enum.Enum`, `enum.Flag`, `type` and omitting of default values ([#73](https://github.com/15r10nk/inline-snapshot/issues/73))

## v0.10.2 (2024-05-28)

### Fix

- changed how --inline-snapshot=disable works in combination with xdist ([#90](https://github.com/15r10nk/inline-snapshot/issues/90))
- fix typo, rename 'theme' with 'them'

## v0.10.1 (2024-05-26)

### Fix

- trigger no update for trailing comma changes

## v0.10.0 (2024-05-21)

### BREAKING CHANGE

- removed support for python 3.7
- removed `--inline-snapshot-disable` option and replaced it with `--inline-snapshot=disable`

### Feat

- new flags: *disable*, *short-report*, *report* and *review*
- added config option and environment variable to specify default flags
- show diff of changed snapshots in pytest report
- interactive *review* mode

## v0.9.0 (2024-05-07)

### Feat

- check if inline-snapshot is used in combination with xdist and notify the user that this is not possible

### Fix

- change the quoting of strings does not trigger an update

## v0.8.2 (2024-04-24)

### Fix

- removed restriction that the snapshot functions has to be called snapshot ([#72](https://github.com/15r10nk/inline-snapshot/issues/72))
- report error in tear down for sub-snapshots with missing values ([#70](https://github.com/15r10nk/inline-snapshot/issues/70))
- element access in sub-snapshots does not create new values

## v0.8.1 (2024-04-22)

### Fix

- make typing less strict

## v0.8.0 (2024-04-09)

### Feat

- prevent dirty-equal values from triggering of updates
- fix lists by calculating the alignment of the changed values
- insert dict items
- delete dict items
- preserve not changed dict-values and list-elements

### Fix

- update with UndecidedValue
- handle dicts with multiple insertions and deletions
- handle lists with multiple insertions and deletions
- fixed typing and coverage

### Refactor

- removed old _needs_* logic
- removed get_result
- use _get_changes api for DictValue
- use _get_changes api for CollectionValue
- use _get_changes api for MinMaxValue
- use _get_changes
- moved some functions

## v0.7.0 (2024-02-27)

### Feat

- removed old --update-snapshots option

## v0.6.1 (2024-01-28)

### Fix

- use utf-8 encoding to read and write source files

## v0.6.0 (2023-12-10)

### Feat

- store snapshot values in external files

## v0.5.2 (2023-11-13)

### Fix

- remove upper bound from dependency in pyproject.toml

## v0.5.1 (2023-10-20)

### Fix

- show better error messages

## v0.5.0 (2023-10-15)

### Feat

- support 3.12

### Fix

- do not change empty snapshot if it is not used

## v0.4.0 (2023-09-29)

### Feat

- escaped linebreak at the start/end of multiline strings

### Fix

- added py.typed

## v0.3.2 (2023-07-31)

### Fix

- handle update flag in sub-snapshots correctly
- fixed some edge cases where sub-snapshots had problems with some flags
- string literal concatenation should trigger no update

## v0.3.1 (2023-07-14)

### Fix

- added `__all__` to inline_snapshot
- flags fix/trim/create/update are changing the matching snapshots

## v0.3.0 (2023-07-12)

### BREAKING CHANGE

- values have to be copyable with `copy.deepcopy`

### Fix

- snapshot the current value of mutable objects
  ``` python
  l = [1]
  assert l == snapshot([1])  # old behaviour: snapshot([1, 2])
  l.append(2)
  assert l == snapshot([1, 2])
  ```

## v0.2.1 (2023-07-09)

### Fix

- black configuration files are respected

## v0.2.0 (2023-06-20)

### Feat

- `value <= snapshot()` to ensure that something gets smaller/larger over time (number of iterations of an algorithm you want to optimize for example),
- `value in snapshot()` to check if your value is in a known set of values,
- `snapshot()[key]` to generate new sub-snapshots on demand.

- convert strings with newlines to triple quoted strings
  ``` python
  assert "a\nb\n" == snapshot(
      """a
  b
  """
  )
  ```
- preserve black formatting


## v0.1.2 (2022-12-11)

### Fix

- updated executing

## v0.1.1 (2022-12-08)

### Fix

- fixed typo in pytest plugin name

## v0.1.0 (2022-07-25)

### Feat

- first inline-snapshot version
