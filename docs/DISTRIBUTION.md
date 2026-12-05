# Desktop distribution and release strategy

## Product requirement

The finished product must be downloadable and usable by a non-technical user without installing Python, Node.js, a database, compilers, package managers or separate simulation libraries.

The application remains free and open source under the repository license. Each published release will provide checksums, version notes and a clear list of supported operating systems.

## Release targets

1. **First public end-user target: Windows 10/11 64-bit.**
   - A signed installer when signing credentials and budget are available.
   - A portable ZIP build that can be extracted and run without administrator rights where Windows permits it.
   - The installer must bundle the runtime and all required application dependencies.
2. **Later targets:** Linux AppImage or equivalent and macOS universal package. These are separate release artifacts, not prerequisites for the first Windows release.

Do not advertise an installer as ready until a clean Windows machine has been used to verify installation, first launch, offline operation, upgrade and uninstall.

## Architecture decision

The current Streamlit application is a developer prototype. It requires Python and pip and opens a browser; it is not the final consumer distribution.

The end-user application should use a desktop shell with a native, guided interface. The preferred implementation path is **PySide6 + PyInstaller**, subject to a small packaging proof-of-concept:

- PySide6 provides the desktop window and user interface.
- The calculation engine remains a separate Python package with no UI dependency.
- PyInstaller bundles the Python interpreter, application code, Qt runtime and required libraries.
- Windows installer generation can use Inno Setup. The portable ZIP is built from the same frozen application.
- The UI must not require a separately installed browser, local server, Python runtime or database.
- Local project files and reports remain usable offline. Online climate/resource downloads and update checks are optional features.

This is a preferred implementation decision, not a claim that the packaged application already exists. Before adopting it permanently, build a minimal proof-of-concept on Windows and test Qt plugin collection, antivirus false positives, startup time, application size and clean-machine execution.

## Dependency and offline policy

- Runtime dependencies must be explicit, pinned or constrained, license-reviewed and bundled.
- Development tools such as pytest, Ruff, build tools and packaging tools must never be required by end users.
- No first-run package installation, command-line setup, Docker, WSL or administrator-only dependency installation.
- No mandatory cloud account or telemetry.
- The core simulator must work without internet access using built-in sample profiles and locally entered data.
- Any external dataset must show its source, date, license, geographical coverage and whether it is available offline.
- Updates must be user-controlled and must not silently overwrite project files.

## Release pipeline

A release pipeline should, in order:

1. Run unit tests, type/static checks and physics/regression tests.
2. Build the frozen application on the target operating system (avoid cross-compiling Windows from Linux).
3. Generate portable and installer artifacts.
4. Run smoke tests on a clean Windows runner or clean virtual machine.
5. Produce SHA-256 checksums and a release manifest.
6. Publish artifacts to GitHub Releases only after the release checks pass.

Do not publish nightly or unverified builds as stable releases. Mark early downloadable builds as preview/alpha and include known limitations.

## Acceptance criteria for the first end-user release

- A non-technical Windows user can download one file, install or extract it, and launch the program.
- No Python, pip, Node.js, database, Docker or developer tooling is required.
- The program launches without an internet connection.
- A sample project opens and can be simulated offline.
- A user can create, save, reopen, duplicate and export a project.
- A failed or interrupted update cannot destroy project data.
- Uninstalling the application does not silently delete user project files.
- The installer, portable build and source version identify the same release.
- The license and third-party notices are included.

## Current status

**Not implemented yet.** The repository currently contains a Python/Streamlit prototype. The next engineering steps are:

1. Keep the physics and simulation engine independent from the UI.
2. Establish automated tests for the simulation engine.
3. Build a minimal PySide6 packaging proof-of-concept.
4. Verify a Windows portable build and installer on a clean machine.
5. Move the guided project workflow to the desktop UI.
6. Add signed releases when signing infrastructure is available.

The application must not be described as a ready-to-install desktop program until these acceptance tests pass.
