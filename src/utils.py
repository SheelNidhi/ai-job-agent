import yaml
import pathlib


def load_profile(path: str) -> dict:
    with open(path) as f:
        profile = yaml.safe_load(f)
    base = pathlib.Path(profile["resume"]["base_path"])
    profile["resume"]["text"] = base.read_text() if base.exists() else ""
    return profile
