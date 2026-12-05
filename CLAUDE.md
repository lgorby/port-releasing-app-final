@AGENTS.md

# Port Manager

## What it is
A Python desktop app that lists the network ports in use, shows which process holds each one, rates how safe it is
to close (Safe / Caution / Critical), and releases ports with several fallback methods. A side panel shows the
matching terminal command for each action, to teach it. Meant for public release on Windows, macOS and Linux.
Current focus: show what really holds each port (apps, Windows services, the software behind external drives) and
whether it can be safely released (see `docs/specs/2026-12-05-idea.md`).

The full spec (all features and the port classification rules) is in `app_spec.txt`: read it before feature work.

## Tech
- Python 3.10+, CustomTkinter (GUI, light/dark), psutil (ports and processes)
- No database: the app keeps no data between runs
- PyInstaller builds the standalone app (`PortManager.spec`, `build.bat`)

## Commands
- Install: `python -m venv venv`, then `venv\Scripts\activate`, then `pip install -r requirements.txt`
- Run: `python main.py` (run as administrator to release system ports)
- Build: `build.bat`
- Test: `venv\Scripts\python -m pytest -q tests`
- If a `venv\Scripts\*.exe` tool says "Unable to create process" (the venv was made in another folder):
  `venv\Scripts\python -m pip install --force-reinstall --no-deps pyinstaller pytest pip`

## Layout
- `main.py` starts the app; `src/app.py` is the main window
- `src/views/` screens, `src/components/` shared widgets (CLI panel, dialogs, navbar)
- `src/services/` the logic: scanning, classifying, releasing ports
- `src/utils/platform.py` operating-system differences

## Working with AI
- A separate review session named `PORT REVIEWER` checks each finished task. Its rules are in `docs/review/REVIEWER-PROMPT.md`.
- Do not start the next task until the verdict is APPROVE.
- On CHANGES-REQUESTED, fix every numbered point, then ask again.
