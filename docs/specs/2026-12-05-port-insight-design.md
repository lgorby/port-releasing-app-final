# Design: port insight in the side panel

Status: DRAFT for the user's approval. No code until approved. Source plan: `docs/plans/2026-12-05-port-insight-plan.md`
(reviewed and approved by the PORT REVIEWER, round 3).

## 1. What the user sees

When a port is selected, the side panel shows, in this order:

1. The port line, owner, type, maker, file (as today).
2. The risk line (Safe / Caution / Critical, from the classifier, as today).
3. The notes for that port, stacked and each shown once:
   a. the port's own note from the knowledge table (what it is, who usually uses it, what closing it does);
   b. the program note (for example svchost.exe);
   c. the owner note (device software, Windows service, or an external drive).
4. If none of a, b, c exists: "No information in the app yet."

Example, port 53 (svchost.exe). The table text is illustrative only; the real entry is written and sourced in task 1:

```
Port 53 (UDP), PID 4668
Owner: Internet Connection Sharing (ICS)
Risk: Critical: releasing may break something important

Port 53: used by Windows for DNS (name lookups).        <- a. table entry
Closing it: [text from the table, or "Not known from the app yet."]

• Don't release svchost ports to "clean up". Windows will often restart them, ...   <- b. process note
• Ports 53, 67, 68 and 137–139 are used by Windows networking and DHCP. Leave them alone.
```

Rule: the risk level comes only from the classifier. Table text never sets or changes it. If a table entry's
text would contradict the level, the text is not shown.

## 2. Data

- **Port knowledge table** (new, offline, shipped with the app): one entry per port or port range.
  Fields: `port`, `protocol`, `what_it_is`, `usual_users`, `effect_on_close` (default "Not known from the app yet."),
  `source` (URL, required), `checked` (date the URL was read, required). Text only; no risk field.
  Start with about 20 well-known ports. Each entry is filled from a URL read during task 1 and listed in that
  task's review request.
- **Program notes**: a small table keyed by file name or publisher. Makers come only from
  `src/services/device_software.py`; no second maker list.
- **Owner data**: as today (`owner_resolver.py`, `windows_files.py`).

Nothing is saved to disk. The app keeps no data between runs (project rule).

## 3. Drive note

When the owner runs from an external drive, the owner note says the drive letter and:
"Before ejecting drive E:, close programs that have files open on it."
It never says that closing a port helps an eject.

## 4. Eject spike (separate, approved, task 6 of the plan)

Ports do not explain eject failures; open files do. The spike checks whether Windows Restart Manager
(`rstrtmgr.dll`, via ctypes, no new dependency) can list programs using files on a drive, with and without
admin rights, on this PC. It produces a written result only. No UI is built in the spike.

## 5. Out of scope

- Online lookup of unknown ports (dropped; see the plan's Decisions).
- Saving any setting or history between runs.
- Releasing, killing or changing any process.
- Changing the risk levels in the classifier.

## 6. Tests

- Every table entry has a non-empty `source` and `checked` (test fails otherwise).
- Unknown port: "No information in the app yet.", no guess.
- svchost port 53: table note and process note both shown, each once, in that order; the "do not release"
  wording is unchanged.
- Critical port never shows a "safe to close" line.
- Table text that conflicts with the level is hidden.
- Entry without `effect_on_close` shows "Not known from the app yet."
- Long notes wrap and do not widen the side panel at 1280 px (the list keeps its width; the Safe column stays visible).
- Drive note: unit tests with a fake drive map; real-window check with a USB stick or SD card, or a program run
  from a folder on a drive.

## 7. Questions for the user (answer before task 1)

1. Does the note wording in section 1 read clearly for you? (It is written in plain words; tell me any term to change.)
2. Is it acceptable that the first release covers about 20 ports, and that the rest say "No information in the app yet."?
3. (Answered: the eject spike is approved; see section 4.)
