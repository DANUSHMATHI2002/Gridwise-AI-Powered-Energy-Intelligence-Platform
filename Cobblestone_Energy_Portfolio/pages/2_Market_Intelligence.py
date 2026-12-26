from pathlib import Path
import runpy, sys
project = Path(__file__).resolve().parents[1] / "project_b_energy_market_agent"
sys.path.insert(0, str(project))
runpy.run_path(str(project / "app.py"), run_name="__main__")
