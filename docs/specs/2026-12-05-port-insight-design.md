# Design: port insight in the side panel

Status: APPROVED by the user (section 7 answers below). Task 1 may start. Source plan: `docs/plans/2026-12-05-port-insight-plan.md`
(approved by the PORT REVIEWER, round 3).

## 1. What the user sees

When a port is selected, the side panel shows, in this order:

1. The port line, owner, type, maker, file, and drive (as today; the drive letter appears only here).
2. The risk line (Safe / Caution / Critical, from the classifier, as today).
3. The notes for that port, stacked, each shown once, in this order:
   a. the port's table entry (what it is, usually used by, what closing it does);
   b. the program note (for example, svchost.exe: "do not release");
   c. the owner note (only the eject sentence for drive owners; see section 3).
4. If none of a, b, c exists: "No information in the app yet."

Example, port 53 (svchost.exe). The table text is illustrative only; the real entry is written and sourced in task 1:

```
Port 53 (UDP), PID 4668
Owner: Internet Connection Sharing (ICS)
Type: Windows service
Made by: Microsoft Corporation
File: C:\Windows\System32\svchost.exe
Risk: Critical: releasing may break something important

Port 53: used by Windows for DNS (name lookups). Windows networking and DHCP.   <- a. table entry
Usually used by: Windows (Internet Connection Sharing, DNS Client).            <- a. table entry
Closing it: Not known from the app yet.                                        <- a. table entry

• Don't release svchost ports to "clean up". Windows will often restart them,  <- b. program note
  and some of the services are needed for networking and sign-in.
```

Changes to the svchost wording (user approval needed, see section 7):
- The second bullet of the svchost note ("Ports 53, 67, 68 and 137–139 are used by Windows networking and DHCP.
  Leave them alone.") moves into the table entries for those ports. Each port shows its own line. The
  program note keeps only the "do not release" bullet.
- Result: each note is shown once, and no port repeats a sentence.

Rules:
- **Risk level**: only `classifier.py` sets it. Table text never sets or changes it.
- **Conflict check (fixed phrase list)**: a table text is hidden when the level is Caution or Critical and the text
  contains any phrase in `FORBIDDEN_FOR_CAUTION_OR_CRITICAL` = ["safe to close", "safe to release", "can be closed",
  "can be released", "ok to close", "ok to release"] (case-insensitive). Safe is the only level where that wording
  is allowed. The check is a pure function `text_conflicts(text, level)`. A hidden text is replaced by
  "Not known from the app yet."
  Test case A: a Critical port whose table entry says "Safe to close." shows "Not known from the app yet."
  Test case B: a Caution port whose table entry says "Safe to close." shows "Not known from the app yet."
  Test case C: a Safe port with the same text shows the text.
  Shipped-data test: a test runs `text_conflicts` over every entry in the real `port_knowledge.py` table, with the
  level the classifier gives that entry's port (for a port with no single level, the highest level that
  applies). It fails if any entry is hidden, so no shipped text uses a listed phrase where it would be hidden.
  The phrase list only catches exact wording; the review of each new entry (task 1) checks the meaning too.

## 2. Data

- **Port knowledge table**: `src/services/port_knowledge.py`. A list of entries (plain Python dictionaries
  or dataclasses), loaded when the module is imported, which happens once at start. No file is written.
  Fields: `port`, `protocol`, `what_it_is`, `usual_users`, `effect_on_close` (default "Not known from the app yet."),
  `source` (URL, required), `checked` (date the URL was read, required). Text only; no risk field.
  Start with about 20 well-known ports, each filled from a URL read during task 1 and listed in that task's review request.
- **Program notes**: a small table in the same module, keyed by file name or publisher. Makers come only from
  `src/services/device_software.py`; there is no second maker list.
- **Owner data**: as today (`owner_resolver.py`, `windows_files.py`).

Nothing is saved to disk. The app keeps no data between runs (project rule).

## 3. Drive note (no duplicate drive letter)

- The drive letter is shown once, by the existing owner line "Runs from drive E: (...)" (owner_detail_lines).
- The owner note for a drive owner shows only the eject sentence:
  "Before ejecting drive E:, close programs that have files open on it." The letter in this sentence is the same
  letter the owner line already shows; it is the only other place the letter appears.
- The note never says that closing a port helps an eject.

## 4. Eject spike (separate, approved, task 6 of the plan)

Ports do not explain eject failures; open files do. The spike checks whether Windows Restart Manager
(`rstrtmgr.dll`, via ctypes, no new dependency) can list programs using files on a drive, with and without admin
rights, on this PC.

