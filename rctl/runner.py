import subprocess
import os
from rctl.config import get_robot, get_work_dir
from datetime import datetime
import json
from rctl.hashing import sha256
from pprint import pprint
import csv
from rctl.parse_xml import parse_robot_output

def run(robot_source, robot_args, run_id):
  work_dir = get_work_dir(run_id if run_id else None)
  os.makedirs(work_dir, exist_ok=True)

  result_path = os.path.join(work_dir)
  xml_path = os.path.join(result_path, "output.xml")

  robot_cmd = get_robot() + ["-d", result_path, robot_source]
  robot_cmd.extend(robot_args)

  proc = subprocess.Popen(
    robot_cmd,
    stdout=subprocess.PIPE, 
    stderr=subprocess.STDOUT, 
    text=True, bufsize=1, 
    creationflags=subprocess.CREATE_NO_WINDOW
  )

  for line in proc.stdout:
    print(line, end="")

  proc.wait()

  result = parse_robot_output(xml_path)
  result['exit_code'] = proc.returncode
  result['xml_path'] = xml_path
  result['artifacts'] = {'xml_hash': sha256(xml_path)}
  result['ended_at'] = datetime.now().isoformat()

  return result