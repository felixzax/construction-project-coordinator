# Verification record — 1.12.1 review

Current regulatory results, tested commits, workflow links and artifact verification are recorded in `review/phase45/`. See the 1.12.0 regulatory verification section below for exact R-factor cases and manual checks. Historical release evidence is retained separately below.

## Historical 1.11.0 verification

- [Successful Windows workflow](https://github.com/felixzax/construction-project-coordinator/actions/runs/44827044894)
- [Download Windows artifact](https://github.com/felixzax/construction-project-coordinator/actions/runs/44827044894/artifacts/14674956843)
- Build commit: `2952805f4d969582d8a1092065b80823cdc41a85`.
- Windows: **297 tests passed in 198.82 seconds**, followed by a successful standalone PyInstaller executable build.
- ZIP extraction and isolated launch passed.
- The exact uploaded artifact was downloaded, checked against its SHA-256 manifest, and launched successfully using offscreen and native Windows Qt platforms after removing build Python/Qt paths.
- Artifact size: 56475328 bytes.
- Artifact digest: `sha256:f1c5399e1b1381af845e918153e3faccaee382d5cd2bc5796dbd68e2ad29921f`.
- Local Linux: **297 tests passed in 39.71 seconds**; expanded source smoke check exited successfully.
- Work-order list and adjacent valuation/permit-fee entry fields were visually inspected locally.

New tests cover two-decimal amounts, unknown versus confirmed zero, invalid amounts/currencies/dates, waived/paid fee states and reconfirmation after paid-fee changes, address defaults, same-project permit and contract/currency validation, captured county/city context, preservation after link deletion, and valuation/fee tracking without duplicate budget expenses.

UI checks verify valuation and permit fee share a form row and adjacent list columns, permit selection fills jurisdiction, drafts recover the paired fields, hidden work orders retain deadlines/search/reports, CSV/DOCX exports retain separate amounts, original supporting files download unchanged, and deletion/restore preserves work-order data/files. Schema 10 upgrades preserve approvals, parts costs and sidebar order while adding schema 11.

Packaged smoke checks open the work-order entry form, enter and save the two adjacent amounts, link a permit, verify no budget posting, download original supporting files and generate CSV/DOCX reports, in addition to previous app checks.

README links and this record were added after the successful workflow; application code was unchanged. Bundled documentation records verification as pending at build time.

Schema 11 stores manually entered valuation and permit fees. Earlier databases receive a .before-v1.11.0.sqlite3 safety copy. The app does not calculate jurisdiction fees or transmit payments; budget actuals remain in the existing receipt/contract workflow. Files require a separate documents-folder backup. The executable is unsigned; no manual walkthrough on the user's computer is claimed.


## 1.12.0 regulatory verification (review build)

- [Successful Windows workflow](https://github.com/felixzax/construction-project-coordinator/actions/runs/44880476892): **409 passed in 287.86 seconds**, no failures/errors/skips.
- Linux: **409 passed in 57.73 seconds**, source smoke exit 0.
- Tested/build commit: `ca48e877bbe8196ece759bc2ea509c46fc4296c5`.
- [Verified review artifact](https://github.com/felixzax/construction-project-coordinator/actions/runs/44880476892/artifacts/14698031366): `ConstructionProjectCoordinator-1.12.0-Windows-review`.
- Artifact ZIP SHA-256: `6b9dd78641cdc38d19d2d79fccdab03f52061c2dcf2c379d27dfd4e782e65d53`.
- ZIP extraction, isolated offscreen/native Windows launch and the exact downloaded artifact passed. Checks include both bundled source catalogs, seal contact, manual R total and compliance DOCX/HTML. The workflow removed source Python/Qt paths for executable verification. No user-machine walkthrough or live agency/EPA verification is claimed.
- Main-only release job skipped; PR #1 remains draft. The review artifact is available without merging or creating a GitHub Release.

Automated test evidence for this work is recorded in `review/phase45/`. Windows test/build results are recorded only after the workflow actually finishes. Source testing uses Python 3.12 and offscreen Qt; packaged checks exercise the actual executable with Python/Qt paths removed. Main/PR merging and GitHub Release publication remain pending review.

### R-factor verification

- `test_requested_golden_three_periods_and_fraction_total`: 2020-11-01–2022-12-28 → 2020-11-01–2021-10-31, 2021-11-01–2022-10-31, 2022-11-01–2022-12-28. Inputs 45.49 + 45.49 + 14.16; expected and actual total **105.14**. Fraction independently verifies the sum.
- `test_single_year_golden_and_current_guide_example`: one-year 45.49 → **45.49**; retrieved February 2024 guide example 2025-11-01–2028-08-15 and 45.49 + 45.49 + 42.13 → **133.11**. These are mathematical fixture checks, not live EPA observations.
- `test_period_edge_dates_never_silently_changed`, `test_feb29_ambiguous_start_requires_manual_dates`, `test_property_windows_cover_every_day_exactly_once`: one-day, 365-day, leap-year and 180 reproducible randomized schedules cover all days exactly once. Ambiguous Feb 29-start anniversaries are blocked for automatic generation; manual boundaries/verification are required. Feb 29 boundaries, >365-day periods and leap-year Dec 31 endings are flagged; never silently shortened.
- Decimal/Fraction cases cover half-up rounding, raw text preservation and values beyond Decimal's default precision. Finite nonnegative inputs only. For resource safety individual numeric entries are limited to 250 characters and exponent magnitude 1000; this is an app limit, not a regulatory threshold.
- Incomplete/gapped/overlapping/mismatched periods, negative values, site changes and explicit recalculation are tested. Outdated results cannot be copied to a COI. Use in COI updates draft revised fields only.

Manual EPA checklist (not performed automatically and not claimed verified):

1. Open https://lew.epa.gov/ yourself after the app confirmation.
2. Use latitude **38.5790**, longitude **-121.4735**.
3. Run **11/01/2020–10/31/2021**, **11/01/2021–10/31/2022**, **11/01/2022–12/28/2022** separately.
4. Compare the real outputs with the earlier supplied example **45.49, 45.49, 14.16** and document differences. EPA may have changed its data or calculator.
5. Independently verify any Feb 29 boundary, 366-day window or leap-year December 31 end. The app does not verify EPA internals or claim the guide's historical calculator behavior still applies.
6. Confirm the construction period and permit applicability with the QSD/Regional Water Board before filing. Do not treat an app result or waiver hint as eligibility/approval.

### Sources and policy differences

Only the previously permitted sources and official agency pages/PDFs were used. The retrieved R guide is February 2024, not the requested 2020-12-30 copy; both example fixtures are retained and distinguished. Site COI and annual guides are April 2026. The COI guide has inconsistent NOI/NOT labels in certification passages, which remain Verify rather than copied button instructions. Organization changes may have different agency permissions; the requested LRP/DAR/eAuthorization blocker is an office policy for Ready/Submitted COIs. Annual applicability includes active-WDID duration; next-period creation does not establish applicability. Weekly flags are coordination only; risk-specific inspection conditions still require verification. Month-only source revision dates remain month-only in source titles/notes, with no invented day.

Ordinary signed/stamped PDF, DOCX and text mentioning “password” were accepted and saved back unchanged. The harmless sentence “Password: do not put one in this form” is a reported false positive. Binary contents and opaque archives are not guaranteed credential-free. No real credentials, certificate files, eAuthorization forms or sensitive payment information are used in test fixtures.


## 1.12.1 section color verification

`tests/test_section_colors.py` exercises presets/custom picker/cancel/reset, persistence across restart, hide/restore/order/theme/F5/project changes, invalid saved settings, record preservation, and actual marker rendering in both themes. The new frozen smoke check sets/resets a color in the packaged executable. Results and artifact links are recorded in `review/section-colors/` only after the commands/workflow actually finish. Section colors live in appearance.ini and do not add/change SQLite tables or columns.


Verified results: **413/413 passed on Windows** (287.31 seconds) and **413/413 passed locally on Linux** (62.78 seconds), including four new color tests. Source smoke exited 0. [Successful Windows workflow](https://github.com/felixzax/construction-project-coordinator/actions/runs/44995013084) built commit `fe4b64a60a225561f242f792cffe958a98eeaf57`. Extracted ZIP, isolated native/offscreen executable checks and verification of the exact downloaded artifact all passed.

[Download 1.12.1 Windows review ZIP](https://github.com/felixzax/construction-project-coordinator/actions/runs/44995013084/artifacts/14743129576) (GitHub sign-in may be required; expires February 20, 2027). Artifact SHA-256: `5bd89d6a563d3381e5bc8ff0be8d2149f91fb7b496605cdf2b5436b87d9a0911`. No schema change; schema remains 12. PR #1 remains draft.


## 1.12.2 rebate entry

The existing Rebates & Incentives section has a New rebate action, explicitly editable Type of rebate, and rebate-specific name/provider/amount labels. The full suite passed locally: **414 passed in 67.76 seconds**, source smoke exit 0. Windows: **414 passed in 352.35 seconds** at application commit `b6232312251db5c07a647e3cc5cafd6987ced27e`. The added UI test covers custom kinds, draft scheduling/recovery, save/edit/reopen, project filtering and CSV export. No schema changes; version remains 12. See `review/rebates/`.

The first package attempt passed extracted-ZIP and isolated executable smoke checks, then GitHub download-artifact failed to locate the immediately uploaded artifact ID. This failure and retry are recorded in the review evidence; an uploaded artifact alone is not claimed fully verified.


Final successful workflow: https://github.com/felixzax/construction-project-coordinator/actions/runs/46969521643 at `3c12f307ed1481df17a910bf81f348c662eacb1a`. **414 passed in 303.97 seconds on Windows**. Extracted ZIP, isolated native/offscreen executable, and exact downloaded artifact checks all passed. [Download 1.12.2 Windows ZIP](https://github.com/felixzax/construction-project-coordinator/actions/runs/46969521643/artifacts/15654463932). Artifact digest: `sha256:44d5a657cee7ac281155676c9dbbfbbffab9b9533bc508378cf629df6f251e83`. Name-based lookup resolved the download issue. PR #1 remains draft; no merge or formal GitHub Release.


## 1.13.0 optional agency contacts and desktop workspace

Local Python 3.12/PySide6 full suite: **420 passed in 83.63 seconds**, including six new contacts/workspace cases and all 414 prior cases. Source smoke exited 0. Tests cover optional contact create/edit/collapse/unlink, draft resume, jurisdiction swap/backup preservation, privacy rejection, human-readable exports, live-page detach/close/reset identity, theme/refresh, shared project filtering, hiding and main close, nested-tab shortcuts and mode preference. Linux Qt/font warnings were nonfatal.

Schema remains 12: no new tables or columns. Per-permit agency links/departments use existing details_json; directory details use contacts. Window mode uses appearance.ini. No agency requirements were added. Source/tested commit: `e5fa847e1129319b338d4e7319d2234f6aa22ff6`. Review notes and actual workflow results are in `review/workspace-contacts/`.


Windows verification: **420 passed in 431.21 seconds**. [Successful workflow](https://github.com/felixzax/construction-project-coordinator/actions/runs/47193073411) at `e5fa847e1129319b338d4e7319d2234f6aa22ff6`. Extracted ZIP, isolated offscreen/native executable checks and exact downloaded artifact checks all passed. [Download 1.13.0 Windows ZIP](https://github.com/felixzax/construction-project-coordinator/actions/runs/47193073411/artifacts/15769701394); digest `sha256:7df4384415a2e1f6218db0b11b53111c8abc06067f91aecca995319937aa916c`. No merge or formal GitHub Release; PR #1 stays draft.


## 1.14.0 branded installer, proposals and automatic section windows

Three additional tests plus all 420 previous tests cover logo/ICO/wizard assets, mouse-driven window modes, theme button consistency, proposals CRUD/files/CSV/DOCX/recovery and rebate visibility. Installer lifecycle/native-executable checks run on Windows after the suite. No schema changes. Logs and installer-validation.json are in review/installer/.


Final successful workflow: [https://github.com/felixzax/construction-project-coordinator/actions/runs/47201634959](https://github.com/felixzax/construction-project-coordinator/actions/runs/47201634959), tested commit `e846fadfa4a410ca8000393bf45a65aa8598dc83`. **423 Windows tests passed in 319.03 seconds**; local 423 passed in 83.89 seconds and source smoke exited 0. The executable and installer compiled, portable extraction/native/offscreen checks passed, and Setup installed, upgraded, launched, uninstalled and preserved the fictional data probes. Both exact downloaded artifacts passed repeated checks in the downstream verification job. Node 20 action warnings were eliminated by the verified Node 24 action versions.

[Installer ZIP](https://github.com/felixzax/construction-project-coordinator/actions/runs/47201634959/artifacts/15773472733) · [Portable ZIP](https://github.com/felixzax/construction-project-coordinator/actions/runs/47201634959/artifacts/15773662232). Setup executable SHA-256: `9bdb1d6b3eba5ce5ca23508100baa722e6be48191a9b82ebebc15856cfd93ff1`. Installer artifact ZIP SHA-256: `284ef58dbaddfeea5f366a45fc2305ee5d4a3e4200af4581fa96b2810fabd6c1`. Installer remains unsigned; publisher identity/Windows reputation is not established by branding. No merge or formal GitHub Release; PR #1 remains draft.


## 1.15.0 Haluvo LLC launch candidate — finance, evidence and portable projects

Final tested source: `541826e125e7647dc660b88850343c9ced16f93e`. [Successful Windows workflow](https://github.com/felixzax/construction-project-coordinator/actions/runs/47222628367). **443 tests passed on Windows in 420.82 seconds; 443 passed locally on Linux in 87.10 seconds.** Local source smoke exited 0. New cases cover retainage/partial-payment guards, cash/currency/forecast handling, contractor snapshots, clipboard evidence/index/follow-up tasks, independent working copies, human-readable package previews, File-menu shortcuts, isolation/financial omission including cached fee pointers, return comparisons/potential conflicts, malformed archives and external-path/executable-schema rejection.

Both empty and populated schema-12 fixture databases were copied, upgraded, compared against all original data/hidden settings/sidebar order, checked for a preserved pre-upgrade safety copy, and restored to raw schema 12. These tests passed on both platforms. Schema 13 adds five business tables and projects.portable_id; every added column is listed in [schema inventory](review/launch-candidate/schema13-additions.csv). This release intentionally uses a new schema; no promise of schema-free future development is made.

The packaged executable passed extracted-ZIP and isolated native/offscreen launches. The installer passed install, upgrade, publisher/icon/version/shortcut/optional file-association checks, native/offscreen launch, uninstall and fictional database/document/backup preservation. The downstream job downloaded both exact uploaded artifacts and repeated portable and installer verification successfully. The local retrieved installer ZIP also passed its GitHub SHA-256 digest, ZIP integrity and every internal manifest checksum.

[Installer ZIP](https://github.com/felixzax/construction-project-coordinator/actions/runs/47222628367/artifacts/15783391440) · [Portable ZIP](https://github.com/felixzax/construction-project-coordinator/actions/runs/47222628367/artifacts/15783306570). Setup SHA-256: `9b870673e4ca8e86b65cf7bacb9cc148dae16ed074cb314ea7317a999922b6d9`. Installer ZIP SHA-256: `7ae234821f3cc5febb1c4cab7a0352f85c2835a81c16256addad2e009caf590c`. Artifacts expire March 3, 2027; GitHub sign-in may be required.

[Review record, source-based launch priorities, inventory and execution evidence](review/launch-candidate/). Haluvo LLC is publisher metadata, not a trusted code signature. Packages remain plaintext, independent copies with explicit comparison/manual reconciliation. No Windows-user two-computer office pilot, mobile client, automatic merge, accounting/BIM parity or market uniqueness is claimed. The [launch-readiness checklist](review/launch-candidate/LAUNCH-READINESS.md) separates implemented controls from remaining business/product decisions. PR #1 stays draft; no merge or formal GitHub Release. Evidence/documentation-only follow-up does not change the tested application or installer source.
