# Port list on a Treeview: plan (for review, no code yet)

**Status (2026-12-05):** design approved by the user (commit de52ada, answers in its section 6: Up and Down only;
keep the sideways scroll; More moves out of the table). The plan may now be used.

Done:
- 1a: pure row rules and tests, `src/services/port_rows.py` and `tests/test_port_rows.py` (commit 1a4335c, APPROVED).
- 1b: Treeview beside the grid, flag off (16ea8af, APPROVED).
- 1c-1: flat view on the Treeview behind the flag, flag still False (7a271a8, APPROVED); release removes only the
  released ports (195a0df, APPROVED); order change and release rule recorded (7ed4ac2, APPROVED).
- 1c-2 APPROVED by the reviewer on 9fb0403 (includes 3bd2f07 and the theme fix). Selection, Ctrl+A, right-click
  menu, select by process, Ctrl+Shift+P, dashboard Resolve, release, force kill, star and Connections / Safe clicks
  moved to the Treeview through `_sync_selection()`. Grouped view stays on the old grid. Tests: 197 passed.
  Window checks done on screen at 1280 px (screenshots in the scratchpad, not in the repo).
  - Real list refresh target (under 0.3 s): NOT MET. The target is the user's decision; it is not changed here.
    Median of 3 full refreshes, real scanner, same run, same machine, hidden window (about 150 rows):
    | Part | Old grid (flag off) | Treeview (flag on) |
    |---|---|---|
    | Scan (first call inside refresh) | 0.51 s | 0.53 s |
    | Table refill | 2.52 s | 0.006 s |
    | Other work (second scan, filters, row data) | 0.52 s | 0.57 s |
    | Total refresh | 3.54 s | 1.11 s |
    The refresh scans the machine twice: once for the list and once for the interface dropdown
    (`_update_interface_options` calls `get_network_interfaces`, which scans again). Removing the second scan is a
    separate change to refresh code outside the table; not done, only if the user asks.
  - Not checked on screen: the Safe-to-release click on a row with a vulnerability (no row clicked had one).
    Ctrl+A and Ctrl+Shift+P: checked from the code path only, not counted on screen.
- Step 1d waits for the user's decision on the refresh target. The grouped-view and cleanup changes do not touch the refresh path.
- Widths and cut rule decision (user, 2026-12-05, assistant's recommendation): KEEP the current widths (Process 130 px,
  Owner 160 px) and the pixel-width cut with "…", instead of the plan's character rule. Accepted trade-off: on a narrow
  Owner column the "(type)" tail can be cut off.
- Refresh target decision (user, 2026-12-05): CHANGED to under 1 s (recommended by the assistant, accepted by the user). The earlier 0.3 s target was NOT MET. Measured on port-list-scan-once
  (633cb92): refresh 0.54 s = one scan 0.53 s + table refill 0.006 s. The new target is met. Step 1d may proceed once the
  reviewer approves the polish and scan branches.

HANDOVER (2026-12-05, for a new session; reviewer asked for it):
- Branch `port-list-treeview`. Last approved: 195a0df (fix) and 7ed4ac2 (docs). Nothing for 1c-2 is written yet.
- 1c-2 (next): set `USE_TREEVIEW = True`; move Ctrl+A, the right-click menu, select by process, Ctrl+Shift+P,
  select_port (dashboard Resolve), `_filter_by_process`, `_select_ports`, force kill and copy selected to the table
  through `_sync_selection()`. Named tests still to write: test_resolve_from_dashboard_selects_the_port,
  test_dashboard_risk_card_filters_table, test_row_menu_filter_by_process_filters_table,
  test_clicking_group_header_with_flag_on_selects_as_before. Window checks still to run at 1280 px: Ctrl and Shift
  clicks, arrow keys, release cancel.
- Rules: no merge; the grid keeps its old behaviour until 1d; the flag is removed in 1d; the grouped view stays on the
  old grid until 1d.
- Open items: text clipping without the "…" mark (Treeview); Owner text not re-cut on resize; the grid's sort until 1d.
- User decisions so far: arrow keys Up and Down only; the Safe column keeps the sideways scroll; More moves out of the
  table; favourites always first (both directions); plain star in the row's risk colour; Age sort longest running first.
