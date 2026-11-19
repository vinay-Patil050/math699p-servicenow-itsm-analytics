# MATH 699P - ITSM Incident Analytics & Reassignment Risk

**Status: work in progress.** This is a reproducible research and dashboard **prototype** for Chico State's MATH 699P Master's Project. It does **not** contain a completed capstone, validated real-data study, or an operational ServiceNow integration.

## Research goal
Use first-observed information from an IT service ticket to estimate whether the ticket will be reassigned again. Analyze historical service desk operations and present findings in a dashboard. The underlying public dataset was originally generated from ServiceNow.

**Data:** Amaral, C., Fantinato, M., & Peres, S. (2018). *Incident management process enriched event log* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C57S4H (CC BY 4.0). The released data contains **141,712 event rows**, **24,918 unique incidents**, and **36 attributes**. Download it yourself from https://archive.ics.uci.edu/dataset/498/incident%2Bmanagement%2Bprocess%2Benriched%2Bevent%2Blog

## What's here

```
README.md                    Start here
requirements.txt             Python packages
src/pipeline.py              Event cleaning, aggregation, model, evaluation
scripts/create_demo.py       Generates synthetic events (not research results)
scripts/run_pipeline.py      Runs model and exports dashboard data
dashboard/app.py             Local Streamlit dashboard
tests/test_pipeline.py       Reproducibility checks
data/demo/                   Synthetic demo CSV (okay to commit)
data/raw/                    Put real UCI CSV here (ignored by Git)
outputs/                     Generated metrics and model (ignored by Git)
docs/                        Research proposal, GitHub steps, data setup, status
service_now/IMPORT_GUIDE.md  Planned PDI import and dashboard steps
```

## Quick start - Windows PowerShell

Open the extracted project folder in File Explorer. Click the address bar, type `powershell`, and press Enter.

1. Install Python 3.11 or newer from https://www.python.org/downloads/ (check **Add Python to PATH** during installation).
2. Create the project's isolated Python environment:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use `.venv\Scripts\python.exe` before commands instead of activating. Or open **Command Prompt** and run `.venv\Scripts\activate.bat`.

3. Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

4. Verify the synthetic example first:

```powershell
python scripts/run_pipeline.py --demo
python -m pytest -q
python -m streamlit run dashboard/app.py
```

Your browser should display the dashboard. **Synthetic demo values are not real study results.**

5. Download the real dataset per `docs/dataset_setup.md`, extract it, and save the 44.1 MB `incident_event_log.csv` at `data/raw/incident_event_log.csv`.
6. Run the real analysis:

```powershell
python scripts/run_pipeline.py
python -m streamlit run dashboard/app.py
```

Choose **UCI event log results** in the dashboard sidebar after running step 6.

## About the methodology
- We avoid event-level leakage by collapsing to one row per incident.
- The model uses only the first observed event, and the outcome is whether the final cumulative reassignment count grows afterward.
- Train/test is a chronological 80/20 split, with a dummy baseline.
- We intentionally **do not claim SLA breach prediction**: `made_sla` is subject to definition/timing ambiguity.
- Other researchers have analyzed this data; a capstone still needs proper originality, literature review, limitations, and instructor approval.

## Next steps
1. Run and validate the real UCI dataset; evaluate data quality and model performance.
2. Review scope with Professor Lytal and edit `docs/research_plan.md` accordingly.
3. Build a ServiceNow PDI lab and a *native* dashboard, separately from the Streamlit proof of concept.
4. Document results and write a full capstone research report.
5. Publish a GitHub repository using `docs/github_walkthrough.md`.

**Security:** Never commit private customer data, passwords, tokens, or sensitive student information.
