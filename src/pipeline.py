"""Incident-level transformation and leakage-aware reassignment prediction."""
from pathlib import Path
import json
import warnings

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, classification_report, confusion_matrix, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.dummy import DummyClassifier
import joblib

CATEGORICAL = ['priority', 'impact', 'urgency', 'contact_type', 'category',
               'subcategory', 'u_symptom', 'assignment_group']
NUMERIC = ['opened_hour', 'opened_weekday', 'opened_month', 'initial_reassignment_count', 'initial_sys_mod_count']
FEATURES = CATEGORICAL + NUMERIC


def read_events(path):
    """Read published UCI event-log CSV (or the synthetic demo with same schema)."""
    df = pd.read_csv(path, low_memory=False, na_values=['?', 'NA', 'NULL', ''])
    df.columns = [str(c).strip().lower().replace(' ', '_') for c in df.columns]
    required = {'number', 'opened_at', 'sys_updated_at', 'reassignment_count'}
    absent = required - set(df.columns)
    if absent:
        raise ValueError(f'Missing required columns: {sorted(absent)}. Got {list(df.columns)}')
    for c in ['opened_at', 'sys_updated_at', 'resolved_at', 'closed_at']:
        if c in df:
            df[c] = pd.to_datetime(df[c], errors='coerce', dayfirst=True)
    for c in ['reassignment_count', 'sys_mod_count', 'reopen_count']:
        if c in df:
            df[c] = pd.to_numeric(df[c], errors='coerce')
    df = df.loc[df['number'].notna()].copy()
    if df.empty:
        raise ValueError('No incident IDs found.')
    return df


def incident_table(events):
    """Use only the first recorded event as model features; last event for future label."""
    df = events.copy()
    df['_row_order'] = np.arange(len(df))
    # Stable sort makes ties deterministic; timestamps may legitimately repeat.
    df = df.sort_values(['number', 'sys_updated_at', '_row_order'], kind='mergesort', na_position='last')
    first = df.groupby('number', sort=False, as_index=False).first()
    last = df.groupby('number', sort=False, as_index=False).last()
    # groupby.first()/last() selects first/last non-null value *per column*.
    # For the event snapshots, nth rows must be used instead to avoid mixing records.
    first = df.drop_duplicates('number', keep='first').copy().set_index('number')
    last = df.drop_duplicates('number', keep='last').copy().set_index('number')
    out = pd.DataFrame(index=first.index)
    out['number'] = first.index.astype(str)
    out['opened_at'] = first['opened_at']
    out['first_event_at'] = first['sys_updated_at']
    out['last_event_at'] = last['sys_updated_at']
    out['event_count'] = df.groupby('number').size().reindex(out.index).astype(int)
    initial = first['reassignment_count'].fillna(0).clip(lower=0)
    final = last['reassignment_count'].fillna(initial).clip(lower=0)
    out['initial_reassignment_count'] = initial
    out['final_reassignment_count'] = final
    out['future_reassignment'] = (final > initial).astype(int)
    out['initial_sys_mod_count'] = first['sys_mod_count'] if 'sys_mod_count' in first else 0
    for c in CATEGORICAL:
        out[c] = first[c].astype('string') if c in first else pd.Series('Unknown', index=out.index, dtype='string')
    out['opened_hour'] = out['opened_at'].dt.hour
    out['opened_weekday'] = out['opened_at'].dt.weekday
    out['opened_month'] = out['opened_at'].dt.month
    out['resolved_at_final'] = last['resolved_at'] if 'resolved_at' in last else pd.NaT
    out['resolution_hours'] = (out['resolved_at_final'] - out['opened_at']).dt.total_seconds() / 3600
    out.loc[out['resolution_hours'] < 0, 'resolution_hours'] = np.nan
    out['made_sla_raw_last'] = last['made_sla'].astype('string') if 'made_sla' in last else pd.Series(pd.NA, index=out.index, dtype='string')
    return out.reset_index(drop=True).sort_values(['opened_at', 'number'], kind='mergesort').reset_index(drop=True)