- Verify: `venv\Scripts\python -m pytest -q -p no:cacheprovider tests` (last run: 187 passed).

Split of the table fill (agreed with the reviewer; same goal and order as above, no new steps):
- 1b: build and fill the Treeview for the flat view beside the grid, behind a module constant `USE_TREEVIEW = False`.
  With the flag off, the app looks and behaves exactly as before (screenshot and test output). Timings are measured on
  the Treeview only and labelled that way; they are not the app's speed.
- 1c: switch the flat view to the Treeview (`USE_TREEVIEW = True`). Move selection, the side panel, the Release targets,
  Ctrl+A, Ctrl+Shift+P and the scroll helper to the Treeview, through `_sync_selection()`. Before 1c, the change list
  covers each of the 107 places that read the old row widgets. The window checks in this plan are the acceptance test.
- 1d: the grouped view, then the theme, then removal of the old grid. **The `USE_TREEVIEW` flag is removed in 1d**, so
  no code path depends on it after that step.

Each step gets one reviewer round before the next.

Size: **Complex**. Design doc first: `docs/specs/2026-12-05-port-list-treeview-design.md` (DRAFT, approved by the user
before this plan is used). Branch: `port-list-treeview`, started from `port-insight` (df33801). Not merged anywhere
until the user says so.

## Why

The port list is now a hand-built grid of about 146 rows x 9 labels, each row a set of CustomTkinter widgets. Column
drags and sorts rebuild or reconfigure many widgets, and CustomTkinter has no built-in horizontal table. Tkinter's
`ttk.Treeview` is one native table: columns resize and scroll natively, rows are cheap, and the fixed-scrollbar and
private-API workarounds go away.

## What changes

- `src/views/port_list.py`: the table part only. The list is a `ttk.Treeview` (with a vertical and a horizontal
  `ttk.Scrollbar`) instead of `headers_frame` + `list_frame` + the per-cell labels. The row builders
  (`_create_row`, `_create_grouped_port_row`, `_create_group_header`) become one function that fills Treeview rows.
- Rows are Treeview items. Group headers in the grouped view are parent items; ports are their children.
- The column-drag code (`_on_divider_*`, `_apply_column_width_in_place`), the header widgets (`_create_headers`) and
  the scroll wiring (`table_area`, `table_host`, `list_scrollbar`, `scroll_row_into_view`) are removed. The Treeview
  does column resize itself.
- A new small module `src/views/port_list_style.py` holds the ttk style for light and dark mode (SSOT for colours).
- Pure helpers move to `src/services/port_rows.py` (no Tk): sort keys, risk-to-tag mapping, the row text for each
  column (including the owner text cut to width), and the grouped-view rows. This makes them testable without a screen.

## What does not change

- Services: scanner, classifier, owner resolver, port insight, port releaser, favourites, categories, device software.
- Side panel (`_build_detail_panel`, `_update_detail_panel`), CLI panel, dashboard, navbar, dialogs, themed menus.
- Behaviour and wording of release, force kill, the confirmations and the result messages.
- The `column-fix` branch is kept as a reference only (see the note at the end). Nothing from it is merged.

## Behaviour checklist (must all work after the change)

Sources: `docs/plans/2026-12-05-design-flow-plan.md` (tasks 1-7), `docs/plans/2026-12-05-phase-1-plan.md` (tasks 1-5),
`docs/plans/2026-12-05-port-insight-plan.md` (tasks 0-6), and `app_spec.txt` (port list, search and filter, release,
theme).

Table and columns
- [ ] Columns: star, Port, Type, Process, Owner, PID, Age, Connections, Safe to release?
- [ ] Header hover help text (`HEADER_HELP`) still shows.
- [ ] Column widths resize by dragging the divider (native), with a minimum width; the table scrolls sideways when
      it is wider than the pane; the vertical scroll works with the wheel and the bar.
- [ ] Sorting by each column by clicking its header; the arrow indicator shows the direction; a second click reverses.
- [ ] Empty state "No ports found"; loading and error messages (`_show_loading`, `_show_error`).
- [ ] Result line "N ports found" updates with filters.

