import sys
import os
import questionary
from rich import print
from rich.rule import Rule

from rctl.api import login, get_projects, start_test, stop_test
from rctl.runner import run
from rctl.metadata import collect
from rctl.hashing import sha256

def main():
  if len(sys.argv) < 3 or sys.argv[1] != "run":
    print("[red]Usage: rctl run <robot_file / folder> <robot_args>[/red]")
    sys.exit(1)

  robot_source = sys.argv[2]
  robot_args = sys.argv[3:] if len(sys.argv) > 3 else []
  robot_file = None

  if os.path.isdir(robot_source):
    robot_files = [os.path.join(robot_source, f) for f in os.listdir(robot_source) if f.endswith(".robot")]
    if len(robot_files) == 0:
      print(f"[red]No robot files found in folder '{robot_source}'[/red]")
      sys.exit(1)
    robot_file = robot_files[0]
  elif os.path.isfile(robot_source) and not robot_source.endswith(".robot"):
    print(f"[red]Error: '{robot_source}' is not a valid .robot file[/red]")
    sys.exit(1)
  else:
    robot_file = robot_source

  if not robot_file or not os.path.exists(robot_file):
    print(f"[red]Error: Robot file does not exist[/red]")
    sys.exit(1)

  print(Rule("[bold cyan]RCTL[/bold cyan]"))

  while(True):
    print("[dim]Please authenticate with your creds to continue[/dim]")

    username = questionary.text(
      "Username:",
      validate=lambda x: True if x.strip() else "Username cannot be empty"
    ).ask()

    password = questionary.password(
      "Password:",
      validate=lambda x: True if x.strip() else "Username cannot be empty"
    ).ask()

    access_token = login(username, password)
    if not access_token:
      print("[red]Authentication failed[/red]")
    else:
      break

  projects = get_projects(access_token)
  
  print("[green]Login successful![/green]")

  if not projects or len(projects) == 0:
    print("[red]Failed to fetch projects[/red]")
    sys.exit(1)
  
  project_key = questionary.select(
    "Select a project:",
    choices=[questionary.Choice(f"{p['name']} ({p['project_key']})", value=p['project_key']) for p in projects]
  ).ask()

  releases = [p["releases"] for p in projects if p['project_key'] == project_key][0]

  if not releases or len(releases) == 0:
    print("[red]No releases found for the selected project[/red]")
    sys.exit(1)

  release = questionary.select(
    "Select a release:",
    choices=[questionary.Choice(r['name'], value=r['id']) for r in releases]
  ).ask()

  run_name = questionary.text(
    "Run Name:",
    validate=lambda x: True if x and len(x.strip()) > 0 and len(x.strip()) <= 50 else "Run name length should be between 1 and 50 characters",
    validate_while_typing=False
  ).ask()

  if not run_name:
    print("[red]Run name is required[/red]")
    sys.exit(1)

  print()

  meta = collect()
  meta["user"] = username
  meta["project_key"] = project_key
  meta["run_name"] = run_name
  meta["release"] = release

  try:
    start_resp = start_test(meta, access_token)
    if not start_resp:
      print("[red]Error in Start Test: Please check if you have access to the selected project and release[/red]")
      sys.exit(1)
  except Exception as e:
    print(f"[red]Error in Start Test: {str(e)}[/red]")
    sys.exit(1)
  
  run_id = start_resp.get("run_id")
  upload_token = start_resp.get("upload_token")

  print("[dim]Running Robot...[/dim]\n")
  result = run(robot_source, robot_args, run_id)
  try:
    stop_resp = stop_test(run_id, result, upload_token, access_token)
    if not stop_resp:
      print("[red]Error in Stop Test[/red]")
      sys.exit(1)
  except Exception as e:
    print(f"[red]Error in Stop Test: {str(e)}[/red]")
    sys.exit(1)
  print("[green]Test run completed![/green]")