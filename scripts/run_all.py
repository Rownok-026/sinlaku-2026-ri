"""Run the full pipeline after the inputs are in data/ (see scripts/00_download_data.py).

    python scripts/run_all.py            # analysis + figures
    python scripts/run_all.py --no-figs  # analysis only (about 5 min on a laptop)
"""
import subprocess, sys, pathlib, time

HERE = pathlib.Path(__file__).resolve().parent
ANALYSIS = ["01_atmosphere", "02_ocean_fields", "03_ocean_along_track", "04_flux_rain",
            "05_climatology", "06_microwave_eyewall", "07_sensitivity_checks", "08_table2"]
FIGURES = ["fig01_study_area", "fig02_04_05", "fig03_microwave", "fig06_flux_rain", "fig07_climatology", "fig08_schematic"]

steps = ANALYSIS + ([] if "--no-figs" in sys.argv else FIGURES)
for s in steps:
    t0 = time.time()
    log = HERE.parent / "results" / f"log_{s}.txt"
    with open(log, "w") as fh:
        r = subprocess.run([sys.executable, str(HERE / f"{s}.py")], stdout=fh, stderr=subprocess.STDOUT)
    print(f"{s:24s} {'ok' if r.returncode == 0 else 'FAILED'}  ({time.time() - t0:.0f} s, log: {log.name})")
    if r.returncode != 0:
        sys.exit(f"stopped at {s}; see {log}")
print("All steps finished. Results in results/, figures in figures/.")
