# Getting started (developer prototype)

> This guide is for developers contributing to the project. It is not the installation guide for the future end-user application.

## Requirements

- Python 3.10 or newer
- pip
- A modern browser for the current Streamlit prototype

## Install for development

Create and activate a virtual environment, then install:

    python -m venv .venv
    # Windows PowerShell: .venv\\Scripts\\Activate.ps1
    # Linux/macOS: source .venv/bin/activate
    pip install -e ".[dev]"

## Run tests

    pytest

## Launch the current prototype

    streamlit run app/Home.py

## Try a project

1. Enter annual electricity, heat and hot-water demand.
2. Enter EV mileage and usable roof area.
3. Independently set each technology to Auto, Include or Exclude.
4. Select an automation platform and communication protocols.
5. Run the screening analysis and inspect the warnings.

The current prototype estimates PV capacity from roof area and uses a generic seasonal COP for heat-pump electricity. It does not size heat pumps from annual demand, simulate storage, or calculate hourly self-consumption. Do not use it as an installation design.

## End-user installation

The final product is intended to be distributed as a ready-to-run Windows installer and portable package. End users will not be expected to install Python, pip, Streamlit or developer dependencies. That downloadable desktop build does not exist yet; see [Desktop distribution](DISTRIBUTION.md) for its acceptance criteria and implementation plan.
