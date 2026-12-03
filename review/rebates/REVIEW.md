# Rebate entry — 1.12.2

The existing Rebates & Incentives section now explicitly invites custom rebate kinds. This reuses existing project records rather than introducing a duplicate section or migration. No tables or columns were added; SQLite schema stays 12.

## Using the screen

1. Choose a project. Open Rebates & Incentives, or restore it from Hidden sections if hidden.
2. Click New rebate. Enter Rebate name and Provider / rebate program.
3. In Type of rebate, pick an existing suggestion or type any custom kind, such as Custom utility retrofit. There is no enforced list of rebate kinds.
4. Optional fields include a related system, eligibility, application status, links, reference, responsible contact, deadline, submission date, currency, estimated/approved/received rebate amounts, requirements and notes. Scroll for the remaining fields and click Save.
5. Select the record and click Edit to update it. Use Files for supporting documents and Export for existing CSV/DOCX options. Rebates never reduce budgets automatically.

The existing hide/restore, order, section colors, file handling, exports and recovery features are retained. Rebate kind is stored in the existing program_type field; existing data/export keys remain compatible. Custom values are saved with each record, not added globally as new suggestions. The choice list remains optional and editable.

Typed edits in editable choice widgets now trigger draft autosave, in addition to choosing a list item. This is required for custom rebate kinds to enter the existing recovery flow while typing. Recovery remains the existing timed local draft mechanism, not an assurance that the last keystroke survives a power loss.

## Validation

The new UI test clicks New rebate, checks the field labels/editability, verifies that typed custom text schedules draft saving, persists the draft, saves and edits the rebate, checks project filtering, reopens the database, and exports the custom kind to CSV. All prior scope/rebate amount, attachment, export, budget isolation and recovery tests remain in the full suite.

Local Python 3.12 full suite: **414 passed in 67.76 seconds**. Local source smoke: exit 0. Fontconfig/offscreen Qt warnings were emitted by this Linux environment; no test failures occurred. Windows and package results are recorded only after their workflow completes.

Decisions: reused the existing section; clarified rebate-specific labels and the New rebate action; preserved generic export keys, existing saved types, schema and budgets. No agency rebate eligibility or program requirements were added.

Windows full suite: **414 passed in 352.35 seconds**, no failures. [CI run](https://github.com/felixzax/construction-project-coordinator/actions/runs/46967324970), tested application commit `b6232312251db5c07a647e3cc5cafd6987ced27e`.

Packaging issue: both attempts of run 46967324970 built and launched the executable successfully, but actions/download-artifact@v4 rejected the returned artifact ID immediately after upload. Neither failed run is described as a successful end-to-end package build. Commit `3c12f307ed1481df17a910bf81f348c662eacb1a` changes only the workflow to download the single review artifact by its exact name. The subsequent Windows test/build run is 46969521643. Application source is identical to tested commit `b6232312251db5c07a647e3cc5cafd6987ced27e`.


Final successful workflow: https://github.com/felixzax/construction-project-coordinator/actions/runs/46969521643 at `3c12f307ed1481df17a910bf81f348c662eacb1a`. **414 passed in 303.97 seconds on Windows**. Extracted ZIP, isolated native/offscreen executable, and exact downloaded artifact checks all passed. [Download 1.12.2 Windows ZIP](https://github.com/felixzax/construction-project-coordinator/actions/runs/46969521643/artifacts/15654463932). Artifact digest: `sha256:44d5a657cee7ac281155676c9dbbfbbffab9b9533bc508378cf629df6f251e83`. Name-based lookup resolved the download issue. PR #1 remains draft; no merge or formal GitHub Release.
