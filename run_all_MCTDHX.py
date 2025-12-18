import subprocess
from pathlib import Path
from datetime import datetime
import sys
import time
import os

# ============================================================
# CONFIG
# ============================================================

ROOT = Path("comp_data")
LOGFILE = Path("MCTDHX_progress.log").absolute()

# ============================================================
# LOGGING
# ============================================================

def log(message):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] {message}"
    print(line, flush=True)
    with open(LOGFILE, "a") as f:
        f.write(line + "\n")

# ============================================================
# SOUND
# ============================================================

def play_finish_sound():
    """
    Make an audible notification when all simulations finish.
    """
    # Terminal bell (works almost everywhere)
    for _ in range(3):
        sys.stdout.write("\a")
        sys.stdout.flush()
        time.sleep(0.4)

    # Optional: Linux desktop sound (ignore if not available)
    try:
        subprocess.run(
            ["paplay", "/usr/share/sounds/freedesktop/stereo/complete.oga"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
    except Exception:
        pass

# ============================================================
# MAIN
# ============================================================

exec_files = sorted(ROOT.rglob("MCTDHX_gcc"))

total = len(exec_files)
failed = 0

log("=" * 70)
log(f"FOUND {total} MCTDHX SIMULATIONS")
log("=" * 70)

for i, exec_file in enumerate(exec_files, start=1):
    output_dir = exec_file.parent

    log("-" * 70)
    log(f"[{i}/{total}] STARTING MCTDHX")
    log(f"Directory : {output_dir}")
    log("-" * 70)

    start_time = datetime.now()

    try:
        process = subprocess.Popen(
            ["./MCTDHX_gcc"],
            cwd=output_dir
        )

        log(f"MCTDHX started (PID={process.pid})")

        returncode = process.wait()

        end_time = datetime.now()
        runtime = (end_time - start_time).total_seconds()

        if returncode == 0:
            log(f"FINISHED successfully in {runtime:.1f} s")
        else:
            failed += 1
            log(f"FAILED with return code {returncode}")

    except Exception as e:
        failed += 1
        log(f"EXCEPTION in {output_dir}: {e}")

    # ========================================================
    # ANALYSIS (INTENTIONALLY DISABLED FOR NOW)
    # ========================================================
    # analysis_exec = output_dir / "MCTDHX_analysis_gcc"
    # if analysis_exec.exists():
    #     log("Starting analysis...")
    #     subprocess.run(["./MCTDHX_analysis_gcc"], cwd=output_dir)

log("=" * 70)
log("ALL MCTDHX SIMULATIONS FINISHED")
log(f"Total runs  : {total}")
log(f"Failed runs : {failed}")
log("=" * 70)

play_finish_sound()

print("\nAll MCTDHX simulations finished 🚀")
print(f"Progress log written to: {LOGFILE}")
