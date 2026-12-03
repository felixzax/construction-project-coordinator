# Construction Project Coordinator 1.15.0

Published by **Haluvo LLC**. This is a launch candidate for local project coordination and handoffs.

A local Windows desktop workspace for construction and property development coordination, consultant disciplines, drawing registers, meetings and detailed bid estimates. Python 3.12, PySide6 and SQLite. No cloud subscription, email connection or account is required to use the app.

## Download and run

Open the [verified 1.15.0 Windows build](https://github.com/felixzax/construction-project-coordinator/actions/runs/47222628367) and download **ConstructionProjectCoordinator-1.15.0-Windows-installer** from Artifacts. Extract the ZIP, then run **ConstructionProjectCoordinator-1.15.0-Setup.exe** on Windows 10/11 x64. The installer adds Start menu, optional desktop shortcut and optional .cpcpack file association. It needs no admin account or separate Python installation. The app and installer publisher metadata is Haluvo LLC; they remain unsigned, so Windows may show an unknown-publisher prompt. Artifacts expire after 90 days. The portable Windows-review artifact is an alternative.

Back up your database and documents before upgrading. Schema 12 upgrades to **schema 13**, with five business tables and an internal project UUID. A **.before-v1.15.0.sqlite3** safety copy is created before changes; it is never overwritten on retry. Existing projects, files, hidden-section preferences and section order are preserved. The regulatory tables remain unchanged. Older executables cannot open schema 13. For rollback, close the app, retain a separate copy of the new database/documents, replace the database with the pre-upgrade copy, and use the matching older executable; schema-13-only edits are not in that old snapshot. See the migration tests and schema inventory in review/launch-candidate/.

PR #1 remains a draft for review; a downloadable review artifact is not a merged/published GitHub Release. Windows tests must pass before the review packaging job runs. Check its successful smoke/manifest verification steps and VALIDATION.md before using a build. Back up the database and the documents folder before upgrading. Older schema-11 migrations also retain their existing `.before-v1.12.0.sqlite3` safety copy. Use this version for schema-13 records.

## Financial Controls

Payment Applications tracks **Payable** and **Receivable** claims/invoices separately in each currency. Gross amount includes tax if applicable; retainage and released retainage are explicit amounts, not statutory rates. Net due = gross − withheld retainage + released retainage. Approve the application before recording payments. Partial payments are allowed, overpayment/nonfinite/negative amounts are rejected, and posted currency/direction changes are blocked. The register records amounts and dates; it never transfers money or stores bank/card details. Link a contract, actual receipt or supporting email evidence where useful. Approved unpaid due items appear on Dashboard/Timeline.

**Receipts & Parts remains the source of budget actual costs. Payment applications and cash entries do not add the same expense again.** Reconcile invoices with the appropriate receipt. Cash Flow keeps currencies and payable/receivable directions separate; no exchange rates or artificial net total is calculated.

Budget Forecasts adds a custom cost code and an estimate of **additional future cost outside existing commitments**. Forecast completion = actual receipts + remaining contract commitments + this additional uncommitted amount. Enter an explicit zero if appropriate. Until a forecast is entered, Cost Forecast says Not estimated. These are coordination estimates, not accounting statements or tax calculations.

## Contractor Assignments

Create a project assignment using a directory contact, contractor name or email. **Use contractor project number (optional)** reveals their own assigned reference; leave it off when email/contact is enough. Choosing a contact snapshots their company/name and email to preserve the assignment if the directory contact is later removed. It is not a portal login or an agency-generated identifier. Assignment Files can retain work instructions/agreements; Contracts still tracks the contract's own number and agreed scope/amount.

## Email Evidence

Create one entry per email or decision. Record sender, recipients, subject, email date, instructions, who captured it and the capture date. **More → How to capture an email** explains Windows + Shift + S, saved PNG/JPG, Outlook Save as .msg/.eml where available, and Print → Microsoft Print to PDF. Save the record, then **More → Paste screenshot** or attach original files through **Files**. Create a separate entry for a later reply when its sender/date differs; keep prior files rather than replacing originals.

**More → Create follow-up task** carries the instruction and evidence reference into a draft task. Payment applications can also link the evidence record. Export the evidence list or the detailed evidence index as CSV/DOCX; the index includes retained filenames, dates, sizes and SHA-256 checksums. Screenshots are not OCR-scanned for secrets or proof of sender identity. Redact prohibited logins/passwords/payment details before capture. Ordinary signed/stamped PDFs remain permitted. Evidence is organizational, not a certified legal chain of custody.

## Portable project handoffs

1. Choose the office's current project and use **File → Export selected project package** (Ctrl+Shift+S), or **Project Handoff → Export project package**. Enter the preparer/recipient/note. Financial sections are **off by default**. Review the record counts, every included file, notes and recipient before saving .cpcpack.
2. Share that file using USB or your organization's approved transfer method. Never share/edit a live SQLite file on a network/sync drive. Financial omission removes the structured cost tables, not prices/personal information embedded in notes, permits or files. No automatic redaction or access control is claimed; the package is not encrypted.
3. The recipient installs the same app version, uses **File → Open project package** (Ctrl+O), Open editable copy (or the optional Windows file association), and reviews the package. The app validates hashes, schema/relationships and safe attachment paths, then opens an independent working copy. It never replaces the office database. A banner identifies the working copy; edits save locally. Recent working copies lets you reopen them.
4. Export an updated .cpcpack to return edits. The received file is not rewritten automatically. **Compare package** shows current/incoming differences; cached baseline fingerprints identify potential conflicts when both sides changed. Unconfirmed baselines are labeled. There is no automatic merge or selected-row acceptance in this version: review the copy, continue from an explicitly chosen authoritative version, or make approved changes manually. Concurrent numeric record IDs can collide and require review.

Project UUIDs survive backups and identify the project across computers. Packages include only the selected project's related rows, relevant contacts and retained files, preserving project hide/order preferences. They omit other projects, unfinished drafts, sessions and recovery snapshots. They are not whole-office backups. A full internal handoff can include financial sections explicitly. Images/files retain original bytes and integrity checksums; hashes are not digital signatures and do not authenticate a preparer. The office should designate one authoritative project version and archive dated packages. All recipients can see included content; role-restricted collaboration is not provided.

Windows laptops work offline. There is no phone app, server, live email connection or cloud sync. Package limits: 2 GiB expanded, 10,000 members, 16 MiB manifest, 20,000 comparison differences. Preferences/window positions are local to a working folder. Baseline metadata is stored beside the database; keep the whole working folder or export a package when moving it. Database-only backup is still not a documents backup.

See [launch readiness and Forma-inspired priorities](review/launch-candidate/LAUNCH-READINESS.md) for implemented features, market positioning and remaining release gaps. No claim of market exclusivity, BIM/design parity, legal compliance certification or full accounting capability is made.

## Windows installer and logo

The branded **ConstructionProjectCoordinator-1.15.0-Setup.exe** installs for the current Windows user without administrator rights. It adds a Start menu entry, an optional desktop shortcut and an uninstall entry in Windows Settings. The app, executable, installer and shortcuts use the original navy/gold building-and-checkmark logo. Run Setup and follow the wizard. Close the app before upgrading. Back up your database and documents first. Uninstall removes installed program files and shortcuts while leaving project data, documents and backups in the existing local data folder.

Windows 10/11, 64-bit is required. This build is **unsigned**; logo/branding is not a verified Microsoft publisher identity. Windows may show an unknown-publisher/reputation warning. Code signing requires a publisher certificate and is not included. The portable ZIP remains available as an alternative.

Developer build: install Inno Setup 6 on Windows; run `python scripts/build_branding.py`, build the executable using the icon/version/SVG flags in `.github/workflows/windows.yml`, run `python scripts/portable_build.py stage release`, then `python scripts/windows_installer.py build`. `verify` exercises silent installation, reinstall/upgrade, Start menu/PE icon/version, isolated native/offscreen launches, uninstall and project-data preservation. CI repeats the checks against the exact downloaded installer artifact. The original logo source is `cpc/assets/cpc-logo.svg`.

## Rebates, proposals and section windows

**Rebates** in the sidebar opens the existing Rebates & Incentives workspace. Use New rebate and type any kind in Type of rebate. If hidden, **Jump to → Show Rebates** restores it without changing other hidden sections. **Proposals** is a separate section for proposal names, references, contacts, scope/response, status, submission dates, deadlines, notes and supporting Files, with CSV/DOCX exports. Detailed proposal cost breakdowns remain in Bidding; no costs automatically alter budgets. Proposal records use the existing register and file tables; no schema migration.

The workspace button below the theme button now uses the same button style and action wording. **Switch to separate windows** turns the mode on. Clicking a left-sidebar category opens or raises its own window, including clicking the currently selected category again; keyboard/sidebar navigation works too. The button then reads **Switch to fixed window**. Clicking it returns all sections to the main area, and future selections stay there. Closing an individual section returns it to the main area; selecting it again while the mode is on opens its window again. All windows share the main project selection. No additional Open section window click is required.

## Optional permit contacts and workspace windows

In **Regulatory & Permits → City & County**, select a configured permit and expand **City / County Contacts**. It starts collapsed. Use **New contact** to enter a name, optional department, phone/email and directory details, or **Link contact** to reuse someone. **Edit contact** updates shared directory details; department is specific to this permit. **Unlink selected** removes only the permit association. Export the panel as CSV/DOCX. Unfinished contact forms use Recovery & Data. Directory changes appear anywhere that contact is used.

At the top, **Jump to** or **Ctrl+K** navigates visible sections and tabs, including nested permit tabs. Hidden sections stay in Hidden sections. Below the light/dark control, click **Switch to separate windows**, then click a section on the left. Each section has one live page; it can be minimized/maximized and edited independently while the main window stays available. Every window shares the main project selection, displayed in its title. Closing a section window docks it back. Click **Switch to fixed window** to return all sections to the original fixed workspace. The Jump to reset command also turns this mode off. Hiding a detached section returns its page to the main stack without deleting data.

Only the mode preference is saved in appearance.ini. Windows reopen docked next launch; window positions are not persisted. This is an in-app desktop workspace, not multiple independent projects or app processes. Closing the main window docks/closes its section windows and uses the existing recovery snapshot flow.

## Rebates & Incentives

Select your project, then open **Rebates & Incentives** in the sidebar. If hidden, restore it from **Hidden sections**. Click **New rebate**, enter a **Rebate name**, and choose or type anything in **Type of rebate** (for example, solar, heat pump or utility equipment). Save, then use **Edit selected** to update it later. Each rebate can track its provider, estimated/approved/received amounts, status, deadlines, links, notes and supporting Files. Rebates do not automatically reduce the budget. Custom types stay with the saved record and appear in exports.

## Section color coding

Right-click a section in the sidebar or Hidden sections and choose **Section color**. Pick a preset or **Custom color…**. A narrow color marker identifies the section while keeping its text, selection and hide/restore eye readable in either theme. **No color** resets one section. **Use suggested colors for all sections** colors every category; **Clear all section colors** removes the markers.

Colors stay with each section when dragged, hidden/restored, refreshed or switched between light/dark mode. They apply across projects in this local data folder and are saved in `appearance.ini`, alongside the theme. Database-only backup/restore does not include this file; copy it too when moving appearance preferences. Colors do not change records, reports, deadlines, schema, section order or visibility.

## Regulatory & Permits (optional)

Restore **Regulatory & Permits** from **Hidden sections**, then choose a project. The category is hidden by default and supports the existing drag/reorder and hide controls. All data is local coordination, not a compliance determination; verify with the agency.

- **Project Profile:** choose one regulatory jurisdiction and Subject to CA Construction General Permit (Undecided/Yes/No/Not Applicable). No acreage classification is automatic.
- **City & County:** set up a permit, then explicitly add the appropriate standard checklist/tracker. City and County stay separate. Changing jurisdiction/use/work/family asks for confirmation and preserves user items, checks and Files. Cycles, City SUB/permit relationships, manual fees, file warnings and revision guidance are provided. All unknown applicability remains editable Verify. **Person Responsible for Seal** selects a contact, with discipline/notes; it does not store a signature or certificate.
- **Water Board:** set CGP to Yes, then record site coverage, WDID, risk assumptions and dates. Roles reuse Contacts; eAuthorization is flag/date only. Filings remain manual local records; setting Submitted records an action performed elsewhere and never contacts SMARTS.
- **R-factor:** construction start means first earth disturbance, including vertical build; end means final stabilization. Generate calendar-year windows or enter manual boundaries. Open EPA only after confirmation, enter its results exactly, and mark recalculated after changes. Copy dates uses MM/DD/YYYY. R values are summed with Decimal and half-up rounding. Blank inputs are Incomplete; location/date changes make inputs Outdated. Feb 29, >365-day windows and leap-year Dec 31 endings need manual verification; no dates are silently changed. Ambiguous Feb 29-start anniversaries require manual boundaries. Optional R×K×LS has no risk thresholds. A waiver hint is not an eligibility decision.
- **Filings:** COI Ready/Submitted requires a reason plus assigned LRP/DAR with eAuthorization Yes; DEP can prepare only. These blockers cannot be overridden. Other warnings require a typed reason to proceed and are logged. Use overall R only in a Not Ready draft Site COI. Annual periods use July 1–June 30 and September 1 due dates; marking one Submitted creates the next once, with Verify applicability.
- **Shared tracking:** roles, document requests, inspections/corrections, source references, outstanding dates and weekly-inspection coordination flags. Waiting on Agency is never overdue. Site/CGP changes do not erase historical records.
- **Reports:** per-list CSV/DOCX and the Reports tab provide complete compliance exports with sources, verified dates, raw R inputs and ambiguity flags. The printable project report includes compliance records; appropriately tagged records also appear in department exports. Legacy export layouts remain intact.

The bundled official sources are dated snapshots. The retrieved R guide is February 2024 (different example from the requested 2020 guide); COI/annual guides are April 2026. Month-only revision dates are not assigned invented days. Source conflicts, unknowns and verification limits are documented in `review/phase45/` and VALIDATION.md. The app never calls EPA/SMARTS or submits anything.

**Do not attach files containing logins, passwords or payment details; this app is not encrypted.** Ordinary signed/stamped permits/plans/PDFs are allowed. Never store portal credentials, security answers, digital signature/certificate files or eAuthorization forms/secrets. File guards cannot inspect all binary content; screen files yourself. A harmless assignment-like sentence such as “Password: do not put one in this form” is a known conservative false positive. A plain mention of “password” is allowed.

## Work Orders — job valuation and permit fee

Use **Work Orders → New** to record a construction work order. **Job valuation** and **Permit fee** appear next to each other in both the form and list, using the selected currency. Valuation is the declared/estimated construction value for that scope; the permit fee is the separate jurisdiction charge. Enter the values manually—this app does not calculate an agency fee or decide the jurisdiction's valuation rules. Blank means unknown; 0 is a confirmed zero. Both amounts use two-decimal rounding.

Work orders include a title/reference, site address, contractor/responsible contact, discipline/area, scope/notes, optional contract and permit, issue/start/deadline dates and status: Draft, Ready, Scheduled, In Progress, On Hold, Completed or Cancelled. The address defaults from the project and can be customized. Choose a valuation basis (Estimated, Declared for Permit, Contract Based or Other); this labels your entered value and does not copy or recalculate a contract amount.

Permit fee status is Unknown, Estimated, Assessed, Paid or Waived. A known fee defaults to Estimated if its status was Unknown. Paid requires a known amount; Waived records zero. Changing an already-paid fee amount or its currency returns its fee status to Assessed, so the updated amount must be confirmed again. Saving records logs valuation and fee values in project activity.

Select a related city/county permit from the same project. Its jurisdiction type/name appear in the form and are taken from that permit when saved; without a linked permit you can enter the jurisdiction manually. Related contracts must match project and currency. Deleting a linked permit/contract keeps the work order and its stored amounts/address/jurisdiction, clearing only the link. Linked permits/contracts cannot be moved to conflicting project/currency contexts without unlinking the work order first.

**Files** supports original uploads/downloads, ZIP export and the existing supported basic-file editing/conversion. **Export** provides CSV and DOCX. Project and department reports include both amounts in separate fields; they are not added into a misleading total. Active dated work orders appear on the dashboard/timeline, including when their sidebar category is hidden; Completed/Cancelled work drops out of outstanding deadlines.

**Valuation and permit-fee tracking do not automatically add budget expenses or transmit payments.** Record an actual paid fee once in Receipts & Parts (Other cost, agency as supplier) and link it to the appropriate budget/contract using the existing cost rules. Contract commitments and receipt actuals remain the budget source. Work orders retain your drag order, hiding, draft recovery and backed-up deletion features. If you saved a custom sidebar order, Work Orders appears at the end until you drag it to your preferred position.

## Approvals with item or work prices

Open **Approvals** and create a project-linked request with the item/work title, type, supplier or responsible contact, optional related contract, scope/description, price, currency, submission/deadline and notes. The price is the **cost of the item or work being approved**, not an approval/permit fee. Blank means unknown; use 0 for a confirmed zero. Prices use two-decimal rounding. Related contracts must match the project and currency.

Statuses are Draft, Pending Review, Approved, Rejected, Needs Changes and Withdrawn. Select a reviewer contact and/or enter the reviewer's name, decision date and decision notes. Decision dates default to today; approving requires a known price. Price/scope/supplier/contract-context changes on an Approved record reset it to Pending Review. Save the new information, then record the fresh approval separately. Ordinary filing-note changes preserve approval.

Use **Files** for multiple supporting quotes, specifications, approvals and other standard originals. Save a copy returns original bytes; supported basic files can be edited/converted as described below. Adding/revising or removing supporting files resets an Approved request to Pending Review. **More → Review history** shows saved price/decision snapshots and supporting-file names, with CSV/DOCX export. The history is read-only through this dialog, not a tamper-proof external audit system. Deleting a request includes its history and creates a recovery snapshot first.

Pending dated requests appear on the dashboard/timeline, including when Approvals is hidden. Approved, Rejected and Withdrawn requests are not outstanding. Project, department, CSV and DOCX reports include approval prices/statuses. Approval prices do **not** automatically add another budget cost, modify a contract, authorize payment or send a request. Track commitments in contracts/change orders and actual item costs in Receipts & Parts. All decisions are manual local coordination records.

If you previously saved a custom sidebar order, the new Approvals category appears at the end of that order. Drag it wherever you prefer.

## Parts, company-supplied items and reimbursements

Use the existing **Receipts & Parts** section rather than another category. Parts/materials, equipment and other non-labor cost categories have these fields:

- **Source:** Company Purchase, Company Stock, Contractor Purchase, Employee Purchase, Owner Supplied or Other.
- **Purchased / supplied by:** the person or company that procured the parts, separate from the supplier/stock source.
- **Payment responsibility:** Company / Direct Cost, Reimburse Purchaser or No Company Payment.
- **Reimbursement portion, status and paid date:** Not Applicable, Pending Review, Approved, Paid or Rejected, with notes. Paid requires a known amount and gets today's date if none is entered. The reimbursed portion cannot exceed a known actual cost. Clear reimbursement details before changing to a non-reimbursement payment responsibility.

Enter the part's full project cost in **actual price**, including an assigned company-stock cost when applicable. Company Stock may use the default supplier label Company stock. Mark **Include actual price in budget costs**, and choose the project budget. The source/payer/reimbursement status does not exclude the cost by itself; use the inclusion checkbox deliberately. Unknown actual costs do not contribute until entered.

**The actual part cost counts once. Reimbursement is a portion of that cost, never another expense.** For example, a $200 part with $150 reimbursed contributes $200, not $350. Partial reimbursement and marking it Paid do not change that budget amount. No currency conversion, payment transmission, bank/account data or inventory quantity accounting is provided.

Link a receipt to a contract **only if that contract's agreed price already includes those parts**; it then reduces the remaining contract commitment instead of adding the invoiced amount twice. If the contract covers labor only and parts are additional, leave Related contract blank and link the parts directly to its budget. A $1,000 labor-only contract plus $200 of additional company-stock parts projects $1,200. Labor estimates and contract breakdowns remain in the existing Bidding/Contracts areas.

The supplier estimate/actual comparison, receipt review, original attachments and CSV/DOCX/department reports remain available. Changes to an Approved receipt's cost, source, purchaser, payment responsibility or reimbursement amount require review again. Posting a reimbursement Paid status alone preserves the receipt approval. Reimbursement approval is a separate manual tracking state and is not payment authorization.

## Cleaner commands and navigation

Main record pages keep **New**, **Edit** and **Files** in one compact header. Secondary commands are under **More**; CSV/DOCX and other reports are under **Export**. Delete/discard commands are grouped in their own submenu and still require the same confirmations and recovery snapshots. Context menus, Ctrl+C/Ctrl+A and F5 remain available. Some pages have fewer primary actions because their record type does not need all three.

File, plan-revision, permit-checklist, bid-cost and contract-change dialogs also group secondary commands into More and Export menus. Original uploads/downloads, revision history, external editing and conversion options remain available. When the instructions below name an action that is not shown directly, look under More or Export. Global section controls are beside the project selector; repeated toolbars and bottom rows of action buttons have been removed.

## Dark mode and appearance

The app starts in **Dark mode** unless you previously selected Light. The button next to the project selector says **Switch to Light mode** while dark is active, and **Switch to Dark mode** while light is active. Click it to change themes, or use **View → Appearance → Dark / Light**. The choice applies immediately to dashboards, tables, forms, menus, supporting-file dialogs and the text/spreadsheet editor. Overdue, approval, warning and budget alerts use colors chosen for the active theme.

The setting is remembered in `appearance.ini` beside the database, separately for each local data folder. It does not change project records or the database schema. Database-only backup/restore does not include this small appearance preference file. Printed and exported reports retain their normal document appearance; Windows-owned native dialogs and window decorations may follow Windows appearance settings.

## Fix for the Shiboken startup error

If an older folder build reports `shiboken6\libshiboken does not exist`, use the new standalone 1.12.1 review build above. The published 1.5.0 archive contains `_internal/shiboken6`, but the error occurs if that package folder is missing from the extracted copy. Do not create an empty libshiboken folder or install Python to work around it. The standalone build bundles its Qt/Shiboken runtime and extracts it automatically to a temporary directory when it starts.

Close the old app, extract the new ZIP into a fresh folder and launch the new executable. Project data stays in the same local data directory. Version 1.12.1 uses schema 12 for regulatory coordination and retains work orders, job valuations and permit fees. Older databases get a pre-upgrade safety copy. All project features remain available.

If a runtime cannot load, the app gives a clear pre-Qt startup message and records `startup-error.txt` under `%LOCALAPPDATA%/Construction Project Coordinator/`. It does not alter project records in that failure path.

## Upgrade from 1.0.0 through 1.11.0

1. In the old app, use Backup & Restore to back up your database. Also copy its adjacent `documents` folder to your backup location. Close all old app instances.
2. Extract the new build into a new application folder. Keep the old executable until you verify the upgrade.
3. Launch version 1.12.1 from the same Windows account. It uses the same Local AppData location, preserves existing projects, contacts, tasks and approved document revisions, and adds the new tables and fields automatically. It creates a `.before-v1.12.0.sqlite3` safety copy before upgrading a v1–v11 database.
4. Existing work is not replaced with demonstration data. New sections begin empty for existing users. Fresh workspaces may load fictional examples at the welcome prompt.

The upgrade is one way: the new schema is version 12. To roll back, close the new app and restore the matching pre-upgrade database before running an older app. Do not open the upgraded database with the old app. Version 1.12.1 can restore v1–v12 backups; older backups are upgraded in a temporary copy before replacing live records.

## Project-specific scope and a simpler workspace

Start in **Projects → Project setup**, or choose a project from the workspace dropdown and open **Project Profile**. Record residential, commercial, mixed or other use; project type; occupancy, parcel, jurisdiction, zoning, construction type, stories, units and floor area. Kitchen, bathrooms, occupied-site work, accessibility work and sprinklers use explicit **Undecided / Yes / No / Not Applicable** checkboxes. A blank decision starts Undecided rather than silently becoming No. There is one editable profile per project; standard details may be left blank while information is being collected.

Use **Scope & Systems** for individual installations, building features and requirements. Each item supports a category, discipline, applicability, custom system type, fuel/energy source, status, area, manufacturer/model, quantity/unit, specifications, outstanding requirements, responsible contact and deadline. Energy sources include electric, natural gas, hybrid electric/gas, solar, propane, oil and other sources; use separate records for separate systems.

**Add standard prompts** explicitly adds missing prompts for kitchens/bathrooms, foundations/framing, trusses, roofing, insulation, windows, stairs/guards/handrails, elevators/lifts, HVAC, water heating, electrical/gas services, solar, batteries, EV charging, plumbing, drainage, fire protection, accessibility, inspections/testing, commissioning, occupancy and warranties/manuals. Repeating this action preserves existing entries and avoids duplicate prompt titles. Existing projects are not automatically filled with these prompts. These are optional coordination prompts, not an exhaustive code checklist or a compliance determination; your project professionals and authority determine the applicable requirements.

Choose **Add custom field** for a selected system or use **Custom Information** to create project-wide or system-specific information. Fields have a title, type (Text, Number, Yes / No, Date or URL), value, unit and Required flag. Required fields may remain blank while collecting information and are visibly marked Missing required value. Custom Yes/No values use the explicit answer names; dates use YYYY-MM-DD and URLs must use http(s). System types, categories and units support custom entries. Custom categories appear in the category filter.

## Hold and drag to reorder sections

Press and hold the left mouse button on a **category name**, then drag it up or down in the sidebar. Release at the highlighted insertion line. The target row is outlined and tinted too: dark mode uses a brighter blue line, while light mode uses a darker blue. The row name, rather than the eye icon, is the drag handle; the eye still hides/restores. Hold the drag near the top or bottom edge to scroll a long list. Escape or dropping outside cancels the move.

Open **Hidden sections** and use the same gesture to reorder its categories independently. Hiding and restoring retain the category's saved sidebar position. Rearranging the hidden list does not rearrange the normal list. Drag within the relevant list; use the eye to move a category between visible and hidden areas.

The order is saved immediately for the active project, including through database backup/restore. All projects has its own separate local order in appearance.ini. Switching projects, using F5, changing theme or restarting keeps the corresponding saved order. Opening a reordered category still opens that category's correct page; existing record selections are preserved during a reorder. The Hidden sections tab remains available and may itself be repositioned in the sidebar.

Keyboard alternative: select a category and press **Alt+Up / Alt+Down**. To return both lists to the default ordering for the current view, use **Sections → Reset section order**. Resetting order preserves which sections are hidden and does not change project records or files. If new categories are added in a future update, they are appended to a previously saved order.

## Hide sections with the sidebar eye

Click the crossed-eye icon on the **right of any sidebar category** to move it into the single **Hidden sections** tab (near the top by default). Open that tab and click the open-eye icon, double-click a category, or select it and press Ctrl+H to restore it to its original place in the sidebar. You can also right-click a sidebar category to hide it, or a hidden category to restore it. Ctrl+H works while the corresponding list has keyboard focus.

Every category except Hidden sections itself can be hidden. Hidden sections always remains available, even if everything else is hidden. The sidebar scrolls vertically, with more compact rows and no horizontal scrolling. If the currently open category is hidden, the app safely opens an available category.

Hiding uses the current project from **Project workspace**. Each project keeps its own hidden categories in the database, preserving earlier version 1.7 preferences. **All projects** now has its own separate local preference in appearance.ini; hiding there does not hide categories in individual project views. Database backups include project preferences; appearance.ini must be copied separately if you want to preserve the All projects preference on another computer.

For bulk choices, use **Sections → Customize visible sections**, including the Minimal view preset. **Sections → Restore all hidden sections**, or **Hidden sections → More → Restore all sections**, brings them back for the active view. Hiding only changes navigation: records, attachments, search results, reports, outstanding deadlines and exports remain available.

Within Scope & Systems, **More → Hide / show selected items** separately hides individual system rows. Check **Include hidden items** to reveal them. Set applicability to No/Not Applicable or complete an item when its deadline should stop being outstanding.

## Rebates and incentives

**Rebates & Incentives** records the provider, program type, related system, eligibility, application status, requirements/application website links, reference, responsible contact, deadline, submission date, currency and separate estimated, approved and received amounts. Open a saved program link after confirmation. Attach requirements, applications, invoices and approval letters through Files. Eligibility starts Undecided; statuses are your manual tracking, not a provider decision fetched online. Incentives do not automatically reduce project budgets and there is no automatic currency conversion. Verify current requirements, eligible equipment and submission deadlines with the actual provider.

## Project-wide change orders and files beyond plans

**Change Orders** shows all contract changes for the current project and supports editing, supporting files and CSV/DOCX exports. The existing Contracts → Change orders dialog remains available. Only Approved changes affect the contract total; rejected/proposed changes retain their documentation without changing commitments.

The common **Files — add / edit / save copy** control is also available for project profiles, systems, custom information, rebates, projects, tasks, department coordination records, meetings, communications, plans/documents, registers/permits, bid packages, receipts, corrections, violations and timeline records. Select and save a record first. Multiple standard originals can be added, downloaded byte-for-byte or exported together as a ZIP with a manifest; basic supported formats can be edited/converted as described below. Supporting files are separate from formal document approval/revision status and never submit a document or mark it approved. Original version history remains available for formal plans. **Plans & CAD → Version history → Save selected original file** also downloads an existing retained revision.

Each new section exports the listed records to CSV and DOCX. Full project reports include hidden systems, required custom details and incentives. Department reports include tagged systems and their linked custom fields/incentives. Files keep their original formats; exporting a coordination report does not embed attached file bytes. Use Save a copy/ZIP to retrieve attachments.

## Contracts, budgets and change orders

Use **Contracts** for scope, contractor, dates, status, currency and original contract total. **From awarded bid** creates a Draft contract snapshot; later bid changes do not silently change it. Add approved positive or negative change orders to adjust the commitment. A contract can be assigned to a project budget in the same currency. Budgets record base allowance and contingency. There is no currency conversion, accounting, payment processing or electronic signing.

In Receipts, choose a budget or contract and use **Include in budget** for known actual costs. Actuals count independently of receipt approval: uncheck this flag to exclude a rejected or otherwise inapplicable cost. Active, On Hold and Completed contracts count as commitments; Draft/Pending Signature/Cancelled do not. Cancelling a contract removes future commitment but retains its actual costs.

Projected cost = included actual receipts + each committed contract's remaining amount (adjusted contract minus its linked actuals, minimum zero). For example, a $1,000 contract with $200 of linked receipts and $50 of direct budget receipts projects $1,050, avoiding double-counting the $200. Remaining funds subtract this projection from base plus contingency. Over-budget totals are highlighted. Project and department reports include these records.

## Supported attachment editing and conversion

Save a contract or budget, then open **Files**. Add multiple standard documents: PDF, Word, Excel, CSV, TXT, RTF/OpenDocument, images, CAD/BIM, presentations, email files and archives. Files are copied locally; this does not upload them to a server or automatically import their amounts into budget fields. **Save a copy** returns the original bytes, verified with SHA-256. **Save all as ZIP** includes originals and a manifest. Delete removes selected metadata after confirmation; retained copies remain available for recovery.

**Edit/convert** supports UTF text, CSV, basic DOCX paragraphs/simple tables, and ordinary XLSX workbooks. Save an edited version to keep the original. Edited drafts autosave as additional versions every ten seconds while the editor is open; unsaved work since the last autosave may be lost in a crash. Choose Save as/export to select an available format and save a copy outside the app as well.

Supported conversions: TXT to DOCX/PDF; CSV to XLSX/DOCX/PDF; simple text DOCX to TXT/PDF; plain XLSX sheets to CSV/DOCX/PDF. Native formats remain available. Complex Word features are rejected for in-app editing. Word tables/lists and Excel formulas/merged cells restrict conversion to their native format. CSV exports one selected sheet. PDF output is a content report, not a reproduction of Office page layout. Conversion cannot guarantee identical appearance across formats.

For PDF, CAD/BIM, legacy Office and complex files, use **Open working copy** in the default installed application, save there, then **Import external edits**. The retained original is protected. The app does not edit PDF/CAD internally or provide those external programs. Back up the adjacent `documents` directory (including `documents/finance`) along with the database; database backups do not contain file bytes. External `workfiles` are temporary working copies, not the retained attachment history.

## Project corrections, addresses and violations to fix

Use **Projects → Edit selected → Address** to maintain the project's address. The new **Corrections** and **Violations** sections each let you record issues against that project. Select a project in the workspace filter or choose it on the issue form. Projects also has **View corrections** and **View violations** buttons to open the selected project's records directly.

Each record includes:

- Title and issue type, the **site address**, and an **exact spot / floor / room** such as "second floor, electrical room, rear wall."
- The **required fix / action**, description, notice/reference number, plan sheet and code references.
- City/county/inspector or other issuing authority, optional related permit, discipline, responsible contact and priority.
- Reported date, deadline, status, resolution date and resolution notes.

The address defaults from the chosen project. Changing the selected project updates the default address unless you have entered a custom address. Saved custom addresses are preserved. If the project's main address is changed later, an existing issue keeps its recorded site address until you edit it. A related permit must belong to the same project; deleting that permit leaves the issue and clears its permit link.

Use statuses **Open**, **Assigned**, **In Progress**, **Ready for Review**, **Resolved**, **Closed** or **Cancelled**. Open work remains on the dashboard and timeline, with overdue highlights when a deadline has passed. Ready for Review is still outstanding. Resolved and Closed automatically get today's resolution date if none is entered; reopening clears that date. Resolved, Closed and Cancelled records stop appearing as outstanding. These are your locally entered progress states, not an agency verification or code-compliance determination.

Save the record first, then use **Attach notice / photo** to copy a correction letter, violation notice, photograph or other evidence into the local documents folder. **Open evidence** opens its default Windows application after confirmation. Replacing evidence keeps old copied files on disk; document files require separate backup.

Both sections support project/text filters, search, CSV/DOCX exports, saved form drafts, recovery snapshots and backed-up deletion. Department reports include discipline-tagged corrections/violations with their address and required fix; project status reports include all of that project's issues. Deleting a project includes its issues. Deleting a responsible contact keeps the issue and unassigns the person. No inspector, city or county is contacted automatically.

## Supplier receipts, estimate versus actual, and approval

Open **Receipts & Parts** in the sidebar. Create a receipt linked to a project and enter:

- Description/title, supplier/company name or an existing supplier contact, receipt/reference number and date.
- Discipline and building/floor/area for department reports.
- Currency and the supplier's estimated and actual prices, entered as nonnegative totals. Compare prices on the same tax/shipping basis; the app does not add taxes or shipping automatically.
- Approval status: **Pending Review**, **Approved**, **Rejected**, or **Needs Changes**, plus reviewer name, review date, approval notes and general notes.

Prices are stored with two-decimal rounding using decimal arithmetic. **Difference = actual price − estimated price**: positive means over estimate, negative means under, zero means on estimate. A blank price means unknown; enter `0` for a known zero amount. The comparison remains unavailable until both prices are entered. Choose one currency per receipt; no conversion is performed.

A non-pending review automatically gets today's date if none is entered. Changing the supplier/contact, currency, estimated/actual price or receipt attachment on an **Approved** record resets it to Pending Review, clears its reviewer/date, and records why. Save the changed price, review the updated receipt, then explicitly approve it again. Editing general notes alone preserves approval. This records your review decision; it does not authorize payment or contact the supplier.

Save a new receipt first, select it, then use **Attach receipt file**. The chosen PDF, image or other file is copied under a unique name into the local `documents` folder. **Open receipt file** uses its default Windows application after confirmation. Replacing an attachment links the new copy; older copied files remain on disk. Back up the documents folder separately. Do not attach passwords, bank details or sensitive payment-card information.

Receipts support supplier/status text filters, project filtering, standard copy and deletion, draft autosave, recovery snapshots, search, CSV and Word exports. They also appear in project status reports and department reports when their discipline matches. Deleting a supplier contact preserves its receipt and recorded supplier/company name; deleting a project removes its receipt records through the normal backed-up deletion flow. This is receipt and cost coordination, without OCR, supplier synchronization, payment processing or accounting reconciliation.

## CSV and Word exports by department

Each department workspace — **Architecture, Engineering, Electrical, Plumbing, Mechanical / HVAC, Site & Civil, and Other Trades** — has **Export department report CSV** and **Export department report DOCX** buttons. These create actual CSV and Microsoft Word `.docx` files. Word does not need to be installed to generate them.

Department reports include matching discipline-tagged coordination packages, tasks, latest plans/document status, development registers and permit requirements, linked contacts with that discipline, bid packages, bidder totals, detailed cost items and supplier receipts with estimated/actual price differences. CSV uses a common Record Type column to distinguish these records and includes quantity, unit, material, labor rates/hours, cost components, currency and totals for bid items. Do not sum all Total cells indiscriminately: bid estimate rows and cost-item rows describe different levels, and excluded alternates are identified separately. Currencies are not converted.

Choose a project at the top before exporting to limit the department report to that project. Its text filter also applies to exported records. Records without a matching discipline tag are not automatically assigned to a department; edit their discipline first. All projects includes archived projects, matching the coordination lists.

The other section lists have **Export listed records CSV** and **Export listed records DOCX** for their currently listed, filtered records. Word reports use readable headings and field/value tables rather than squeezing a wide database table onto a page. Permit checklists, bid cost breakdowns and document revision history also offer Word exports alongside CSV. The original Projects/Tasks export buttons retain their all-project summary/outstanding-work behavior.

## Select, copy and delete

Tables use Windows/Excel-style **cell selection**. Click a cell, drag to select a range, use Shift to extend a selection, or Ctrl-click for separate selections. **Ctrl+C** copies the selected cells as tab-separated text suitable for Excel, Outlook and text editors. **Ctrl+A** selects the table; right-click offers Copy and Select all. Column/row headers support selection, and text-entry fields retain their normal Windows editing and clipboard shortcuts. Tables remain read-only; use Edit or double-click to change record data.

Every record list has **Delete selected records** and **Delete all listed** actions, also available from its right-click menu. The **Delete** key deletes records represented by selected cells, with each row counted once. Delete all listed respects the current project and text filters. The sidebar sections stay available; these actions remove their records. Dashboard, search and timeline rows delete their underlying source records.

- Deleting a project removes its tasks, meetings, communication, discipline records, documents/history, permits/checklists, bid packages/estimates/items and activity. Global contacts remain.
- Deleting a contact keeps the work and unassigns that person across **all projects**, including designer/bidder links.
- Deleting a meeting keeps its action tasks and clears their meeting link.
- Deleting a document removes its revision records; deleting a permit removes its checklist. Deleting a bid package removes its estimates and cost items; deleting an estimate removes its items.
- Bid items and permit requirements have their own selected/all delete controls inside their dialogs. Plans & CAD → Version history also permits selected/all revision deletion.
- Deleting cost items is blocked and rolled back if it would leave an estimate's fixed discount larger than its remaining total. Reduce the discount first.

The confirmation shows the affected records. Before deletion the app creates a verified database recovery snapshot; deletion is cancelled if the snapshot cannot be saved. Attached document files are retained on disk. This is record removal, not secure erasure.

For a full reset, open **Recovery & Data → Delete ALL application data** and type **DELETE ALL**. This crosses all project filters and removes all application records and unfinished drafts. It keeps document files and recovery snapshots so an accidental reset can be recovered.

## Refresh, autosave and crash recovery

Use **F5**, the toolbar, or **Recovery & Data → Refresh / clear cache** to reload committed records, clear temporary table/display and SQLite memory caches, and free cached graphics. Project/text filters remain. Refresh does not delete records, attached files, saved drafts or recovery snapshots. Open forms are captured as recovery drafts; refresh does not silently submit unfinished forms as completed records.

**Saved records commit immediately.** The database uses SQLite write-ahead journaling and full synchronous commits. The desktop app permits one running instance per data folder; a dead process's lock is released when a new instance starts. After an unclean exit, the app notifies you on reopening. SQLite reopens committed work; use Recovery & Data for additional recovery options.

**Unfinished forms autosave drafts** after a 750 ms typing pause, or every 10 seconds during continuous typing. This covers projects, tasks, contacts, communication, milestones, discipline records, meetings, development registers, permits, requirements, estimates, cost items and document revision forms. A draft is not yet a saved record and may contain incomplete or invalid values. Recovery & Data → Resume selected draft reopens it for review and explicit Save. Successful Save removes its draft; Cancel intentionally discards the form and its draft. Discard selected drafts also requires confirmation. Changes since the last successful autosave can still be lost in a sudden crash.

The app makes consistent database snapshots on startup, every **two minutes** while running, on normal close, and before deleting records. Use **Save recovery snapshot** for an immediate copy. The `recovery` folder beside the database retains the latest five startup snapshots, five automatic/manual snapshots, and ten pre-deletion snapshots. Recovery & Data lists them for restoration. Restoring replaces the entire database, not just one deleted row, and first saves the current database as `.before-restore.sqlite3`. Use Backup & Restore to restore that safety file if needed.

Recovery snapshots include records and unfinished drafts, but document files remain separate. Keep an independent backup of both the database and documents folder. These safeguards cannot guarantee the last keystroke, protect against disk failure, or replace an external backup. If the database itself will not open, keep the data folder intact and restore a known-good database backup with its matching document files.

## Project workspaces

Use **Project workspace** at the top to choose one project or All projects. Tables, search, dashboard work and bidder packages follow this selection. Contacts show the linked project team when a project is selected. Create a contact with All projects selected, then associate it using Projects → Link contact. Text filters narrow each table; horizontal scrollbars expose additional details. Double-click rows to edit.

- **Dashboard / Projects / Tasks:** create and archive projects, maintain tasks with deadlines, priorities and responsible contacts, inspect project activity, export summaries and print status reports. Tasks can be tagged by discipline, building area and meeting. Complete a task explicitly to remove it from outstanding work.
- **Architecture:** architectural scope, designers, requirements, areas, approvals and deliverable dates.
- **Engineering:** structural and geotechnical coordination.
- **Electrical:** electrical and fire-protection scope and requirements.
- **Plumbing / Mechanical-HVAC:** fixture, piping, equipment and HVAC coordination through their own sections.
- **Site & Civil:** civil engineering, site work, landscaping and utilities.
- **Other Trades:** general coordination, interiors, roofing, concrete, masonry, steel and demolition.

Discipline sections contain coordination packages, rather than engineering design calculations. Record scope, responsible consultant, area, outstanding requirements and status, then use Tasks and Plans & CAD for related actions and deliverables. Choose the same project and discipline tags to keep records consistent.

## Meetings and communication

**Meetings** records meeting type, local date, 24-hour time, location, organizer, attendees, agenda, minutes and decisions. Attendees are free text. Select a meeting → **Create action task** to turn a decision into an assigned task linked to that meeting. Review the title, contact, deadline and priority before saving. Meeting and task must belong to the same project. Dates use `YYYY-MM-DD`, times use `HH:MM`; no calendar invitations are sent.

**Communications** records dated discussions and Open/Closed follow-ups. **Copy email draft** opens a professional draft for review and copying into Outlook. Nothing sends automatically. Close communication records when their follow-up is finished.

## Plans, CAD, BIM and document control

**Plans & CAD** stores document category, discipline, sheet/drawing number, drawing type, building/floor/area, scale, designer/consultant and issue purpose. Drawing types include DWG, DXF, BIM/Revit, plan sets, site/floor plans, elevations, sections, details, schedules, shop drawings, specifications, surveys and as-builts.

Create the document record, then **Add revision**. Each revision has a unique label, submission date, approval status, outstanding requirements and optional file. File attachments are copied to the local `documents` directory under unique names. Changing the original source file does not alter retained copies. **Version history** lists every revision and file path; **Open latest file** uses the associated Windows program. AutoCAD/Revit or another suitable viewer must be installed to open their formats; the app does not render or edit CAD geometry.

Once a document has a Submitted or Approved history entry, later revisions retain a resubmission review flag. Prior approvals remain unchanged; nothing is resubmitted automatically. To record an approval change, add a uniquely labeled entry such as `B-approved`. Do not overwrite retained files in external editors; edit your working copy and import a new revision.

## Development registers

Dedicated sections cover **RFIs**, **Submittals**, **Permits**, **Inspections**, and **Punch & Changes** (punch items and change requests). Record the reference number, discipline, area, responsible contact, submission date, deadline, response, notes and status. These are local coordination logs; there are no automatic agency submissions, compliance determinations or contractual approvals.

## City/county permits and application checklists

Select **Permits** in the sidebar. Create or edit a permit and enter:

- Jurisdiction type: City, County, City & County, State, or Other.
- City/county name and the responsible department.
- The official application/portal link and the application requirements link.
- A **Requirements page reviewed** checkmark, plus the existing reference number, status, responsible contact, submission date and deadline.

Select the permit → **Application checklist**. The dialog shows the jurisdiction and saved links with explicit Open buttons. Add each requirement with its description, optional source-page link and notes. Check the **Ready** box when an item is prepared; the checkmark saves immediately, records its completion date and updates progress such as **3/5 checked**. Unchecking clears the completion date. The separate review checkbox saves immediately too. Item edits save through the form's Save button; closing the checklist does not undo saved checkmarks.

Use **Open source link** to visit a selected item's link, falling back to the permit's requirements page when its own link is blank. **Export checklist CSV** includes the city/county, department, requirement links, checkmarks and completion dates. Project status reports include the permit checklist. Permit jurisdiction names, links and requirement descriptions are searchable and checklists are included in database backups.

Links are manually entered official website references and are opened in your browser only when you click Open. No page is fetched automatically and no live requirement list is imported. Demonstration links use example.com and must be replaced with the relevant agency links. Checkmarks track your preparation and review; they never submit the application or change its approval status. Keep the permit's status up to date separately.

## Bidding and estimating

### Typical workflow

1. Choose the project, then open **Bidding** → **New package**. Enter the trade/discipline, building area, scope, due date and bid type (Lump Sum, Unit Price, Time & Materials, Design-Build or Allowance).
2. Select the package → **Bidder estimate**. Select the bidder from Contacts, choose currency, enter received/valid-until dates, exclusions, schedule notes and percentages.
3. Select the bidder estimate → **Cost items & totals**. Add line items for each scope/material. Enter quantities manually or choose Area (length × width), plus the corresponding unit.
4. Enter material cost per unit, waste percentage, labor hours per unit, labor hourly rate, equipment/subcontract cost per unit and any other fixed cost. The form displays a live cost preview. Save, edit or duplicate items. Use item types Base, Allowance or Alternate; uncheck **Include in bid total** to retain an excluded alternate without adding it to the total.
5. Review the calculated totals, then use **Compare bids**, **Export comparison CSV**, **Export cost breakdown CSV**, or **Print estimate**. Print to paper or Microsoft Print to PDF using native print preview.
6. Set bid status to Received, Shortlisted, Awarded, Declined or Withdrawn as appropriate. Only one bid may be Awarded per package. Change the previous award's status before awarding another. Package status is maintained separately; no contracts or notifications are sent.

### Cost rules

| Component | Calculation |
| --- | --- |
| Effective quantity | Manual quantity, or length × width for area basis |
| Materials | Quantity × (1 + waste % / 100) × material cost per unit |
| Labor hours | Quantity × hours per unit |
| Labor cost | Labor hours × hourly rate |
| Equipment / subcontract | Quantity × corresponding cost per unit |
| Other | Fixed per-item cost |
| Direct subtotal | Included items' material + labor + equipment + subcontract + other costs |
| Material tax | Material total × tax percentage |
| Markup | Direct subtotal × markup percentage |
| Contingency | Direct subtotal × contingency percentage |
| Bid total | Direct subtotal + tax + markup + contingency − fixed discount |

Each line cost and bid adjustment is rounded half up to two decimal places using decimal arithmetic. Waste affects materials only. Markup and contingency do not compound. Tax applies only to materials; review tax treatment for your project. Prices are user-entered estimates, with no market-price feed. No unit conversion is performed: length and width must match the chosen area unit, and unit rates must match effective quantity. For a lump-sum allowance, use quantity 1 / unit lot with the fixed amount in an appropriate cost column.

Supported currencies are USD, CAD, EUR, GBP and AUD. Comparisons are grouped by currency; there is no currency conversion. Estimates without included cost items are marked as unpriced and listed after priced estimates within their currency. Review exclusions, alternates and schedule rather than treating the smallest numeric total as equivalent scope. A discount cannot exceed the pre-discount total; add cost items before applying a discount. Negative values, non-finite inputs, percentages above 100 and oversized derived amounts are rejected.

Building/floor/area is a descriptive location field. Length and width are the numeric takeoff fields. There is no automated drawing takeoff, quantity extraction, supplier pricing or accounting/payment processing.

## Search, timeline, reports and exports

Search covers the original records plus discipline scopes, meeting minutes, development registers, bid packages, bidder estimates and material/specification details. Revision requirements remain searchable. The project filter also includes linked contacts in project search.

Timeline shows task and milestone dates plus open coordination, meeting, register and bid deadlines. Double-click tasks/milestones to edit; other entries direct you to their source section. This remains a date-ordered list rather than a dependency/Gantt scheduler.

Projects → **Print report** includes project details, outstanding tasks, latest document requirements, milestones, communication, discipline scopes, meetings, development registers and bidder totals. The per-bid report prints item cost breakdowns. **Export outstanding CSV** exports active projects' outstanding work; **Export CSV** on Projects exports project fields. These two legacy exports cover all projects; per-section exports use the visible filtered table. CSV values are escaped against spreadsheet formulas. A document's latest revision state does not replace earlier approved history.

## Data and backups

Data stays outside the executable folder under Windows Local AppData. The status bar shows the exact SQLite path. `CPC_DATA_DIR` can override the data directory for testing or a separate workspace. Back up **both** the SQLite database and its adjacent `documents` folder. Database backups are consistent SQLite snapshots; attached files are backed up separately. Restore validates integrity, schema and relationships and saves `.before-restore.sqlite3` before replacing records. Only restore trusted backups and close other app instances first. On another computer, restore documents to their original paths or reimport recovered files as new revisions.

The app is single-user and stores data in plain local files. No synchronization, encryption, access control, reminder notifications, installer, automatic updater or email integration is included. Avoid passwords, bank details and sensitive payment information. Ordinary bid estimates and entered construction unit rates are supported. CAD viewing needs an external application. Sample contacts, projects and prices are fictional. No manual physical Windows/printer acceptance test is implied by the automated tests.

## Run from source on Windows 10/11 (64-bit)

Install Python 3.12, then run PowerShell in this folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python main.py
```

For a separate sample workspace in PowerShell, set `$env:CPC_DATA_DIR = "$PWD\sample-workspace"` before running. Remove the override with `Remove-Item Env:CPC_DATA_DIR` to return to normal storage.

## Tests and Windows packaging

```powershell
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
$env:QT_QPA_PLATFORM = "offscreen"
.\.venv\Scripts\python -m pytest -v
Remove-Item Env:QT_QPA_PLATFORM
.\.venv\Scripts\python -m PyInstaller --noconfirm --clean --windowed --onefile --collect-all shiboken6 --name ConstructionProjectCoordinator main.py
```

PyInstaller must run on Windows to produce the Windows executable. The Windows Actions workflow runs the full tests, builds a single-file executable, stages checksums, creates and extracts a test ZIP in a clean path containing spaces/Unicode, and launches it with Python/Qt build paths removed. After uploading the flat artifact, it downloads those exact files, verifies their checksums and launches the executable with both offscreen and native Windows Qt platforms. The disposable `--smoke-test` exercises the full app and exports. The release executable appears at `dist/ConstructionProjectCoordinator.exe`. JUnit results are uploaded separately. See VALIDATION.md for actual run evidence. A successful headless check does not replace manual desktop/printer acceptance testing.
