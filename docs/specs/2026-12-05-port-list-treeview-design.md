# Port list on a Treeview: design (Complex change, for approval)

Status: APPROVED by the user on 2026-12-05, with the recommended answers to the three questions in section 6 (Up and
Down only; keep the sideways scroll; move More out of the table). Reviewer: review-ready draft at 97c6ecb, then approved.
The plan `docs/plans/2026-12-05-port-list-treeview-plan.md` may now be used.

Size: **Complex** (replaces the main table across every feature; design doc first, plan second, review after each step).

Branch: `port-list-treeview`, from `port-insight` (df33801). `column-fix` (603b593) stays as a reference; not merged.

## 1. What the table shows

One native table (`ttk.Treeview`) in the left pane, with its own vertical and horizontal scrollbars.

Columns (same order and meaning as today):

| Column | Shows | Notes |
|---|---|---|
| ★ | favourite star | text column; click toggles |
| Port | port number | sortable |
| Type | TCP or UDP | sortable |
| Process | program name | sortable |
| Owner | app, Windows service, device software; external-drive note | text cut to width |
| PID | process id | sortable |
| Age | how long running | sortable (by seconds) |
| Connections | count | sortable; click opens details (as today) |
| Safe to release? | Safe, Caution or Critical | sortable (risk order); row text colour from the risk |

Two views, same table:
- **Flat**: one row per port.
- **Grouped**: one parent row per program (its aggregate risk colour, owner after the name); ports are its children;
  expand and collapse.

Below the table: the result line ("N ports found") and the selection count. Right: the side panel (unchanged).

## 2. Behaviour checklist

The full checklist is in the plan (sections: table, star, views, selection, right-click, side panel, release,
filters, theme). It covers everything in the design-flow, phase-1 and port-insight plans and in `app_spec.txt`.
Each item is a test in the real window before the change is called done.

## 3. Keys and selection: what Tk already does (checked in this environment, Tk 8.6)

The Treeview class has these built-in bindings (checked with `bind_class("Treeview")`):
- Up and Down: move the selection to the previous or next row (when the table has keyboard focus).
- Shift+click: selects the range from the last selected row.
- Ctrl+click: `<<ToggleSelection>>`: adds or removes one row.
- Space and Return, Left and Right, Page Up and Page Down.
- No `Control-a` binding in the Treeview class.

So the keyboard part is mostly already there. The new work is making sure the focus and the selection stay in step with
the side panel and the rest of the app.

Decisions (recommendations; see section 6):

- **Who drives selection**: the Treeview. Its extended mode does the Ctrl and Shift handling. The app does not
  re-implement it. The app reads `tree.selection()` on `<<TreeviewSelect>>` and updates the side panel, the
  selection count and the Release targets from that. The checklist tests the Treeview's behaviour (Ctrl, Shift,
  Up, Down) and the app's response to it.
- **Up and Down reaching the side panel**: the side panel follows the selection, and the selection follows Up and
  Down. So Up and Down update the side panel through `<<TreeviewSelect>>`, with no extra binding. The table must
  have keyboard focus: the app calls `tree.focus_set()` after a click on the table and after a filter change, so
  the keys still reach it. The check: Up and Down change the side panel's port.
- **Keeping the selected row in view**: Treeview's `see(item)` scrolls to a row. The app calls it after keyboard
  moves and after a selection set by a menu action.
- **Ctrl+A**: the app binds `<Control-a>` on the top window (as today). The Treeview class has no Ctrl+A binding, so
  there is no clash. The app's handler selects all visible ports with `tree.selection_set(visible_items)`. The check
  presses Ctrl+A once and confirms the selection equals the visible ports, and that the handler ran once (a counter in a
  test build).
- **Ctrl+Shift+P**: the app binds it on the top window; no Treeview binding uses it. No clash.

### 3a. Selection mode, one update path, and restoring the selection

- **Mode:** the tree is created with `selectmode="extended"`. Without it, Ctrl and Shift do not behave as in section 3.
- **One update function.** `_sync_selection()` is the only place that reads `tree.selection()` and updates the side
  panel, the selection count and the Release targets. It is called from the `<<TreeviewSelect>>` handler and directly
  after each programmatic selection (Ctrl+A, select by process, the right-click menu, restoring the selection after a
  refill). No other code updates those three things.
