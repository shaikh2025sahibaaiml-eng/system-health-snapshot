
"""PySentinel - Week 3: System and Website Monitoring"""

import os
import csv
import time
import requests
from datetime import datetime

from monitor import disk_usage, folder_size, largest_files, human_size

MB = 1024 ** 2
UPTIME_FILE = "uptime.csv"


class Check:
    """Base class for all monitoring checks."""

    def __init__(self, name):
        self.name = name

    def run(self):
        raise NotImplementedError("Subclasses must implement run()")

    def result(self, status, detail):
        return {
            "name": self.name,
            "status": status,
            "detail": detail
        }


class DiskSpaceCheck(Check):
    def __init__(self, path, min_free_percent, warn_free_percent):
        super().__init__(f"DiskSpace: {path}")
        self.path = path
        self.min_free = min_free_percent
        self.warn_free = warn_free_percent

    def run(self):
        if not os.path.exists(self.path):
            return self.result("FAIL", f"path not found: {self.path}")

        total, _used, free = disk_usage(self.path)
        free_pct = free / total * 100
        detail = f"{free_pct:.1f}% free ({free:.1f} GB of {total:.1f} GB)"

        if free_pct < self.min_free:
            return self.result("FAIL", f"{detail}, below {self.min_free}%")

        if free_pct < self.warn_free:
            return self.result("WARN", f"{detail}, below {self.warn_free}%")

        return self.result("OK", detail)


class FolderSizeCheck(Check):
    def __init__(self, path, max_folder_mb, warn_percent):
        super().__init__(f"FolderSize: {path}")
        self.path = path
        self.max_mb = max_folder_mb
        self.warn_percent = warn_percent

    def run(self):
        if not os.path.isdir(self.path):
            return self.result("FAIL", f"folder not found: {self.path}")

        size = folder_size(self.path)
        size_mb = size / MB
        detail = f"{human_size(size)} (limit {self.max_mb} MB)"

        if size_mb > self.max_mb:
            return self.result("FAIL", detail)

        if size_mb > self.max_mb * self.warn_percent / 100:
            return self.result("WARN", detail)

        return self.result("OK", detail)


class LargeFileCheck(Check):
    def __init__(self, path, max_file_mb, warn_file_mb):
        super().__init__(f"LargestFile: {path}")
        self.path = path
        self.max_mb = max_file_mb
        self.warn_mb = warn_file_mb

    def run(self):
        if not os.path.isdir(self.path):
            return self.result("FAIL", f"folder not found: {self.path}")

        top = largest_files(self.path, 1)

        if not top:
            return self.result("OK", "no files found")

        size, fpath = top[0]
        size_mb = size / MB
        detail = f"{human_size(size)} - {os.path.basename(fpath)}"

        if size_mb > self.max_mb:
            return self.result("FAIL", f"{detail} (limit {self.max_mb} MB)")

        if size_mb > self.warn_mb:
            return self.result("WARN", f"{detail} (warn at {self.warn_mb} MB)")

        return self.result("OK", detail)


class WebsiteCheck(Check):
    def __init__(self, url, timeout=5, slow_response_ms=2000):
        super().__init__(f"WebsiteCheck: {url}")
        self.url = url
        self.timeout = timeout
        self.slow_response_ms = slow_response_ms

    def log_result(self, status_code, response_ms, status):
        try:
            with open(UPTIME_FILE, "a", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)

                if file.tell() == 0:
                    writer.writerow([
                        "time",
                        "url",
                        "status_code",
                        "response_ms",
                        "status"
                    ])

                writer.writerow([
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    self.url,
                    status_code if status_code is not None else "",
                    round(response_ms, 2),
                    status
                ])

        except OSError as error:
            print(f"[WARNING] Could not write uptime.csv: {error}")

    def run(self):
        start_time = time.perf_counter()
        status_code = None

        try:
            response = requests.get(self.url, timeout=self.timeout)
            status_code = response.status_code

            elapsed_ms = (time.perf_counter() - start_time) * 1000

            if not 200 <= status_code < 300:
                status = "FAIL"
                detail = f"HTTP {status_code} | {elapsed_ms:.2f} ms"

            elif elapsed_ms > self.slow_response_ms:
                status = "WARN"
                detail = (
                    f"Slow response | HTTP {status_code} | "
                    f"{elapsed_ms:.2f} ms"
                )

            else:
                status = "OK"
                detail = f"HTTP {status_code} | {elapsed_ms:.2f} ms"

        except requests.exceptions.Timeout:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            status = "FAIL"
            detail = f"Request timed out | {elapsed_ms:.2f} ms"

        except requests.exceptions.ConnectionError:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            status = "FAIL"
            detail = f"Connection error | {elapsed_ms:.2f} ms"

        except requests.exceptions.RequestException as error:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            status = "FAIL"
            detail = f"Request error: {error} | {elapsed_ms:.2f} ms"

        self.log_result(status_code, elapsed_ms, status)

        return self.result(status, detail)


def build_checks(config):
    """Create all system and website checks from config."""

    checks = [
        DiskSpaceCheck(
            config["disk_path"],
            config["min_free_percent"],
            config["warn_free_percent"]
        )
    ]

    for folder in config["folders"]:
        checks.append(
            FolderSizeCheck(
                folder,
                config["max_folder_mb"],
                config["warn_folder_percent"]
            )
        )

        checks.append(
            LargeFileCheck(
                folder,
                config["max_file_mb"],
                config["warn_file_mb"]
            )
        )

    for url in config.get("sites", []):
        checks.append(
            WebsiteCheck(
                url,
                config.get("request_timeout", 5),
                config.get("slow_response_ms", 2000)
            )
        )

    return checks
