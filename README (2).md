# PySentinel – Week 1: System Health Snapshot

A beginner Python script that prints a quick health report of your computer: disk space, folder size and the largest files. It saves a one-line summary to `health_log.txt` on every run. Standard library only, nothing to install.

## Features
- `disk_usage(path)` – total / used / free space in GB (`shutil`)
- `folder_size(path)` – recursive size using `os.walk`, skips unreadable files
- `largest_files(path, n)` – top `n` files as `(size, filepath)`, largest first
- `human_size(num_bytes)` – `5242880` → `5.0 MB`
- Timestamped report + append-only `health_log.txt`
- Friendly message if the folder does not exist
- Stretch goal: file count by extension

## How to run
```bash
python monitor.py
```
Type a folder path, or press Enter to scan the current folder.

## Sample output
```
Folder to scan (press Enter for current folder):
====================================================
 PySentinel - System Health Report
 2026-12-03 09:58:33
====================================================

Disk (/home/user/Downloads)
  Total: 476.9 GB
  Used : 301.2 GB
  Free : 175.7 GB (36.8%)

Folder size: 2.4 GB

Top 5 largest files:
  1.     1.1 GB  /home/user/Downloads/ubuntu.iso
  ...
Summary appended to health_log.txt
```

## Sample `health_log.txt`
```
2026-12-03 09:58:33 | free disk: 36.8% | folder: /home/user/Downloads | size: 2.4 GB
```

---

# Week 2 – Configurable Checks with Classes

PySentinel is now a small monitoring tool. Each check is a class that returns `{"name", "status", "detail"}` with status `OK`, `WARN` or `FAIL`.

## Files
| File | Purpose |
|---|---|
| `checks.py` | `Check` base class + `DiskSpaceCheck`, `FolderSizeCheck`, `LargeFileCheck` |
| `config.json` | thresholds and folders to watch |
| `config.py` | loads the config (falls back to defaults) |
| `main.py` | builds checks from config, prints coloured results, saves history |
| `monitor.py` | Week 1 helper functions (still reused) |
| `history.json` | results of the last 50 runs (created on first run) |

## Run
```bash
python main.py            # run all checks
python main.py --summary  # failure count per check from history.json
python main.py --config other.json
```

## Config options
| Key | Meaning |
|---|---|
| `disk_path` | disk to check |
| `folders` | list of folders to scan |
| `min_free_percent` / `warn_free_percent` | FAIL / WARN below this free-disk % |
| `max_folder_mb` / `warn_folder_percent` | FAIL above limit, WARN above this % of it |
| `max_file_mb` / `warn_file_mb` | FAIL / WARN if the largest file exceeds this |
| `history_limit` | runs kept in `history.json` (default 50) |

Try an impossible value like `"min_free_percent": 101` and the disk check will show FAIL, without touching any Python code.

## Adding a new check
Write a new subclass of `Check` in `checks.py` and add one line in `build_checks()`. The main loop never changes.

## Sample output
```
[OK  ] DiskSpace: .: 36.8% free (175.7 GB of 476.9 GB)
[OK  ] FolderSize: .: 26.7 KB (limit 500 MB)
[WARN] LargestFile: .: 120.0 MB - video.mp4 (warn at 100 MB)
```