Star favourites
- [ ] Click the star to add or remove a favourite; the favourites filter ("Favorites") works; the star state is kept
      between runs (existing favourites file).

Views
- [ ] Flat view: one row per port.
- [ ] Grouped view: one header per program with its risk colour, the owner after the program name, expand and
      collapse (click), double-click selects the group, "Expand all" / "Collapse all" button text updates.
- [ ] Switching views keeps the filters and the selection where the same ports are still shown.

Selection
- [ ] Single click selects one row (and shows it in the side panel).
- [ ] Ctrl+click toggles one row in the selection.
- [ ] Shift+click selects the range from the last selected row.
- [ ] Ctrl+A selects all visible ports, once: the app's top-window binding runs once (the Treeview class has no
      Ctrl+A binding), and the selection equals the visible ports.
- [ ] Ctrl+Shift+P selects by process (the process chooser). No Treeview binding uses it.
- [ ] Selection count shown; the selected ports list used by Release.
- [ ] Up and Down move the selection (Tk's built-in behaviour when the table has focus) and the side panel follows.
      The table gets focus after a click and after a filter change (`focus_set`), so the keys reach it.
- [ ] After a keyboard move or a menu selection, the selected row is in view (`see`).

Selection rule (design doc sections 3 and 3a): the tree uses `selectmode="extended"`, so the Treeview does Ctrl+click
and Shift+click. One function, `_sync_selection()`, updates the side panel, the count and the Release targets; it is
called from `<<TreeviewSelect>>` and after each programmatic selection. It only reads the tree, so no loops.
- [ ] Selection survives a refill (a sort, a filter change, a refresh): the same ports stay selected, found by
      (port, protocol, pid), not by item id.
- [ ] Release one selected port: afterwards the side panel shows nothing, or the correct remaining port. Never the
      released port, never another port.
- [ ] A programmatic selection (Ctrl+A, select by process, right-click menu) updates the side panel once, with the
      right port or ports.

Right-click menu
- [ ] Right-click a row: menu (themed) with the actions the code offers today (`_on_row_right_click`), including
      select by process and deselect by process; the same menu in the grouped view.

Side panel and notes
- [ ] Side panel shows the selected port's owner, maker, file, risk, process age, and the port insight notes
      (entry, program note, group note, dynamic sentence, no-information line).
- [ ] Release and More buttons work from the panel; More holds force kill.
- [ ] Click on Connections or the status cell opens the connection or vulnerability details (as today).

Release
- [ ] Release one port: inline confirm, progress, result in the list; Caution and Critical wording as today.
- [ ] Release several selected ports: one confirm listing them; each released; the "first port only" bug stays fixed.
- [ ] Force kill only from More, with its warning.
- [ ] Post-release check and the failure suggestions still appear.

Filters
- [ ] Search box: by port number and process name, live.
- [ ] Owner filter (All owners, Apps, Windows services, Device software, Runs from external drive).
- [ ] Risk filter (All risks, Safe, Caution, Critical).
- [ ] "Filters" button for protocol, interface, time, category, favourites; the More-filters button text updates.
- [ ] Clear filters resets everything.
- [ ] Dashboard cards open the list filtered by risk (`_filter_by_risk_level`).

Theme
- [ ] Light and dark: cell text, risk colours, row background, selected row highlight, headers, scrollbars and the
      Treeview's own selection colour all readable in both. The theme toggle updates the table without a restart.

## Cell colours (risk) and the row highlight, with Treeview tags

- Each row gets one tag from its risk: `safe`, `caution` or `critical`. Group header rows get a tag of their
  aggregate risk.
- `tag_configure("safe", foreground=...)` etc. set the text colour (light: `#1B5E20`, `#FF9800`, `#F44336`; dark:
  `#4CAF50`, `#FFB74D`, `#E57373`, taken from the spec's palette in one place). The Safe colours were changed on 2026-12-05, confirmed by the user in the review session on 2026-12-05 (light and dark).
- Background for group headers: a tag `group` with the current group background (`#E3F2FD` light, `#1A3A5C` dark).
- Selection highlight: the Treeview's own selection (`ttk.Style().map("Treeview", background=..., foreground=...)`),
  so it follows the theme. The old `#2196F3` row fill goes away.
- ttk theme: **`clam`** (available in this Tk 8.6 with `winnative`, `alt`, `default`, `classic`, `vista`, `xpnative`).
  `clam` lets us colour headings, scrollbars, rows and selection in both modes; `vista` ignores those colours.
  The one expected dark-mode limit: `clam`'s flat look will not match the Windows style exactly; to be confirmed in the
  dark-mode screenshot.
- Favourite star: a text column `★`/`☆` in the star column. DECIDED by the user (b, option 1): no colour of its own; it takes its row's risk colour (one tag per row in a Treeview).
- A row's text colour comes from its risk tag only; the selection colour overrides it, as Treeview does.

## Risks

1. No per-cell buttons: a Treeview cell cannot hold a button. The star is a text column; a click is read with
   `identify_column` and `identify_row` and toggles the favourite. Any other button-like cell (for example "More")
   stays out of the table; actions stay in the side panel and the right-click menu.
2. Dark theme needs ttk styling: the ttk Treeview and scrollbars do not follow CustomTkinter's theme, so the style
   module sets their colours for both modes, and the table is re-styled when the theme toggles. Check both modes.
3. Hover help on headers: the Treeview has no per-header tooltip. Use a motion binding on the heading area that
   shows the `HEADER_HELP` text in the existing tooltip.
4. Owner text cut to width: the Treeview does not cut text. Either use the column width at fill time and re-fill
   on resize (`<Configure>` of the table, debounced) or leave the text full and let it clip. The plan is re-fill on
   resize, debounced, and a test that the cut matches `owner_column_text`.
5. Safe to release column cut-off at 1280 px: the current layout cuts "Safe to release?" at the default width.
   The Treeview scrolls sideways, which is what the user accepted; keep it unless the user says otherwise.
6. Grouped view structure: parent and child items need expand state kept across refreshes (today it is kept in the
   view's state; keep the same state, read it when filling).
7. Refresh cost: full refill on each refresh with about 170 rows must stay fast (see the checks below).
8. Mouse behaviour: the Treeview's own drag and shift/ctrl selection may differ from the current custom handlers.
   The checklist above is the acceptance test for this.

## Checks

Freeze and timing (scratch scripts outside the repo, timed with `time.perf_counter`):
- Real scan, about 170 rows: refresh, sort by each column, column drag (resize). Target: each under 0.3 s; no
  exception. Compare with today's numbers (release rebuild was ~2.5 s before the fix; in-place resize is ~0.06 s).
- Synthetic list of about 1000 rows (generated ports, same fields): the same three timings. Target: each under 1 s.
  Report the measured values.

Real window at 1280 px (screenshots and measured values):
- Side panel visible; table visible with the Safe column after one sideways scroll (as accepted).
- Selection cases from the checklist, sorting, filters, a Release confirm (cancel only, do not release a real port).
- Light and dark modes: a screenshot each.
- Scrolling: wheel, bar and sideways scroll together.

Unit tests (pure parts, `tests/`):
- `port_rows`: sort key per column (numbers numeric, text case-insensitive, risk order, age order).
- risk to tag mapping, including group aggregate risk.
- row text for each column; owner text cut to a width (same rule as `owner_column_text`).
- grouped rows: group order, expand state, owner after the program name, Windows services left out of the owner
  part as today.
- filter rules (search, owner, risk, favourites) on fake ports.
- the favourite toggle state change (no Tk).
- theme style values for both modes (dict in `port_list_style.py`).
- Existing tests stay green: `venv\Scripts\python -m pytest -q -p no:cacheprovider tests` (120 today).

## Size and process

- Complex (see the top). Design doc approved by the user first; then this plan approved by the reviewer; code only
  after APPROVE. One commit per step after its review (table fill, sorting, selection, grouped view, theme, cleanup).
- Keep `column-fix` as it is. Do not merge it. When the Treeview version is approved and the checks pass, it
  replaces the column-fix work on the reference branch. The user decides on any merge.

## Open questions for the user (answer before coding; recommendation given, the user decides)

1. Arrow keys: Tk already moves the selection with Up and Down. Want anything beyond that (for example Left and Right
   for groups)? **Recommendation: no** (Up and Down built in, plus focus and side-panel sync).
2. "Safe to release?" cut off at 1280 px: keep the sideways scroll, or shrink the default widths? **Recommendation:
   keep the scroll** (already accepted; shrinking would cut the Owner text).
3. Move the "More" menu out of the table into the side panel and right-click menu? **Recommendation: yes** (a Treeview
   cell cannot hold a button).

## Step 1c plan (for review; no code until the reviewer confirms)

Status: 1a (1a4335c) and 1b (16ea8af) approved. The age sort fix is ebd4e94 (approved). The descending-order test
is 0dc1b8f. 1c waits for the user's answer on the favourite star colour.

Decided facts (checked in the code at 0dc1b8f):
- (a) DECIDED by the user: favourites always stay at the top, in both ascending and descending order (as the old
  _sort_ports docstring says). The rule is one shared function, `sort_rows()` in `src/services/port_rows.py`: favourites
  are sorted on their own and placed first, and the direction applies to the column part only. Tested in
  `tests/test_port_rows.py` (both directions, no column, age, risk) and `tests/test_port_tree.py`. The old grid
  (flag off, the grouped view) still has its previous behaviour until it is removed in 1d; its code is not changed in
  this commit.
- (b) DECIDED by the user (option 1): a plain star that takes the row's risk colour. No gold star. Reason: one tag and
  one colour per row in a Treeview. Design doc section 4 records it.

Scope: the 135 lines in 27 functions listed to the reviewer (src/views/port_list.py at 16ea8af), grouped by function.
The grouped view (_update_grouped_list, _create_grouped_port_row, _select_group) is NOT changed in 1c.

Additions the reviewer asked for:

1. Release complete. After a release, the released port's key (port, protocol, pid) is removed from the stored
   selection before the refill, and the side panel shows nothing or the correct remaining port.
   Tests (to be written in 1c):
   - test_release_removes_released_port_from_selection_before_refill
   - test_side_panel_after_release_shows_remaining_port_or_nothing

2. Grouped view. The flag changes the flat view only. In the grouped view the old grid code runs unchanged, and the
   Treeview is hidden (grid_remove) while the grouped view is shown. Clicking a group header with the flag on goes
   through the old _select_group. Guarantee: the view-mode switch decides which table is shown and which selection
   code runs; _sync_selection reads only the Treeview in the flat view and the old state in the grouped view.
   Tests (to be written in 1c):
   - test_grouped_view_with_flag_on_still_uses_the_old_grid
   - test_clicking_group_header_with_flag_on_selects_as_before

3. Callers of select_port and the filters (all found in src/app.py and src/views/port_list.py):
   - src/app.py:231, _navigate_to_resolve: called by the dashboard's "Needs a look" Resolve button (on_resolve_click,
     app.py:151) -> select_port(port, pid). Test: test_resolve_from_dashboard_selects_the_port (new).
   - src/app.py:220, show_port_list(filter_risk=...): called by the dashboard's risk cards -> _filter_by_risk_level.
     Test: test_dashboard_risk_card_filters_table (new).
   - src/views/port_list.py:2030, the row menu "Filter by '<process>'" -> _filter_by_process. Test:
     test_row_menu_filter_by_process_filters_table (new).
   No existing test covers these three callers (checked: no test file names them).

The window checks in the plan are the acceptance test, as before.

The flag (USE_TREEVIEW) is removed in 1d.

Decided change (1c order), recorded after the reviewer's review of 7a271a8:
- 1c-1 (commit 7a271a8, fix 195a0df): the flat view uses the Treeview, but the flag stays False. Reason: with the flag
  True, Ctrl+A, the right-click menu, select by process, select_port (dashboard Resolve), the row menu's filter and the
  group select would still use the old row widgets and break. The flag is switched on only in 1c-2, after all of them
  use the Treeview.
- Release in the flat Treeview view follows design section 3a: only the released ports leave the selection before the
  refill; the rest stay selected. The grid keeps its old clear-all behaviour until 1d.
- Known difference, open, to close before 1d (risk 4): the Treeview clips long text without "…", and the Owner text is
  not re-cut to the column width yet. Not blocking for 1c-1.