- **No loops.** `<<TreeviewSelect>>` fires for user clicks and also for `selection_set` and `selection_remove`.
  `_sync_selection()` only reads the tree; it never writes the selection. The only writes are the programmatic
  selection calls, which run before the sync. So the event can fire again without changing anything, and the
  result is the same. The handler is safe to run twice.
- **Restoring after a refill.** Tree item ids change on every refill, so they are never stored. Before a refill the
  app stores the selection as keys `(port, protocol, pid)`. After the refill it maps each key to the new item id,
  calls `selection_set` with those ids, and then calls `_sync_selection()`. A key with no matching row is dropped.
  The PID is part of the key because the same port and protocol can belong to two programs; the reviewer's
  "port and protocol" alone could select the wrong one. If the PID is gone, the row is not restored.
- **After a release:** the released port's key is removed from the stored selection before the refresh, so the next
  refill cannot select a process that has gone. If nothing is left selected, the side panel shows nothing. This is
  the same class of bug as the earlier "wrong row selected after a release" fix, and the checklist tests it: release
  one selected port, then the side panel shows nothing, or the correct remaining port.

## 4. Colours and theme

- **Favourite star colour (decided 2026-12-05 by the user, option 1):** a plain star. It has no colour of its own and
  takes its row's risk colour. No gold star. Reason: a Treeview gives each row one tag and so one text colour; a single
  cell cannot be coloured differently from its row.

- Risk colour: one tag per row (`safe`, `caution`, `critical`); the tag sets the text colour. Group rows have a tag for
  their aggregate risk and a background tag.
- Selection highlight: the Treeview's own selection colour, set through the ttk style map. The old `#2196F3` row fill
  goes away.
- Theme: **ttk theme `clam`**. Reason: `clam` lets us set heading, scrollbar, row and selection colours in both modes.
  The Windows theme `vista` draws headings and scrollbars itself and ignores these colours, so it is not used.
- The one thing `clam` cannot do well in dark mode: it draws a flat, non-Windows look, so the header and scrollbars
  will not match the rest of the app's Windows style exactly. Expected limit, to be confirmed in the dark-mode
  screenshot before this design is called done.
- Colours live in one place (`src/views/port_list_style.py`); the table re-styles when the theme toggles.

## 5. Risks

1. No per-cell buttons. The star becomes a text column, read with `identify_row` and `identify_column`. "More" and
   other actions stay in the side panel and the right-click menu.
2. Dark theme needs ttk styling (section 4).
3. Hover help on headers needs a motion binding on the heading area (the Treeview has no per-header tooltip).
4. Owner text does not cut itself. Re-fill the Owner text on resize (debounced) with the same rule as today
   (`owner_column_text`).
5. "Safe to release?" is cut off at 1280 px. The user accepted a sideways scroll for this.
6. Grouped view: expand state is kept by the view, so a refresh keeps it.
7. Refresh and sort time must stay low with about 170 rows and with about 1000 rows (checks in the plan).
8. The Treeview's own mouse behaviour may differ from the current custom handlers. The checklist is the acceptance test.

## 6. Open questions (answered by the user on 2026-12-05: the recommended answer in each case)

1. **Arrow keys.** Tk already moves the selection with Up and Down. Do you want anything beyond that (for example Left and
   Right to collapse and expand groups)?
   - **Recommendation: no.** Keep Tk's Up and Down, and add only the focus and side-panel sync in section 3. Left and
     Right can be added later if you ask.
2. **Safe to release? cut off at 1280 px.** Keep the sideways scroll you accepted, or shrink the default column widths
   so the column fits?
   - **Recommendation: keep the scroll.** It is already accepted, and shrinking widths would cut the Owner text.
3. **The "More" menu in the table.** Move it out of the table (into the side panel and the right-click menu), since a
   Treeview cell cannot hold a button?
   - **Recommendation: yes.** The side panel already has More, and the right-click menu gives the same actions.

## 7. Done means

- Checklist items all pass in the real window at 1280 px, in light and dark modes, with screenshots.
- Timed checks (plan section "Checks") within the targets, with the measured values reported.
- Unit tests for the pure parts pass; the existing 120 tests stay green.
- The user has tried the mouse drag, selection and keys in the real app.
