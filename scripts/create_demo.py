"""Generate clearly synthetic incident event histories for teaching/testing only."""
from pathlib import Path
import numpy as np
import pandas as pd

rng = np.random.default_rng(699)
rows = []
base = pd.Timestamp('2026-01-02 08:00:00')
for i in range(640):
    number = f'DEMO{i+1:05d}'
    opened = base + pd.Timedelta(hours=int(i*5 + rng.integers(0,5)))
    priority = rng.choice(['1 - Critical','2 - High','3 - Moderate','4 - Low'], p=[.06,.19,.54,.21])
    category = rng.choice(['Network','Software','Hardware','Access','Database'], p=[.24,.31,.18,.20,.07])
    contact = rng.choice(['Phone','Email','Self-service'], p=[.4,.37,.23])
    group = rng.choice(['Service Desk','Network Ops','Systems Ops','App Support'])
    likelihood = 0.12 + (0.25 if category=='Network' else 0) + (0.16 if priority.startswith('1') else 0) + (0.10 if contact=='Email' else 0)
    future = rng.random() < likelihood
    n_events = int(rng.integers(2,7))
    n_reassign = int(rng.integers(1,4)) if future else 0
    resolved = opened + pd.Timedelta(hours=float(rng.uniform(2,100)))
    for e in range(n_events):
        at = opened + (resolved-opened) * (e / (n_events-1))
        rows.append({'number':number,'incident state': 'New' if e==0 else ('Resolved' if e==n_events-1 else 'In Progress'),
                     'reassignment_count': 0 if e==0 else (n_reassign if e==n_events-1 else 0),
                     'sys_mod_count': e,'made_sla': str(bool(rng.random() > 0.2)),
                     'opened_at':opened.strftime('%d/%m/%Y %H:%M'),
                     'sys_updated_at':at.strftime('%d/%m/%Y %H:%M'),
                     'resolved_at':resolved.strftime('%d/%m/%Y %H:%M') if e == n_events-1 else '?',
                     'closed_at': '?', 'priority':priority,
                     'impact': '1' if priority.startswith('1') else '2',
                     'urgency': '2', 'contact_type':contact, 'category': category,
                     'subcategory':'General', 'u_symptom':'Availability', 'assignment_group':group})
file = Path(__file__).resolve().parents[1] / 'data/demo/demo_incident_event_log.csv'
file.parent.mkdir(parents=True, exist_ok=True)
pd.DataFrame(rows).to_csv(file, index=False)
print(f'Generated {len(rows)} SYNTHETIC events for demonstration: {file}')
