# Step 1: Download the UCI dataset

**Official dataset:** https://archive.ics.uci.edu/dataset/498/incident%2Bmanagement%2Bprocess%2Benriched%2Bevent%2Blog

**Data citation:** Amaral, C., Fantinato, M., & Peres, S. (2018). *Incident management process enriched event log* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C57S4H

**License:** CC BY 4.0. You may reuse with attribution.

## Exactly what to do on a Windows computer

1. Open the official link above in Chrome.
2. Click **Download** (the UCI page lists a roughly 2.3 MB compressed download).
3. In Downloads, open the ZIP file and select **Extract All**.
4. Inside the extracted folder, find **incident_event_log.csv** (about 44.1 MB uncompressed).
5. Copy that CSV into this project's **data/raw/** folder.
6. Confirm the file is named `incident_event_log.csv`, not `incident_event_log.csv.csv`.
7. From a terminal opened in the project folder, run `python scripts/run_pipeline.py`.

**Do not place the real CSV on GitHub by default.** GitHub should contain scripts, documentation, and a small synthetic demo; the original file is reproducibly sourced by citation. `.gitignore` excludes `data/raw/*`. Even public data might have size, licensing, or interpretation issues. This file is CC BY 4.0; preserve the citation.

## Important limitations

The 141,712 records are events, not independent tickets. They represent 24,918 incidents. They were collected in 2016-2017 and may not represent current operations. The `made_sla` field's definition and recording time require special care; the prototype **does not claim to predict SLA breaches**. The reproducible initial target is a new reassignment *after the first event recorded for a ticket*.
