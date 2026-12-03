# Getting started

## Requirements

- Python 3.10 or newer
- pip
- A modern browser for the Streamlit interface

## Install

Create and activate a virtual environment, then install:

    python -m venv .venv
    # Windows PowerShell: .venv\Scripts\Activate.ps1
    # Linux/macOS: source .venv/bin/activate
    pip install -e ".[dev]"

## Run tests

    pytest

## Launch the prototype

    streamlit run app/Home.py

## Try a project

1. Enter annual electricity, heat and hot-water demand.
2. Enter EV mileage and usable roof area.
3. Independently set each technology to Auto, Include or Exclude.
4. Select an automation platform and communication protocols.
5. Run the screening analysis and inspect the warnings.

The prototype currently estimates PV capacity from roof area and uses a generic seasonal COP for heat-pump electricity. It does not size heat pumps from annual demand, simulate storage, or calculate hourly self-consumption. Do not use it as an installation design.
