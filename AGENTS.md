# port-releasing-final

<!-- Keep this file under ~60 lines. Personal/global rules live in ~/.claude/CLAUDE.md — don't repeat them here. -->

## What it is
Port Manager: a Python desktop app (CustomTkinter) that lists network ports in use, rates how safe each is to close, and releases them. Full spec: `app_spec.txt`.

## Commands
- Install: `python -m venv venv`, then `venv\Scripts\activate`, then `pip install -r requirements.txt`
- Dev: `python main.py` (run as administrator to release system ports)
- Build: `build.bat`
- Test: `venv\Scripts\python -m pytest -q tests`
- Type-check: none set up
- Lint: none set up

## Layout
- `docs/plans/`, `docs/specs/`: plans and designs
- `docs/review/`: the reviewer's rules

## Project rules
- None yet.

## Status
- Current work / known issues: see the latest handover report.
