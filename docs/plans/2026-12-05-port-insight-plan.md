# Port insight plan: say what each port belongs to and whether it is safe to close

Status: revised after PORT REVIEWER round 1 (CHANGES-REQUESTED). Not started; nothing to build until the
reviewer approves this plan. Size: Complex (per the user's rules), so a design doc comes first (see Process).

## Goal

The side panel already explains svchost.exe ports (two notes: do not release them, and which ports are
used for networking and DHCP). Extend that to every port, so the side panel says in plain words:

1. **What the port belongs to**: the program, the Windows service, the device software, or the external
   drive it runs from, and what it does.
2. **Whether it is safe to close**: the level comes from the classifier (Safe / Caution / Critical), with
   one or two lines of reason from the knowledge table.
3. **What closing it does**: the `effect_on_close` text from the table. When unknown, the panel says
   "Not known from the app yet."

Motivating case: external drives that cannot be ejected. A port does not explain this (see Eject problems).

## Eject problems (out of scope for ports)

- A port is not the usual reason a drive will not eject. The usual reason is a program with files open on
  the drive, or a program that uses the drive as its folder.
- Listing those programs is a different feature. The right tool is the Windows Restart Manager API
  (`rstrtmgr.dll`: RmStartSession, RmRegisterResources, RmGetList). Whether it needs admin rights for
  programs the user runs must be checked in a spike before it is promised.
- The drive note in task 3 says only: "Before ejecting drive E:, close programs that have files open on it."
  It never says that closing a port helps.
- Decision for the user (see Open questions): build the Restart Manager spike as a separate, later task, or
  leave eject help out of this plan.

## What exists today

- `src/services/owner_resolver.py`: owner kinds (app, Windows service, device software, Windows, unknown),
  owner details, and `owner_detail_lines` (shared by the hover text and the side panel).
- `src/services/device_software.py`: device software makers by group. The single source for makers.
- `src/utils/windows_files.py`: external drive detection (bus types USB, 1394, SD, MMC) and file details.
- `src/services/win_service_resolver.py`: maps a service host to its services.
- `src/services/classifier.py`: Safe / Caution / Critical by port number. The only source of risk level.
- `src/views/port_list.py` `_update_selected_ports_list`: the side panel text. svchost notes are a constant
  (`SVCHOST_NOTES`) added for svchost.exe.

## Design rules (SSOT and precedence)

- **Risk level**: only `classifier.py` sets it. The knowledge table holds text only, never a risk level.
  If the table text and the classifier level disagree, the level wins and the table text is not shown.
- **Makers**: only `device_software.py` names makers. Program notes reuse it; no second maker list.
- **Notes for one port stack, in this order, with no duplicates**: (1) per-port knowledge entry, (2) per-process
  note, (3) owner note (device software, Windows service, external drive). Each note is shown once, in that
  order. The fallback "No information in the app yet." is used only when none of the three exists.
  - Worked example, port 53 (svchost.exe): (1) the table entry for port 53 (what it is, Windows networking and
    DHCP, leave alone); (2) the svchost.exe process note ("Don't release svchost ports to clean up..."). Both
    show. The table entry for port 53 does not repeat the "do not release" wording.
  - The svchost constant moves into the process note, and the view loses its special case.

## Approach

1. **Port knowledge table** (offline, shipped with the app), `src/services/port_knowledge.py` or a data file
   read by it. Each entry holds: `port`, `protocol`, `what_it_is`, `usual_users`, `effect_on_close`,
   `source` (URL), `checked` (date the URL was read). Text only.
2. **Program notes**: a small table keyed by file name or publisher, reusing `device_software.py` for makers.
3. **Drive note**: when the owner runs from an external drive, the note names the drive letter and gives the
   eject wording above.
4. **Side panel**: one pure function `insight_lines(port, owner, level)` returns the text, and the panel
   shows it under the risk text.
5. **Online lookup (optional, later, off by default)**: details in the Privacy section below.

## Privacy of online lookup (only if the user turns it on)

- Service: a named public service, over HTTPS only. The name is chosen in the task, before any code.
- What is sent: the port number and protocol. Nothing else: no program name, path, owner, PID, drive,
  user name or machine name.
- Known limit, shown to the user before enabling: the service sees which port was asked about and that a
  Port Manager user asked. It does not see anything else.
- The answer is untrusted text: shown as plain text, never run, never used as a risk level.
- Off by default, and **per run only**: the switch is off at every start, the app asks again each time it is
  turned on, and nothing is written to disk. This matches the project rule that the app keeps no data between
  runs. A first-use message explains it. (Choice made in this plan. If the user wants the choice remembered
  between runs, that is an exception to the rule and needs their approval in the design doc.)
- Answers are cached in memory only (the app keeps no data between runs).

## Tasks (one reviewer round each; commit only after APPROVE)

0. **Design doc** (`docs/specs/`): the Approach, rules and privacy text above, turned into a design the
   user signs off. No code.
1. **Knowledge model and pure logic**: table format, `insight_lines()`, precedence. About 20 well-known
   ports to start, each with a `source` URL and `checked` date filled in during the task (not from memory).
   Tests: (a) every entry has a non-empty `source` and `checked` (fails otherwise); (b) an unknown port gives
   "No information in the app yet" and no guess; (c) svchost port 53 shows both its table text and the svchost
   process note, each once, in that order, with the "do not release" wording exactly as today; (d) a Critical
   port never shows a "safe to close" line; (e) text and level disagreement hides the text; (f) an entry with
   no `effect_on_close` shows "Not known from the app yet."
   The review request for this task lists every URL with the date it was read (the `checked` value).
2. **Side panel uses it**: replace the svchost constant with the precedence above. Tests: the view has no
   svchost special case. Real-window check at 1280 px with a svchost port, a port with a table entry, and an
   unknown port.
3. **Drive note**: owners on an external drive get the drive letter and the eject wording. Unit tests use a
   fake drive map. Real-window check: a USB stick or SD card, or a program run from a folder on a drive.
4. **Program notes**: a small table of common programs, reusing `device_software.py` for makers. Only for
   programs the user sees.
5. **Long-note layout test**: long notes wrap and do not widen the panel at 1280 px (check the list keeps
   its width and the Safe column stays visible).
6. **Optional online lookup**: only after the user agrees to the Privacy section.
7. **Eject spike (optional)**: check Restart Manager on this PC, with and without admin, before any build. It
   uses ctypes against `rstrtmgr.dll` (part of Windows), so it adds no new dependency.

## Open questions for the user

- Eject help: build the Restart Manager spike later (task 7), or leave eject help out of this plan?
- Online lookup: keep it off for now (plan says yes), or drop it?
- Switch memory: the plan makes the online-lookup switch per run only, so nothing is saved. Do you want it
  remembered between runs instead? That would be an exception to the no-data rule.
- Is it acceptable that some ports say "No information in the app yet" rather than guess?

## Process

- This is a Complex task under the user's rules. Task 0 is the design doc; it is written and approved before
  task 1. The plan in this file is the input to that design doc, not a replacement for it.

## Testing

- `venv\Scripts\python -m pytest -q tests` for each task. Full output in every review request.
- Real-window checks as listed per task. Never release a system process during checks; use a throwaway
  `python -m http.server` port.
