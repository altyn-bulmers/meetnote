# Status

Updated 2026-11-12.

## Done

- **M1: recorder, live transcript, notes, crash recovery.** Recording of both sides, the live offline transcript, notes and crash recovery work end to end on this laptop, tested with virtual devices.
- **M2: Claude assistant.** Merged in PR #1. The Ask panel, the pop-out Ask window, the summary at Stop and Retry when offline all work with the real Claude CLI on the Max subscription.
- **Device menus** (branch `feat/device-picker`, not merged): menus next to the Me and Others meters choose the microphone and the output, for example AirPods, by setting the system default.
- **Tests:** 53 automated tests pass (`cd meetnote && ../.venv/bin/python -m pytest`).
- **Experiments:** 01 (feasibility) and 02 (end to end) are complete; results are in FINDINGS.md.

## Next

- Altynbek's checks with real devices: headphones, Bluetooth, a real call, Wi-Fi off (docs/TESTING.md, part 3).
- M3: audio compression with Opus, search across meetings, export to Markdown and Notion, and a settings page.
- M4: macOS.

## Open questions for Altynbek

1. Which languages are the meetings in? Parakeet covers 25 European languages; Kazakh would need a second model.
2. Does "in notion" mean sending notes to a Notion page, or only Notion-like editing?

## Known limits

- When the CPU throttles or is busy, a line can take up to 5 s to appear instead of 1–2 s.
- Device following was tested with virtual devices only.
- meetnote records only the system default output. If the call app plays to another device, for example AirPods chosen in Google Meet while the default output is the laptop speakers, the other side is not recorded. Choose the call's output in the Others menu.
- Audio is stored as raw PCM, about 230 MB per hour for both sides.
