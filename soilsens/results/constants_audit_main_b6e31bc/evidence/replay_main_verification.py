import os,sys,runpy
from pathlib import Path
root=Path('C:\\Users\\jtani\\Documents\\Codex\\2026-12-17\\c-users-jtani-gemini-antigravity-scratch\\audit_constants\\main_branch\\main_source');workspace=Path('C:\\Users\\jtani\\Documents\\Codex\\2026-12-17\\c-users-jtani-gemini-antigravity-scratch\\audit_constants\\main_branch\\isolated_workspace')
os.environ["SOIL_WS_ROOT"]=str(workspace)
os.environ["NUMBA_CACHE_DIR"]=str(workspace/"numba_cache")
sys.path.insert(0,str(root/"src"))
import forecastlib as F
F.DATA='C:\\Users\\jtani\\.codex\\worktrees\\soilsens-physics\\soil-heat-forecasting\\data\\phase3_processed_hourly'
runpy.run_path(str(root/"scripts/08_forecast_benchmark/55_forecast_verification.py"),run_name="__main__")
