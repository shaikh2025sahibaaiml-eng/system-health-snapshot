"""Load PySentinel settings from config.json."""

import json
import os

DEFAULTS = {
    "disk_path": ".",
    "folders": ["."],
    "min_free_percent": 20,
    "warn_free_percent": 30,
    "max_folder_mb": 500,
    "warn_folder_percent": 80,
    "max_file_mb": 200,
    "warn_file_mb": 100,
    "history_limit": 50,
}


def load_config(path="config.json"):
    """Read the JSON config; missing keys fall back to DEFAULTS."""
    config = dict(DEFAULTS)
    if not os.path.exists(path):
        print(f"(config file '{path}' not found, using defaults)")
        return config
    try:
        with open(path, encoding="utf-8") as f:
            config.update(json.load(f))
    except json.JSONDecodeError as err:
        print(f"(config file '{path}' is not valid JSON: {err}; using defaults)")
    return config