def build_model(train):
    preprocess = ColumnTransformer([
        ('cat', Pipeline([('impute', SimpleImputer(strategy='most_frequent')),
                          ('onehot', OneHotEncoder(handle_unknown='ignore'))]), CATEGORICAL),
        ('num', Pipeline([('impute', SimpleImputer(strategy='median'))]), NUMERIC),
    ])
    return Pipeline([('preprocess', preprocess),
                     ('classifier', LogisticRegression(max_iter=1000, class_weight='balanced', solver='liblinear'))])


def train_and_evaluate(incidents, output_dir):
    """Incident-level chronological split; never split events of one ticket between sets."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    valid = incidents.loc[incidents['opened_at'].notna()].sort_values('opened_at').copy()
    if len(valid) < 30:
        raise ValueError('At least 30 incidents with opening timestamps required.')
    n_train = int(len(valid) * 0.8)
    train = valid.iloc[:n_train].copy()
    test = valid.iloc[n_train:].copy()
    y_train = train['future_reassignment'].astype(int)
    y_test = test['future_reassignment'].astype(int)
    if y_train.nunique() < 2:
        raise ValueError('Training data has one target class. Need more or different historical examples.')
    X_train = train[FEATURES].copy()
    X_test = test[FEATURES].copy()
    for frame in [X_train, X_test]:
        for c in CATEGORICAL:
            frame[c] = frame[c].astype('object').fillna('Unknown').astype(str)
        for c in NUMERIC:
            frame[c] = pd.to_numeric(frame[c], errors='coerce')
    model = build_model(train)
    model.fit(X_train, y_train)
    prob = model.predict_proba(X_test)[:, 1]
    pred = (prob >= 0.5).astype(int)
    baseline = DummyClassifier(strategy='prior')
    baseline.fit(X_train, y_train)
    baseline_prob = baseline.predict_proba(X_test)[:, 1]
    metrics = {
        'dataset_mode': 'real_or_demo_determined_by_caller',
        'n_incidents': int(len(valid)),
        'train_incidents': int(len(train)),
        'test_incidents': int(len(test)),
        'train_positive_rate': float(y_train.mean()),
        'test_positive_rate': float(y_test.mean()),
        'train_period_start': str(train['opened_at'].min()),
        'train_period_end': str(train['opened_at'].max()),
        'test_period_start': str(test['opened_at'].min()),
        'test_period_end': str(test['opened_at'].max()),
        'average_precision': float(average_precision_score(y_test, prob)),
        'baseline_average_precision': float(average_precision_score(y_test, baseline_prob)),
        'brier_score': float(brier_score_loss(y_test, prob)),
        'confusion_matrix_at_0_5': confusion_matrix(y_test, pred).tolist(),
        'classification_report_at_0_5': classification_report(y_test, pred, output_dict=True, zero_division=0),
        'roc_auc': float(roc_auc_score(y_test, prob)) if y_test.nunique() > 1 else None,
        'baseline_roc_auc': float(roc_auc_score(y_test, baseline_prob)) if y_test.nunique() > 1 else None,
        'warning': 'Predictions are proof of concept; not deployed or validated for real operational decision-making.'
    }
    joblib.dump(model, out / 'reassignment_model.joblib')
    dashboard = valid[['number', 'opened_at', 'priority', 'category', 'assignment_group',
                       'future_reassignment', 'event_count', 'final_reassignment_count',
                       'resolution_hours', 'made_sla_raw_last']].copy()
    dashboard['data_split'] = 'train'
    dashboard.loc[test.index, 'data_split'] = 'test'
    dashboard['predicted_risk'] = np.nan
    dashboard.loc[test.index, 'predicted_risk'] = prob
    dashboard.to_csv(out / 'dashboard_incidents.csv', index=False)
    (out / 'metrics.json').write_text(json.dumps(metrics, indent=2), encoding='utf-8')
    return metrics


def run_pipeline(input_file, output_dir, mode='real'):
    events = read_events(input_file)
    incidents = incident_table(events)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    incidents.to_csv(output / 'incident_level.csv', index=False)
    metrics = train_and_evaluate(incidents, output)
    metrics['dataset_mode'] = mode
    metrics['event_records'] = int(len(events))
    (output / 'metrics.json').write_text(json.dumps(metrics, indent=2), encoding='utf-8')
    return metrics
