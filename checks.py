
"""PySentinel - Week 2: Class-based health checks."""

import os

from monitor import disk_usage, folder_size, largest_files, human_size

MB = 1024 ** 2


class Check:
    """Base class for all health checks."""

    registry = {}
    check_type = None

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)

        if cls.check_type:
            Check.registry[cls.check_type] = cls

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

    @classmethod
    def from_config(cls, config):
        raise NotImplementedError


class DiskSpaceCheck(Check):
    check_type = "disk_space"

    def __init__(self, path, min_free_percent, warn_free_percent):
        super().__init__(f"DiskSpace: {path}")
        self.path = path
        self.min_free = min_free_percent
        self.warn_free = warn_free_percent

    @classmethod
    def from_config(cls, config):
        return [
            cls(
                config["disk_path"],
                config["min_free_percent"],
                config["warn_free_percent"]
            )
        ]

    def run(self):
        if not os.path.exists(self.path):
            return self.result("FAIL", f"path not found: {self.path}")

        total, _used, free = disk_usage(self.path)

        if total <= 0:
            return self.result("FAIL", "disk capacity unavailable")

        free_pct = free / total * 100
        detail = (
            f"{free_pct:.1f}% free "
            f"({free:.1f} GB of {total:.1f} GB)"
        )

        if free_pct < self.min_free:
            return self.result("FAIL", f"{detail}, below {self.min_free}%")

        if free_pct < self.warn_free:
            return self.result("WARN", f"{detail}, below {self.warn_free}%")

        return self.result("OK", detail)


class FolderSizeCheck(Check):
    check_type = "folder_size"

    def __init__(self, path, max_folder_mb, warn_percent):
        super().__init__(f"FolderSize: {path}")
        self.path = path
        self.max_mb = max_folder_mb
        self.warn_percent = warn_percent

    @classmethod
    def from_config(cls, config):
        return [
            cls(
                folder,
                config["max_folder_mb"],
                config["warn_folder_percent"]
            )
            for folder in config["folders"]
        ]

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
    check_type = "large_file"

    def __init__(self, path, max_file_mb, warn_file_mb):
        super().__init__(f"LargestFile: {path}")
        self.path = path
        self.max_mb = max_file_mb
        self.warn_mb = warn_file_mb

    @classmethod
    def from_config(cls, config):
        return [
            cls(
                folder,
                config["max_file_mb"],
                config["warn_file_mb"]
            )
            for folder in config["folders"]
        ]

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
            return self.result(
                "FAIL",
                f"{detail} (limit {self.max_mb} MB)"
            )

        if size_mb > self.warn_mb:
            return self.result(
                "WARN",
                f"{detail} (warn at {self.warn_mb} MB)"
            )

        return self.result("OK", detail)


def build_checks(config):
    """Build all registered checks automatically."""

    checks = []

    for check_class in Check.registry.values():
        checks.extend(check_class.from_config(config))

    return checks
