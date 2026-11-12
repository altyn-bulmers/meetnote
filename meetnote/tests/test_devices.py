import json
import subprocess

import pytest

from meetnote import devices

SOURCES = [
    {"name": "alsa_input.mic", "description": "Laptop microphone", "active_port": "mic",
     "ports": [{"name": "mic", "availability": "availability unknown"}]},
    {"name": "alsa_input.jack", "description": "Headset jack", "active_port": "jack",
     "ports": [{"name": "jack", "availability": "not available"}]},
    {"name": "bluez_input.earbuds", "description": "Earbuds", "active_port": "hf",
     "ports": [{"name": "hf", "availability": "available"}]},
    {"name": "alsa_output.speaker.monitor", "description": "Monitor of Speaker", "ports": []},
]
SINKS = [
    {"name": "alsa_output.speaker", "description": "Speaker", "active_port": "spk",
     "ports": [{"name": "spk", "availability": "availability unknown"}]},
    {"name": "alsa_output.hdmi", "description": "HDMI", "active_port": "hdmi",
     "ports": [{"name": "hdmi", "availability": "not available"}]},
]


@pytest.fixture
def pactl(monkeypatch):
    """A fake pactl; returns the commands that would change the defaults."""
    answers = {("get-default-source",): "alsa_input.mic",
               ("get-default-sink",): "alsa_output.hdmi",
               ("--format=json", "list", "sources"): json.dumps(SOURCES),
               ("--format=json", "list", "sinks"): json.dumps(SINKS)}
    calls = []
    monkeypatch.setattr(devices, "_pactl", lambda *args: answers[args])
    monkeypatch.setattr(devices.subprocess, "run",
                        lambda cmd, **kw: calls.append(cmd) or subprocess.CompletedProcess(cmd, 0))
    return calls


def test_choices_skip_monitors_and_unplugged_devices_but_keep_the_default(pactl):
    c = devices.choices()
    assert [(d["description"], d["default"]) for d in c["me"]] == [
        ("Laptop microphone", True), ("Earbuds", False)]
    assert [(d["description"], d["default"]) for d in c["others"]] == [
        ("Speaker", False), ("HDMI", True)]


def test_set_default_accepts_listed_devices_only(pactl):
    devices.set_default("me", "bluez_input.earbuds")
    assert pactl == [["pactl", "set-default-source", "bluez_input.earbuds"]]
    with pytest.raises(ValueError):
        devices.set_default("me", "alsa_input.jack")
    with pytest.raises(ValueError):
        devices.set_default("others", "alsa_output.speaker.monitor")
