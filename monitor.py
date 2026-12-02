import os
import shutil
from datetime import datetime


def human_size(num_bytes):
    """Convert bytes into a readable size such as KB, MB, or GB."""
    size = float(num_bytes)
    units = ["B", "KB", "MB", "GB", "TB"]

    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{size:.1f} {unit}"
        size /= 1024


def disk_usage(path):
    """Return total, used, and free disk space in GB."""
    usage = shutil.disk_usage(path)
    gb = 1024 ** 3

    total_gb = usage.total / gb
    used_gb = usage.used / gb
    free_gb = usage.free / gb

    return total_gb, used_gb, free_gb


def folder_size(path):
    """Calculate the combined size of all accessible files in a folder."""
    total_bytes = 0

    for root, dirs, files in os.walk(path):
        for name in files:
            file_path = os.path.join(root, name)
            try:
                total_bytes += os.path.getsize(file_path)
            except (PermissionError, OSError):
                # Skip files that cannot be accessed.
                continue

    return total_bytes


def largest_files(path, n):
    """Return the n largest accessible files as (size, filepath) tuples."""
    file_sizes = []

    for root, dirs, files in os.walk(path):
        for name in files:
            file_path = os.path.join(root, name)
            try:
                size = os.path.getsize(file_path)
                file_sizes.append((size, file_path))
            except (PermissionError, OSError):
                # Skip files that cannot be accessed.
                continue

    file_sizes.sort(key=lambda item: item[0], reverse=True)
    return file_sizes[:n]


def main():
    print("=" * 55)
    print("             SYSTEM HEALTH SNAPSHOT")
    print("=" * 55)

    folder_input = input(
        "Enter the folder path to scan (press Enter for this folder): "
    ).strip()

    scan_path = folder_input if folder_input else os.getcwd()

    if not os.path.isdir(scan_path):
        print(f"\nSorry, the folder does not exist: {scan_path}")
        print("Please check the path and run the program again.")
        return

    scan_path = os.path.abspath(scan_path)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Disk usage is checked for the drive containing the selected folder.
    total_gb, used_gb, free_gb = disk_usage(scan_path)
    free_percent = (free_gb / total_gb * 100) if total_gb else 0

    total_folder_bytes = folder_size(scan_path)
    biggest = largest_files(scan_path, 5)

    print(f"\nReport time : {timestamp}")
    print(f"Scanned folder: {scan_path}")

    print("\n--- DISK SPACE ---")
    print(f"Total space : {total_gb:.2f} GB")
    print(f"Used space  : {used_gb:.2f} GB")
    print(f"Free space  : {free_gb:.2f} GB ({free_percent:.1f}%)")

    print("\n--- FOLDER SIZE ---")
    print(f"Total size  : {human_size(total_folder_bytes)}")

    print("\n--- TOP 5 LARGEST FILES ---")
    if biggest:
        for index, (size, filepath) in enumerate(biggest, start=1):
            print(f"{index}. {human_size(size)} - {filepath}")
    else:
        print("No accessible files were found in this folder.")

    # Append exactly one summary line per successful run.
    log_line = (
        f"{timestamp} | Free disk: {free_percent:.1f}% | "
        f"Folder size: {human_size(total_folder_bytes)}\n"
    )

    log_path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "health_log.txt")
    try:
        with open(log_path, "a", encoding="utf-8") as log_file:
            log_file.write(log_line)
        print(f"\nOne summary line was added to: {log_path}")
    except OSError as error:
        print(f"\nCould not write the log file: {error}")

    print("\nSystem health snapshot completed.")
    print("=" * 55)


if __name__ == "__main__":
    main()
