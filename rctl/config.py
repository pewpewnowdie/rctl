import os
import shutil
import tempfile
import uuid
import datetime
import subprocess

def get_work_dir(run_id=None):
    if run_id is None:
        run_id = str(uuid.uuid4())
    work_dir = os.path.join(tempfile.gettempdir(), "pctl", run_id)
    os.makedirs(work_dir, exist_ok=True)
    return work_dir

def get_robot():
    robot_path = subprocess.run(["where", "robot"], capture_output=True, text=True).stdout.strip()
    for path in robot_path.splitlines():
        if "Scripts" in path and ".venv" in path.lower():
            continue
        if "AppData" in path and "Temp" in path:
            continue
        return [path]
    raise FileNotFoundError("robot not found in PATH. Please install robot framework to use rctl.")
