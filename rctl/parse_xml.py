import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from typing import Dict, Any


def parse_robot_output(xml_path: str) -> Dict[str, Any]:
    tree = ET.parse(xml_path)
    root = tree.getroot()

    # =========================
    # SUMMARY
    # =========================
    result = extract_summary(root)

    # =========================
    # TESTS
    # =========================
    tests = []

    for test in root.findall(".//test"):
        tests.append(extract_test(test))
    
    result['tests'] = tests
    return result


# --------------------------------------------------
# SUMMARY PARSER
# --------------------------------------------------

def extract_summary(root) -> Dict[str, Any]:
    stat_node = root.find(".//statistics/total/stat")

    total_passed = int(stat_node.attrib.get("pass", 0))
    total_failed = int(stat_node.attrib.get("fail", 0))
    total_skipped = int(stat_node.attrib.get("skip", 0))

    # Suite timing
    suite_status = root.find(".//suite/status")

    started_at = suite_status.attrib.get("start")
    elapsed = float(suite_status.attrib.get("elapsed", 0))

    minutes = int(elapsed) // 60
    seconds = int(elapsed) % 60
    duration = f"{minutes}m {seconds}s"

    return {
        "passed": total_passed,
        "failed": total_failed,
        "skipped": total_skipped,
        "total": total_passed + total_failed + total_skipped,
        "duration": duration
    }


# --------------------------------------------------
# TEST PARSER
# --------------------------------------------------
def extract_logs(test_node):
    logs = {
        "info": [],
        "warn": [],
        "error": [],
        "debug": []
    }

    for msg in test_node.findall(".//msg"):
      raw_level = msg.attrib.get("level", "INFO").upper()
      message = msg.text.strip() if msg.text else ""

      # --- Normalize Robot levels ---
      if raw_level in ("FAIL", "ERROR"):
          logs["error"].append(message)

      elif raw_level in ("WARN", "WARNING"):
          logs["warn"].append(message)

      elif raw_level in ("DEBUG", "TRACE"):
          logs["debug"].append(message)

      else:
          logs["info"].append(message)

    logs["info"] = "\n".join(logs["info"])
    logs["warn"] = "\n".join(logs["warn"])
    logs["error"] = "\n".join(logs["error"])
    logs["debug"] = "\n".join(logs["debug"])

    return logs

def extract_test(test_node) -> Dict[str, Any]:
    name = test_node.attrib.get("name")

    status_node = test_node.find("status")

    status = status_node.attrib.get("status")
    start = status_node.attrib.get("start")
    elapsed = float(status_node.attrib.get("elapsed", 0))

    logs = {
        "info": "",
        "warn": "",
        "error": "",
        "debug": ""
    }

    for msg in test_node.findall(".//msg"):
        level = msg.attrib.get("level", "INFO").lower()
        message = msg.text.strip() if msg.text else ""

        logs = extract_logs(test_node)

    return {
        "name": name,
        "status": status,
        "duration": int(elapsed),
        "logs": logs
    }

if __name__ == "__main__":
    result = parse_robot_output(r"C:\Users\Kshitij\AppData\Local\Temp\pctl\12345\output.xml")
    from pprint import pprint
    pprint(result)