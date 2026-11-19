from pathlib import Path
import pandas as pd
from src.pipeline import read_events, incident_table, run_pipeline

ROOT = Path(__file__).resolve().parents[1]

def test_incident_aggregation():
    demo = read_events(ROOT/'data/demo/demo_incident_event_log.csv')
    incidents = incident_table(demo)
    assert incidents['number'].nunique() == 640
    assert len(incidents) == 640
    assert set(incidents.future_reassignment.unique()) == {0,1}
    assert incidents['opened_at'].notna().all()
    assert incidents['final_reassignment_count'].ge(incidents['initial_reassignment_count']).all()

def test_model_end_to_end(tmp_path):
    results = run_pipeline(ROOT/'data/demo/demo_incident_event_log.csv',tmp_path,mode='synthetic test')
    assert (tmp_path/'metrics.json').exists()
    assert (tmp_path/'dashboard_incidents.csv').exists()
    assert results['n_incidents']==640
    assert 0 <= results['average_precision'] <= 1
    assert results['train_incidents'] + results['test_incidents'] == 640
