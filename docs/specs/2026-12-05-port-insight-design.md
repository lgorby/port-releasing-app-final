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

## 9. Dynamic ports (approved by the user)

**Range.** A dynamic (ephemeral) port is one whose number lies in the Windows dynamic port range for the protocol it
uses. The bounds are read once at start with `netsh int ipv4 show dynamicport tcp` and `... udp` (no admin rights).
Parsing: take the "Start Port" and "Number of Ports" values from each output; the end is start + count − 1. If either
line is missing, a value is not a whole number, the count is below 1, or the end is above 65535, the read fails and the
fallback range 49152–65535 is used for that protocol. Sample output used in tests (from the inventory PC): TCP start
1024, count 64511 (1024–65534); UDP start 49152, count 16384 (49152–65535). The check is per protocol.

**Table rule (replaces the earlier rule).** A table entry is keyed by an exact (port, protocol) pair. A service can
listen on a number that is also in the dynamic range, so an entry is allowed even when its number is inside the range.
Duplicate (port, protocol) pairs are not allowed. Example: a UDP entry for 5353 (mDNS text) and a TCP listener on 5353
(no entry, dynamic range) are two different cases; the TCP one shows the dynamic sentence and no table text.

**Which note shows for a port.**
1. If the (port, protocol) pair has a table entry, the entry is shown (note a).
2. Otherwise, if the port is in its protocol's dynamic range, the dynamic sentence is shown first.
3. Then the program note (b) and owner note (c), when they exist, each once.
4. If there is no table entry, no program note and no owner note, "No information in the app yet." is shown alone, whether or not the port is dynamic.
The dynamic sentence therefore appears only together with at least one program or owner note, because it refers to
"the note below".

**Panel wording.** One fixed sentence: "This port is picked by the program or the system when it starts, so the number
can change between runs. The note below says what it is." It is not a table note and is not stored in the table.

**Risk.** The level comes only from the classifier, exactly as for fixed ports. A dynamic port held by a system process
(lsass, services, svchost) still shows the "do not release" program note.

**Forbidden-phrase rule.** It applies to table, program and owner text, for Caution and Critical ports.

**Research check.** Each research entry is a (port, protocol) pair. The source must show that protocol. For example,
3389 is RDP over TCP; a source that describes only UDP for it does not support a TCP entry. Ports 500 and 4500 (IKE and
IPsec NAT-T) are checked against their own URLs before they are listed.

**Tests (replaces earlier test (b)).**
- (a) A dynamic port with no entry shows the dynamic sentence, then the program note, then the owner note, each once.
- (b) Shipped data: every entry has a unique (port, protocol) pair, and a source and checked date. A listener on TCP 5353
  with no entry shows the dynamic sentence and no table text; UDP 5353 shows its entry.
- (c) The forbidden-phrase rule catches "safe to close" in table, program and owner text for Caution and Critical ports.
- (d) netsh parsing: the sample output above gives the two ranges; output with a missing line, a non-number, a count of 0,
  or an end above 65535 gives the fallback 49152–65535 for that protocol.
- (e) A port with no table entry, no program note and no owner note shows "No information in the app yet." alone,
  including a dynamic port.

**Research list.** Dynamic ports on this PC (for example 49664–49669, 56377–56379, 59445–59466, 63005–63018) are not
researched by number. Fixed (port, protocol) pairs are researched when they are seen on this PC, whether or not the
number is in the dynamic range.

## 10. Decisions made during tasks 1-2 (recorded 2026-12-05)

Points 1 and 2: confirmed by the user in the review session on 2026-12-05, with the two answers as given ("Drop 'DHCP'"; the svchost line stays in the panel).

1. **Wording (user's answer: "Drop 'DHCP'").** The networking line no longer says DHCP. Ports 53 and 137-139 are not DHCP
   ports. The line now reads: "Ports 53, 67, 68 and 137–139 are used by Windows networking. Leave them alone."
2. **Where the line lives (user's answer: "Keep it in the panel").** This departs from section 1, which said the line
   moves into the port entries. It is kept as a group note (`PORT_GROUP_NOTES` in `port_knowledge.py`), shown after the
   program note, once per port. The per-port entries carry the facts only; they do not say DHCP.
3. **Windows only.** The group note says "used by Windows networking", so it is shown only when the program is Windows's
   own: `svchost.exe`, `System`, or an owner of kind Windows (`is_windows_program` in `port_insight.py`). A third-party
   program on port 53 gets no group note. Chosen by the PORT REVIEWER (option a), as the way to keep the wording factual.
