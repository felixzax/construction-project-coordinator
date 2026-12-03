# Optional City / County Contacts and desktop workspace — 1.13.0

## Screens and actions

- City & County permits: the optional City / County Contacts panel starts collapsed. Check its heading to expand; uncheck to collapse. New contact creates a directory person and links them to this permit. Link contact reuses an existing person and records an optional department for this permit. Edit changes shared directory name/role/company/phone/email/notes and this permit's department. Unlink removes only the association. CSV/DOCX export includes names and contact details. Setup the permit first; selecting a project/permit refreshes the panel.
- Top Jump to menu (Ctrl+K): follows the visible sidebar's saved order, excludes hidden sections, and offers named submenus for nested tabs. Choosing a nested tab also reveals its containing tab. Hidden sections remain accessible through their existing drawer.
- Below the theme control: Separate windows On/Off, default Off. With it On, Open section window moves the current live page into a nonmodal owned desktop window with minimize/maximize controls, a shared-project label and Return to fixed workspace. The fixed stack contains a placeholder with Show/Return actions. Reopening the same section raises its existing window.
- Close/Escape a section window to dock that page. Turn mode Off (or use Jump to's return-all command) to dock everything. Hide a detached section to return it to the main stack without deleting data. Close the main window to dock/close all children and perform the existing recovery snapshot flow.

## Data and decisions

No tables, columns or schema bump. Schema remains 12. Directory details use existing contacts. Per-permit contact IDs/departments use reg_permit_details.details_json agency_contacts, preserve other metadata and survive the existing backups and jurisdiction swaps. Compliance exports resolve names/phone/email rather than presenting internal contact IDs. Deleted directory contacts are skipped when displaying old links. Unfinished New/Link/Edit forms use the existing draft recovery system, with the original permit restored on resume. Existing privacy checks apply to department and directory values.

All detached sections share one Store and the main project filter. They are views of the same workspace, not independent project sessions/processes. Reparenting preserves the actual table/filter objects. No pages are duplicated, and stack positions stay fixed for existing navigation. The mode preference lives in appearance.ini; window positions and the set of open windows are not persisted. Next launch starts docked even when the mode preference is On. Contact-panel expansion is temporary and starts collapsed on launch.

No new agency requirement text was added. Contacts are entered by the office; the app does not verify agency affiliation or email.

## Tests

Six new tests cover optional contact creation/edit/collapse/unlink, privacy/invalid-ID rejection, backup/restore and jurisdiction-swap preservation, human-readable compliance exports, draft resume for the original permit, detach/raise/close/reset with widget identity and records retained, theme/refresh, shared project changes, hidden-section return, main-window close, shortcut visibility/nested tabs and mode persistence.

The packaged smoke now moves a Tasks page to a separate window and returns the same page, and checks that optional contacts start collapsed. Existing frozen runtime, catalogs, reports, arithmetic, files and recovery checks remain enabled. Windows and package results are recorded after successful runs only. PR #1 stays draft; no merge or formal GitHub Release.

Final local full suite: **420 passed in 83.63 seconds**, source smoke exit 0. The six new cases plus all 414 existing cases ran. Linux offscreen Qt/font-cache warnings were nonfatal. Windows workflow: https://github.com/felixzax/construction-project-coordinator/actions/runs/47193073411 at `e5fa847e1129319b338d4e7319d2234f6aa22ff6`.


Windows verification: **420 passed in 431.21 seconds**. [Successful workflow](https://github.com/felixzax/construction-project-coordinator/actions/runs/47193073411) at `e5fa847e1129319b338d4e7319d2234f6aa22ff6`. Extracted ZIP, isolated offscreen/native executable checks and exact downloaded artifact checks all passed. [Download 1.13.0 Windows ZIP](https://github.com/felixzax/construction-project-coordinator/actions/runs/47193073411/artifacts/15769701394); digest `sha256:7df4384415a2e1f6218db0b11b53111c8abc06067f91aecca995319937aa916c`. No merge or formal GitHub Release; PR #1 stays draft.
