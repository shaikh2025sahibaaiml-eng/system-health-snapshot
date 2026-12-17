
"""PySentinel - Week 3: System Health and Website Uptime Monitor"""

import argparse
import csv
import json
import os
from datetime import datetime
from collections import defaultdict

from checks import build_checks
from config import load_config

HISTORY_FILE = "history.json"
UPTIME_FILE = "uptime.csv"

COLORS = {
    "OK": "\033[92m",
    "WARN": "\033[93m",
    "FAIL": "\033[91m"
}
RESET = "\033[0m"


def load_history(path=HISTORY_FILE):
    if not os.path.exists(path):
        return []

    try:
        with open(path, encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, OSError):
        return []


def save_history(history, limit, path=HISTORY_FILE):
    history = history[-limit:]

    with open(path, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=2)


def run_all(config):
    results = []

    print(f"PySentinel - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    for check in build_checks(config):
        res = check.run()
        results.append(res)

        color = COLORS.get(res["status"], "")
        print(
            f"{color}[{res['status']:<4}]{RESET} "
            f"{res['name']}: {res['detail']}"
        )

    history = load_history()

    history.append({
        "time": datetime.now().isoformat(timespec="seconds"),
        "results": results
    })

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


def print_uptime_report():
    if not os.path.exists(UPTIME_FILE):
        print("No uptime.csv found. Run 'python main.py' first.")
        return

    sites = defaultdict(list)

    try:
        with open(UPTIME_FILE, newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                sites[row["url"]].append(row)

    except (OSError, KeyError, csv.Error) as error:
        print(f"Could not read uptime.csv: {error}")
        return

    if not sites:
        print("No website records found.")
        return

    print("\n========== WEBSITE UPTIME REPORT ==========\n")

    for url, records in sites.items():
        total_checks = len(records)

        # OK and WARN both mean the website responded successfully.
        up_checks = sum(
            1 for row in records
            if row["status"] in ("OK", "WARN")
        )

        uptime = (up_checks / total_checks) * 100

        response_times = [
            float(row["response_ms"])
            for row in records
            if row.get("response_ms")
        ]

        if response_times:
            average_ms = sum(response_times) / len(response_times)
            average_text = f"{average_ms:.2f} ms"
        else:
            average_text = "N/A"

        print(f"Website: {url}")
        print(f"Total checks: {total_checks}")
        print(f"Successful checks: {up_checks}")
        print(f"Uptime: {uptime:.2f}%")
        print(f"Average response time: {average_text}")
        print("------------------------------------------")


def main():
    os.system("")

    parser = argparse.ArgumentParser(
        description="PySentinel health and website monitor"
    )

    parser.add_argument(
        "--summary",
        action="store_true",
        help="Show failure counts from history.json"
    )

    parser.add_argument(
        "--uptime-report",
        action="store_true",
        help="Show website uptime and average response time"
    )

    parser.add_argument(
        "--config",
        default="config.json",
        help="Path to the config file"
    )

    args = parser.parse_args()

    if args.summary:
        print_summary()

    elif args.uptime_report:
        print_uptime_report()

    else:
        config = load_config(args.config)
        run_all(config)


if __name__ == "__main__":
    main()
