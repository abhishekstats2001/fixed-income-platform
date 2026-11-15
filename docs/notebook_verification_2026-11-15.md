# Notebook walkthrough verification — 15 November 2026

The notebook adds a visible, editable walkthrough of the existing M1/M2 work.
It calls the tested curve/bootstrap/quote-pricing functions rather than copying
their numerical implementations into notebook cells.

## Delivered outputs

- `notebooks/01_M1_M2_Interactive_Walkthrough.ipynb`: 34 cells, including 16 executed
  code cells, displayed data/results and seven embedded PNG figure outputs.
- `notebooks/01_M1_M2_Interactive_Walkthrough.html`: reading copy with the figures
  embedded; no running Python kernel is required to view the saved results.
- `notebooks/README.md`: opening, kernel selection, controls and reproducibility.
- `notebooks/execution_receipt.json`: default execution counts and input/output hashes.
- `notebooks/stress_execution_receipt.json`: independent March 2020 / -25bp run receipt.

## Executed checks

The default 2025-12-31 / +25bp parallel-shock notebook executed successfully in a
fresh kernel: **16 code cells, seven figures, zero errors**. A second fresh kernel
executed the same notebook with `2020-03-16` and `-25bp`, also with 16 code cells,
seven figures and zero errors. Each run preserved the archived SQLite database
and selected-history CSV byte-for-byte.

The notebook itself checks selected dataset IDs, row count, absence of duplicate
date/tenor records, a valid published input date, and the actual Treasury auction
price/accrual plus matching-convention QuantLib price. The runner fails on cell
errors, incomplete execution, missing figure outputs or modified historical inputs.

The rate-shock figure was visually inspected for readable axes, labels and units.
Saved historical validation results are labeled as saved evidence and kept separate
from the selected-date fit/holdout/shock calculations. The auction benchmark stays
on its documented instrument/settlement, independently of the date control.

## Reproducibility and scope

`requirements-notebooks-lock.txt` pins the notebook environment separately from
the core application's dependency lock, with platform-specific dependency markers.
The existing core lock and numerical source implementation remain unchanged.
GitHub runs an additional `notebook-walkthrough` job in a fresh kernel alongside
the full test suite and Compose check; final job results are available in Actions.

The current laptop also has a user Jupyter kernelspec named `fi-platform`, displayed
as **Fixed Income Platform (Python 3.12)**, pointing to the existing isolated Python
environment. Kernelspec configuration is machine-local and is not committed.

This closes the M1/M2 notebook presentation work. It does not claim completion of
the later general pricing, portfolio-risk, ML, credit or dashboard modules.