- No UI is built in the spike. The spike is a script in `scratchpad` or a `tools/` file that is not run by the app.
- **Output**: a written result file, `docs/specs/2026-12-05-eject-spike-result.md`, with: the drive tested, the
  programs found, whether admin was needed, and any error text. The reviewer checks that file against the
  test drive.

## 5. Out of scope

- Online lookup of unknown ports (dropped; see the plan's Decisions).
- Saving any setting or history between runs.
- Releasing, killing or changing any process.
- Changing the risk levels in the classifier.

## 6. Tests

- Every table entry has a non-empty `source` and `checked` (test fails otherwise).
- Unknown port: "No information in the app yet.", no guess.
- svchost port 53: table entry and program note both shown, each once, in that order; the program note has only the
  "do not release" bullet; the port-53 entry carries the networking/DHCP line.
- Caution and Critical ports never show a "safe to close" line (test cases A and B above). Safe ports may (case C).
- `text_conflicts` unit tests for each phrase at Caution and Critical.
- Shipped-data test: no entry in the real table is hidden by its port's level (see section 1).
- Entry without `effect_on_close` shows "Not known from the app yet."
- Drive note: the drive letter appears once in the panel (the owner line); unit tests with a fake drive map.
- Long notes wrap and do not widen the side panel at 1280 px (the list keeps its width; the Safe column stays visible).
- Real-window checks: svchost port 53; a port with a table entry; an unknown port; a drive owner (USB stick or SD card,
  or a program run from a folder on a drive).

## 7. Questions for the user (answer before task 1)

1. Does the note wording in section 1 read clearly for you? Tell me any term to change.
2. **Approve the svchost wording change** in section 1: the networking/DHCP line moves from the process note into the
   table entries for ports 53, 67, 68 and 137–139. Yes or no?
3. Is it acceptable that the first release covers about 20 ports, and the rest say "No information in the app yet."?

## 8. User decisions (answers to section 7)

1. Note wording in section 1: approved.
2. Svchost change (networking and DHCP line moves into the entries for ports 53, 67, 68 and 137–139): approved.
3. First release size: NOT limited to about 20. The user wants more coverage, built from research and testing.
   The table is grown from (a) the ports actually open on the user's PC, found by testing, and (b) well-known ports
   checked against sources. Every entry still needs `source` and `checked`. The count is set by that research,
   not fixed in advance.

## 9. Dynamic ports (added after the PC inventory; pending reviewer and user approval)

**Range.** A dynamic (ephemeral) port is one in the Windows dynamic port range for its protocol. The bounds are
read once at start with `netsh int ipv4 show dynamicport tcp` and `... udp` (no admin rights needed). If that read
fails, the fallback is IANA 49152–65535. On the inventory PC: TCP 1024–65534, UDP 49152–65535. Because the TCP range
starts at 1024, the check is per protocol: a TCP port is dynamic only inside the TCP range, a UDP port only inside
the UDP range.

**Panel wording.** A dynamic port with no table entry shows, once, before the program and owner notes:
"This port is picked by the program when it starts, so the number can change between runs. The program note below says what it is."
It is not a table note and is not stored in the table.

**Stacking order** for a dynamic port: dynamic wording, then program note, then owner note, each once. A dynamic port
with no program or owner note shows the dynamic wording and then "No information in the app yet."

**Risk.** The level comes only from the classifier, exactly as for fixed ports. A dynamic port held by a system
process (lsass, services, svchost) still shows the "do not release" program note.

**Table rule.** Entries are exact (port, protocol) pairs only; no table entry may use a range. A test fails if any
entry's port lies inside the dynamic range for its own protocol. Example: a UDP entry for 5353 is allowed; a TCP
entry for 5353 is not, because 5353 is inside the TCP dynamic range on this PC.

**Forbidden-phrase rule.** It applies to program and owner text too, for Caution and Critical ports.

**Tests (added).**
- (a) A dynamic port with no entry shows the dynamic wording, then the program note, then the owner note, each once.
- (b) The shipped-data test still passes, and a new test fails if an entry's port is inside its own protocol's dynamic range.
- (c) The forbidden-phrase rule catches "safe to close" in program and owner text for Caution and Critical ports.
- (d) If `netsh` fails, the fallback range 49152–65535 is used.

**Research list.** Dynamic ports on this PC (for example 49664–49669, 56377–56379, 59445–59466, 63005–63018) are not
in the research list. The fixed ports to research are the ones outside the dynamic range for their protocol.
