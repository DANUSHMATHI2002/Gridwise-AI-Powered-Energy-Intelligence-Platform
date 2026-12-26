from pathlib import Path
import runpy, sys
project = Path(__file__).resolve().parents[1] / "project_a_energy_forecasting"
sys.path.insert(0, str(project))
runpy.run_path(str(project / "dashboard.py"), run_name="__main__")
