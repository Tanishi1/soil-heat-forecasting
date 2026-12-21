"""Power-interruption recovery must retain consistent accepted state/row pairs."""
from pathlib import Path
import hashlib,json,sys
import numpy as np
import pandas as pd
import pytest
pytest.importorskip('msvcrt',reason='Windows research-worker lock;no cross-platform scheduler claim')
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from soilsens.scripts.drying_exposure_campaign import CASE,receipt_from_attempt

def write_attempt(directory,t,rows_t=None):
    np.savez_compressed(directory/(CASE+'_accepted_state.npz'),t_h=t,T=[25.+t],theta=[.1])
    pd.DataFrame(dict(t_h=[0.,t if rows_t is None else rows_t],T_sheath_C=[25.,25.+t])).to_csv(directory/(CASE+'_progress.csv'),index=False)
    np.savez_compressed(directory/(CASE+'_issue_state.npz'),t_h=0.,T=[25.],theta=[.1])

def test_receipt_freezes_consistent_accepted_pair(tmp_path):
    attempt=tmp_path/'attempt001';journal=tmp_path/'journal';attempt.mkdir();journal.mkdir();write_attempt(attempt,24.)
    receipt_from_attempt(attempt,journal);receipt=json.loads((journal/'latest.json').read_text());assert receipt['t_h']==24.
    for key,digest in [('state','state_sha256'),('records','records_sha256'),('issue','issue_sha256')]:
        assert hashlib.sha256((journal/receipt[key]).read_bytes()).hexdigest()==receipt[digest]
    assert not list(journal.rglob('*.tmp'))

def test_inflight_new_csv_never_replaces_last_consistent_receipt(tmp_path):
    attempt=tmp_path/'attempt001';journal=tmp_path/'journal';attempt.mkdir();journal.mkdir();write_attempt(attempt,24.)
    receipt_from_attempt(attempt,journal);previous=(journal/'latest.json').read_bytes()
    # A writer has published new rows,but the accepted-state rename is pending.
    write_attempt(attempt,24.,rows_t=48.);receipt_from_attempt(attempt,journal)
    assert (journal/'latest.json').read_bytes()==previous
    write_attempt(attempt,48.);receipt_from_attempt(attempt,journal)
    assert json.loads((journal/'latest.json').read_text())['t_h']==48.
    assert len(list(journal.glob('t_*')))==2
