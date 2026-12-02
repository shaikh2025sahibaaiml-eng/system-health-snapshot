# System Health Snapshot

A beginner-friendly Python command-line tool that creates a quick snapshot of a computer's disk and folder usage.

## Features

- Displays total, used, and free disk space.
- Calculates the combined size of files in a selected folder.
- Finds up to the 5 largest files in that folder.
- Displays file sizes in readable units (B, KB, MB, GB, TB).
- Adds one timestamped summary line to `health_log.txt` each time the script runs.
- Uses only Python's standard library.

## Requirements

- Python 3
- No external packages are required.

## How to Run

1. Download or clone this repository.
2. Open a terminal in the project folder.
3. Run:

   ```bash
   python monitor.py
   ```

4. Enter a folder path when prompted, or press Enter to scan the current folder.

## Files

- `monitor.py` — main Python script.
- `health_log.txt` — created automatically when the script runs; stores one summary line per successful run.

## Python Modules Used

- `os` — folder traversal and file paths.
- `shutil` — disk usage information.
- `datetime` — report timestamps.

## Example Output

Your actual values will depend on your computer and the folder you scan.

```text
=======================================================
             SYSTEM HEALTH SNAPSHOT
=======================================================

Report time : YYYY-MM-DD HH:MM:SS
Scanned folder: <selected-folder>

--- DISK SPACE ---
Total space : <total> GB
Used space  : <used> GB
Free space  : <free> GB (<percentage>%)

--- FOLDER SIZE ---
Total size  : <folder-size>

--- TOP 5 LARGEST FILES ---
1. <size> - <file-path>

System health snapshot completed.
=======================================================
```

## Notes

- Files that cannot be accessed due to permission or operating-system errors are skipped.
- If the entered folder does not exist, the program displays a friendly message.
- `health_log.txt` is opened in append mode so previous log entries are preserved.

## Project

Week 1 milestone: **System Health Snapshot**.
