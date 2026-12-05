# Design plan: easier flow (mockups A and Dashboard)

Branch: `design-flow` (made from `phase-1`, which is not merged yet). Nothing is built yet.
Size: Medium (several screens, no new logic). Mockups: scratchpad `mockups.html` (design A, B, C) and `mockup-dashboard.html`.

## Decisions (defaults, tell me if you want otherwise)
- The Port List is the start screen. The Dashboard is a second tab (mockup A, Dashboard tab).
- Filters: Search, Owner and Risk stay visible; the rest go behind one "Filters" button (mockup C).
- Release: a safe port gets one inline question, then the result shows in the list (mockup B). Caution and Critical name the risk in the question. Force kill is a separate red option, shown only for Critical ports.
- Multi-select: "Release N ports" releases all selected ports after one confirm that lists them. This fixes the current bug where only the first port is released.
- One refresh control (the navbar button). F5 stays.
- Owner details go in a side panel when a row is clicked, not a right-click dialog.
- Dashboard: five number cards (each opens the Port List with that filter set), "Where the ports are used", and "Needs a look" alerts with actions.

## Tasks (each one: build, run tests, show result, then review)
1. **Start screen and navbar**: Port List opens first; one refresh control. Files: `src/app.py`, `src/components/navbar.py`.
2. **Side panel for the selected row**: owner, maker, file, risk, Release button, "More" menu (force kill). Files: `src/views/port_list.py`.
3. **Release flow**: inline confirm for one port; result in the list; Caution and Critical wording; force kill moved into "More". Files: `src/views/port_list.py`, `src/components/dialogs.py` (remove now-unused popups for this path only).
4. **Multi-select release**: one confirm listing all selected ports; release each; fix the "first port only" bug. Files: `src/views/port_list.py`.
5. **Filters panel**: visible Search, Owner, Risk; "Filters" button for the rest. Files: `src/views/port_list.py`.
6. **Dashboard**: cards that open the filtered list; "Needs a look" alerts with actions. Files: `src/views/dashboard.py`.
7. **Final check**: `venv\Scripts\python -m pytest -q tests`, `build.bat`, run the app and check each screen.

## Tests
- Unit tests for any new logic (confirm text by risk level; multi-release list; filter rule).
- Screens: checked by running the app and looking at them.

## Open questions (answer before task 1)
1. Start screen: Port List (default above) or Dashboard?
2. Multi-select: release all selected (default above) or remove that menu item?
3. Run `init` to write PRODUCT.md first? Not required to start; recommended.
