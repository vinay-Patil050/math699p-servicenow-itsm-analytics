# MATH 699P - Research Proposal (Draft)

**Working title:** Predictive IT Incident Management: Early Reassignment Risk and Operational Analytics with ServiceNow-Derived Event Logs

**Motivation.** Reassignment among support groups can increase handoffs and operational burden. Incident-level analytics and early-warning models may help service desks prioritize triage. This is a research question, not a proven result.

**Research question.** Can information available at the first recorded incident event predict whether a ticket is reassigned again later? How does model quality compare with a noninformative baseline on a chronological holdout, and how can results be made intelligible in an ITSM dashboard?

**Data.** UCI Incident management process enriched event log (ID 498), generated from an anonymized ServiceNow environment; 141,712 events from 24,918 incidents, 36 source attributes, historical 2016-2017. https://doi.org/10.24432/C57S4H. The synthetic demonstration records included in this repo are not part of the UCI dataset.

**Unit of analysis.** One incident, not one audit-log event. Extract predictor values from its first recorded event. Label future_reassignment=1 only if the final reassignment_count is greater than that first observed count.

**Candidate predictors.** Initial priority, impact, urgency, category, subcategory, symptom, contact type, first support group, opening hour/month/weekday, first recorded reassignment count, and first recorded modification count. Do not include close_code, resolved_at, later group assignments, or final reassignment count in predictive features.

**Methodology.** Quality audit, event-to-incident transformation, descriptive statistics, chronological 80/20 incident-level train/test split, majority-class baseline, logistic regression, and (future extension) tree-based classifier. Metrics: average precision, ROC AUC, class-specific precision/recall, Brier score, and calibration. Results should be compared by category and priority; investigate temporal drift and data leakage.

**Dashboard.** Local Streamlit prototype using model outputs. Planned ServiceNow PDI demonstration with imported sanitized data into a custom staging table; not yet deployed.

**Limitations.** Historical nonrepresentative data, anonymized categorical identifiers, inconsistent event timing, ambiguous SLA field, lack of intervention outcomes, and potential missing event transitions. The first recorded event might not be the ticket creation event. Do not interpret predictive correlation as causality or claim improved SLA compliance without evidence.

**Optional extension only after data validation.** Explore resolution-time or SLA-risk modeling, with a defensible target definition and time-of-prediction features. The `made_sla` column should not be equated to a clean breach label without validation.

**Academic originality.** Other published and portfolio projects use this dataset. Distinguish this capstone through strict temporal assessment, assignment handoff analysis, detailed evaluation, interpretability, and the operational dashboard demonstration. Confirm final research scope with Professor Nick Lytal.

**Data reference.** Amaral, C., Fantinato, M., & Peres, S. (2018). Incident management process enriched event log [Dataset]. UCI Machine Learning Repository. DOI:10.24432/C57S4H (CC BY 4.0).
