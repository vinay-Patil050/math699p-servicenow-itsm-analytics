"""Run from project root: python scripts/run_pipeline.py --demo"""
from pathlib import Path
import sys
import argparse
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.pipeline import run_pipeline

p = argparse.ArgumentParser()
p.add_argument('--demo', action='store_true', help='Use the synthetic example data')
p.add_argument('--input', type=Path, help='Path to downloaded UCI CSV (real mode)')
p.add_argument('--output', type=Path, help='Output directory; default outputs/demo or outputs/real')
a = p.parse_args()
if a.demo:
    input_path = ROOT / 'data/demo/demo_incident_event_log.csv'
    mode = 'demo (synthetic)'
else:
    input_path = a.input or ROOT / 'data/raw/incident_event_log.csv'
    mode = 'real UCI dataset'
if not input_path.exists():
    raise SystemExit(f'Dataset file not found: {input_path}\nDownload the UCI CSV and place it under data/raw/. Read docs/dataset_setup.md')
output = a.output or ROOT / ('outputs/demo' if a.demo else 'outputs/real')
metrics = run_pipeline(input_path, output, mode)
print('SUCCESS',mode)
print('Events:',metrics['event_records'],'Incidents:',metrics['n_incidents'])
print('Holdout AP:',round(metrics['average_precision'],3),'Baseline AP:',round(metrics['baseline_average_precision'],3))
print('Results:',output)
