# Windows packaging spike — PySide6 + PyInstaller

**Status:** workflow added; Windows execution and measured results pending.  
**Purpose:** test whether a small native Qt desktop shell can be frozen into a self-contained Windows x64 folder. This is a packaging experiment, not the final ESO UI and not a release artifact.

## Pinned toolchain

- Python 3.11 (GitHub Windows runner).
- PySide6 6.12.1.
- PyInstaller 6.22.3.
- One-folder build (`--onedir`) rather than one-file. One-folder is easier to inspect, tends to start faster and keeps replaceable Qt DLLs visible.

## What the workflow tests

1. Build on a native `windows-latest` runner.
2. Launch the packaged Qt Widgets application in offscreen mode.
3. Remove `PYTHONHOME` and `PYTHONPATH`, and reduce `PATH` to Windows system folders so the executable cannot accidentally rely on the runner's Python installation.
4. Set HTTP/HTTPS proxy variables to an unreachable local endpoint. The smoke application has no network dependency.
5. Record the frozen folder size and process startup duration in the Actions summary.

The workflow does not publish or upload the executable. It only records the build and smoke-test evidence.

## Acceptance and interpretation

A successful run proves only that this minimal Qt application can be frozen and launched on the hosted Windows runner. It does not prove that the current Streamlit prototype has been migrated, that a complete ESO build fits a size target, or that a clean third-party PC installation is ready.

After the first run, record:
- exact workflow run and commit;
- total folder size;
- process startup time (runner measurement, not a user-PC benchmark);
- missing Qt plugins/DLLs, if any;
- Windows Defender/SmartScreen observations if a separate clean VM is available.

Do not set a strict installer-size limit until the first measurement exists. Do not select one-file mode without separately measuring extraction time, startup and antivirus behavior.

## Licensing gate

PySide6 6.12.1 is published under the Qt for Python open-source licensing options (LGPLv3 or GPLv2/GPLv3; a commercial licence is also offered). A PySide6 build is therefore **not** MIT-only. Before shipping any bundled Qt application, review the exact Qt modules and DLLs included, provide required licence/attribution notices, preserve the ability to replace LGPL shared libraries as applicable, and check all other Qt/PyInstaller components. PyInstaller 6.22.3 itself uses GPL-2.0-or-later with a bootloader exception, plus Apache-2.0 for specified runtime-hook files. The upstream exception permits generated bundles to be shipped under the application's own licence, subject to the licences of bundled dependencies; modifying and redistributing PyInstaller itself has separate GPL obligations. Do not confuse the build tool's licence with the Qt runtime's LGPL obligations.

This spike is not approval to distribute a product binary.

Primary references:
- PySide6 6.12.1 package and licence: https://pypi.org/project/PySide6/6.12.1/
- PyInstaller release history: https://pyinstaller.org/en/latest/CHANGES.html

## Next decision

If the POC passes, compare the measured footprint and maintenance cost against a bundled Python runtime with the current Streamlit prototype. Then decide whether to continue with PySide6, keep Streamlit only for development, or evaluate another desktop shell. Do not start a full UI rewrite based solely on a successful smoke test.
