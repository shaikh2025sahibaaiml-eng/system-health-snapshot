# PySentinel – Automated System & Website Monitoring

PySentinel is a Python-based monitoring tool developed during my remote Python internship at SkillMe. It started as a simple system health snapshot and gradually evolved into a configurable monitoring application with website uptime tracking, response-time measurement and reporting.

## Week 1 – System Health Snapshot

A beginner-friendly Python script that prints a quick health report of a computer, including disk space, folder size and largest files.

### Features
- `disk_usage(path)` – total, used and free disk space.
- `folder_size(path)` – calculates folder size recursively using `os.walk`.
- `largest_files(path, n)` – finds the largest files.
- `human_size(num_bytes)` – converts bytes into readable units.
- Timestamped system health report.
- Append-only `health_log.txt`.
- Friendly message for invalid folders.
- File count by extension.

### How to run
```bash
python monitor.py
```

---

## Week 2 – Configurable Checks with Classes

PySentinel evolved into a configurable monitoring tool using Python classes.

### Features
- Object-oriented monitoring checks.
- `DiskSpaceCheck` – monitors available disk space.
- `FolderSizeCheck` – checks folder size against configured limits.
- `LargeFileCheck` – identifies files exceeding configured limits.
- Configurable thresholds using `config.json`.
- Results displayed with `OK`, `WARN` and `FAIL` statuses.
- Run history stored in `history.json`.
- Failure summary for previous runs.

### How to run
```bash
python main.py
```

View failure summary:
```bash
python main.py --summary
```

---

## Week 3 – Website Uptime Monitoring with Requests

In Week 3, website monitoring was integrated into PySentinel using the Python `requests` library.

### Features
- Monitors multiple websites from `config.json`.
- Uses HTTP GET requests with timeout handling.
- Measures website response time in milliseconds.
- Displays `OK`, `WARN` and `FAIL` statuses.
- Handles request timeouts, connection errors and other request exceptions.
- Logs website monitoring results into `uptime.csv`.
- Records timestamps, URLs, HTTP status codes, response times and statuses.
- Generates website-wise uptime percentage reports.
- Calculates average response time for each website.
- Continues monitoring even when websites are unreachable.

### How to install dependencies
```bash
pip install -r requirements.txt
```

### How to run
Run all system and website checks:
```bash
python main.py
```

View failure summary:
```bash
python main.py --summary
```

Generate website uptime report:
```bash
python main.py --uptime-report
```

### Website Configuration

Websites are configured in `config.json` using a list of URLs.

The project includes multiple working websites and an intentionally invalid URL to test connection-error handling.

### CSV Monitoring Log

Website results are saved in `uptime.csv` with the following columns:

| Column | Description |
|---|---|
| time | Date and time of the check |
| url | Website URL |
| status_code | HTTP response status code |
| response_ms | Response time in milliseconds |
| status | OK, WARN or FAIL |

### Testing
- Successfully tested multiple websites.
- Verified HTTP success and failure responses.
- Tested an intentionally unreachable website.
- Verified CSV logging and uptime calculations.
- Tested the application with Wi-Fi disconnected.
- Confirmed that connection errors are handled without crashing the program.

---

## Project Files

| File | Purpose |
|---|---|
| `monitor.py` | Week 1 system monitoring functions |
| `checks.py` | System and website monitoring classes |
| `config.py` | Loads project configuration |
| `config.json` | Monitoring settings, thresholds and website URLs |
| `main.py` | Main application and reporting options |
| `requirements.txt` | Python dependencies |
| `history.json` | Previous monitoring results |
| `uptime.csv` | Website uptime and response-time records |
| `health_log.txt` | Week 1 system health logs |

## Technologies Used
- Python
- Object-Oriented Programming
- Requests Library
- CSV
- JSON
- OS and Shutil Modules
- Exception Handling

## Learning Outcomes

Through these weekly tasks, I practised Python fundamentals, object-oriented programming, configuration management, exception handling, HTTP requests, file handling, CSV logging and monitoring report generation.

**Project:** PySentinel – Automated System & Website Monitoring
