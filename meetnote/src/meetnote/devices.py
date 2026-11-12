"""The inputs and outputs meetnote can record, read and chosen with pactl.

meetnote records the default input and the monitor of the default output, so
choosing a device makes it the system default, and WirePlumber moves both
recording streams to it (experiment 01).
"""

from __future__ import annotations

import json
import os
import subprocess

_ENV = {**os.environ, "LC_ALL": "C"}
_descriptions: dict[tuple[str, str], str] = {}
KIND = {"me": "source", "others": "sink"}


def _pactl(*args: str) -> str:
    return subprocess.run(["pactl", *args], capture_output=True, text=True,
                          timeout=3, env=_ENV).stdout.strip()


def _describe(kind: str, name: str) -> str:
    if not name:
        return ""
    if (kind, name) not in _descriptions:
        try:
            for item in json.loads(_pactl("--format=json", "list", kind) or "[]"):
                _descriptions[(kind, item["name"])] = item.get("description") or item["name"]
        except (OSError, ValueError, KeyError, subprocess.SubprocessError):
            pass
    return _descriptions.get((kind, name), name)


def default_names() -> dict[str, str]:
    """{"me": default input, "others": default output}, as human-readable names."""
    try:
        source = _pactl("get-default-source")
        sink = _pactl("get-default-sink")
    except (OSError, subprocess.SubprocessError):
        return {"me": "", "others": ""}
    return {"me": _describe("sources", source), "others": _describe("sinks", sink)}


def _usable(device: dict, default: str) -> bool:
    """False for monitors and for devices whose active port is unplugged, such as an unused HDMI output."""
    name = device.get("name", "")
    if name.endswith(".monitor") or (device.get("properties") or {}).get("device.class") == "monitor":
        return False
    if name == default:
        return True
    ports = {p.get("name"): p.get("availability") for p in device.get("ports") or []}
    return ports.get(device.get("active_port")) != "not available"


def choices() -> dict[str, list[dict]]:
    """{"me": inputs, "others": outputs}, each a list of {"name", "description", "default"}."""
    out: dict[str, list[dict]] = {}
    for src, kind in KIND.items():
        try:
            default = _pactl(f"get-default-{kind}")
            found = json.loads(_pactl("--format=json", "list", f"{kind}s") or "[]")
        except (OSError, ValueError, subprocess.SubprocessError):
            default, found = "", []
        out[src] = [{"name": d["name"], "description": d.get("description") or d["name"],
                     "default": d["name"] == default}
                    for d in found if d.get("name") and _usable(d, default)]
    return out


def set_default(src: str, name: str) -> None:
    """Make `name` the default input (src "me") or output (src "others")."""
    if not any(d["name"] == name for d in choices()[src]):
        raise ValueError(f"no such device: {name}")
    subprocess.run(["pactl", f"set-default-{KIND[src]}", name], check=True,
                   capture_output=True, text=True, timeout=3, env=_ENV)
