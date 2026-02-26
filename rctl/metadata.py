import socket
from datetime import datetime
import subprocess
from rctl.config import get_robot, get_work_dir
import re

def collect():
    robot_version = subprocess.run(get_robot() + ["--version"], capture_output=True, text=True)
    metadata = {
        "host": socket.gethostname(),
        "start_time": datetime.now().isoformat(),
        "robot_version": robot_version.stdout.strip() if robot_version.returncode == 0 else "unknown"
    }
    return metadata

