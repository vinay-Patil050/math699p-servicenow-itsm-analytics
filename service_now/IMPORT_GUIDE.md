# ServiceNow sandbox integration - proposed next phase

This GitHub repository includes a functioning **local Streamlit dashboard**, not a live ServiceNow dashboard. That distinction matters in an academic progress report.

1. Create an account at https://developer.servicenow.com/ and request a free **Personal Developer Instance (PDI)**.
2. Navigate to the data import tools in your PDI. Menu names differ by release and role. Look for **System Import Sets > Load Data**.
3. Use a **new custom table** (e.g., `u_capstone_incident_analytics`) to import a small, sanitized sample from `outputs/demo/dashboard_incidents.csv`, instead of importing rows into the standard production-like `incident` table.
4. Define or map fields: number, opened_at, priority, category, assignment_group, future_reassignment, predicted_risk. Do NOT use the ground-truth label as if it were a live prediction.
5. In the ServiceNow analytics workspace, create a visualization for incident counts by priority, category volumes, and reassignment rates. Data visualizations and dashboards vary by release.
6. Compare native ServiceNow visuals against the local Streamlit dashboard and document differences in permissions, import behavior, data types, and time formatting.
7. Save configuration steps/screenshots to `docs/servicenow_lab_notes.md` (add it later). No API tokens, credentials, real student records, or production client records should go to GitHub.

**Status:** Not completed. A personal developer instance has not been accessed or configured by this project package.
