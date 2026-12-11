"""PySentinel - Week 2 entry point.

Usage:
    python main.py              run all checks
    python main.py --summary    show how many times each check failed
"""

import argparse
import json
import os
from datetime import datetime

from checks import build_checks
from config import load_config

HISTORY_FILE = "history.json"
COLORS = {"OK": "\033[92m", "WARN": "\033[93m", "FAIL": "\033[91m"}
RESET = "\033[0m"


def load_history(path=HISTORY_FILE):
    if not os.path.exists(path):
        return []
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def save_history(history, limit, path=HISTORY_FILE):
    history = history[-min(limit, 50):]  # keep only the last N runs
    with open(path, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2)


def run_all(config):
    results = []
    print(f"PySentinel - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    for check in build_checks(config):
        res = check.run()
        results.append(res)
        color = COLORS.get(res["status"], "")
        print(f"{color}[{res['status']:<4}]{RESET} {res['name']}: {res['detail']}")

    history = load_history()
    history.append({"time": datetime.now().isoformat(timespec="seconds"),
                    "results": results})
    save_history(history, config["history_limit"])


def print_summary():
    history = load_history()
    if not history:
        print("No history yet. Run 'python main.py' first.")
        return
    fails = {}
    for run in history:
        for res in run["results"]:
            fails.setdefault(res["name"], 0)
            if res["status"] == "FAIL":
                fails[res["name"]] += 1
    print(f"Failure summary over the last {len(history)} run(s):\n")
    for name, count in fails.items():
        color = COLORS["FAIL"] if count else COLORS["OK"]
        print(f"  {color}{count:>3}{RESET} failure(s)  {name}")


def main():
    os.system("")  # enables ANSI colours in the Windows terminal
    parser = argparse.ArgumentParser(description="PySentinel health monitor")
    parser.add_argument("--summary", action="store_true",
                        help="show failure counts from history.json")
    parser.add_argument("--config", default="config.json",
                        help="path to the config file")
    args = parser.parse_args()

    if args.summary:
        print_summary()
    else:
        run_all(load_config(args.config))


if __name__ == "__main__":
    main()
