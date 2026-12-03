# Haluvo LLC launch candidate — scope and priorities

Reviewed 2026-12-03. Publisher: **Haluvo LLC**. This is a local Windows construction-office coordination product, not a BIM authoring engine, accounting ledger, bank/payment service or legal contract certification system.

## Inspiration and positioning

Autodesk's [Forma Build overview](https://www.autodesk.com/products/forma-build/overview) describes connected budget/contract/change management, payment applications, forecasting and project records. Its [Cost Management overview](https://help.autodesk.com/cloudhelp/ENG/Build-Cost/files/cost-getting-started/Cost_Overview.html) distinguishes budget, cost, change-order and forecast workflows. [Forma's expense/cost tracking](https://construction.autodesk.com/tools/expense-and-cost-tracking/) discusses contracts, supplier payment applications and expense matching. These are product-feature references, not universal legal requirements or a licensed construction specification.

The coordination direction is also informed by Autodesk's [Build workflow overview](https://help.autodesk.com/cloudhelp/ENG/Build-GS/files/What_is_Build.html): correspondence, RFIs, submittals, meetings, photos and project information are useful together. No Autodesk interface, brand assets, proprietary code, cloud services or account integration is copied into this application.

Our proposed differentiation is **offline ownership with reviewable project handoffs and an evidence-to-action-to-payment trail**: a contractor can take a selected-project file to another Windows computer, retain the original evidence, work without a subscription/server and return changes for explicit review. This is a positioning hypothesis; no exhaustive competitor, patent or trademark search establishes that the combination is market-unique. It does not claim to outperform Forma's connected/BIM/enterprise capabilities.

## Implemented in 1.15.0

| Need | Current behavior |
| --- | --- |
| Cost visibility | Existing budgets, bids, contracts, changes, receipt/parts costs, reimbursements, approvals and work orders remain. New cost codes and additional-uncommitted forecasts expose estimates separately from commitments. Missing forecasts stay unknown. |
| Payment process | Payable/receivable applications, manual approval, fixed-amount retainage/release, partial recorded payments, due balances and currency-separated cash views. No transfers or bank/card fields. |
| Avoid double counting | Receipt allocations remain budget actuals. Payment applications and recorded cash never create another budget expense automatically. Link the receipt/contract/evidence and reconcile it. |
| Contractor references | Per-project assignments accept a contractor's optional own project number or a contact/email. No account credentials. |
| Correspondence evidence | Manual source/capture metadata, PNG clipboard capture, standard Files (.msg/.eml/PDF/Word/images), retained originals, evidence index hashes, follow-up task creation and optional payment-evidence link. |
| Portable editing | Selected-project .cpcpack, explicit financial inclusion, independent editable copies, stable project UUIDs, recent-copy reopening and return exports. |
| Review/control | Record/file integrity checks, strict package schema and safe paths, explicit difference reports, cached-baseline potential-conflict flags. No automatic merge, sender authentication or access-controlled recipients. |
| Installer | Haluvo LLC company/publisher metadata, existing branded logo, per-user setup, shortcuts/uninstall and optional package association. Still unsigned. |

## Before a public launch

1. **Run the intended office pilot on real Windows devices.** Test an older populated database copy, a second computer, USB/approved transfer, returned edits/conflicts, attached CAD/PDF/Office files, restored backups and the office's actual approval/payment process. Automated fixture tests and CI-native launches are not this pilot.
2. **Choose the supported launch scope and publish it.** A Windows office/field coordination tool can launch within that scope. Do not market it as universal accounting, certified compliance, phone software, collaborative BIM or live multi-user sync.
3. **Code signing and support identity.** Haluvo LLC metadata is not a trusted Windows signature. A publisher certificate/signing workflow, support contact, licensing/privacy terms and a user-approved distribution policy remain business release decisions. No website/address or legal terms are invented here.
4. **Sharing policy.** Packages/local databases are not encrypted. Financial omission is structured-table omission, not redaction of documents or notes. Define trusted recipients, secure transfer and one authoritative editor/version; use the preview. Access roles and automatic merge are not provided. Hashes are integrity evidence, not legal provenance or signatures.
5. **Money scope.** Current registers need reconciliation with actual accounting/approval records. They do not support tax filing, bank feeds, accounting-grade credits/refunds/reversals or authenticated separation of duties.

## Next additions, prioritized by actual customer need

| Priority | Addition | Why it matters |
| --- | --- | --- |
| Next money release | Purchase orders/receiving, invoice-to-PO matching, credit/refund/reversal workflow, schedule-of-values/progress billing and aging | Extend payable control without bypassing reconciliation or double-counting receipts. |
| Next review release | Explicit reviewed-change acceptance, durable three-way baseline management and clear shared-contact conflict handling | Make returning changes into a multi-project office library easier. Until then, copies stay separate and changes are reviewed/manually applied. |
| Optional process packs | Daily logs/photos, qualifications/insurance/license expiry, closeout/warranty/asset handover and document transmittal acknowledgments | Common project-process gaps that should be configurable; requirements must be verified for the project/jurisdiction, not invented. |
| Optional administration | Participant permissions, encryption/key recovery and stronger audit provenance | Important for wider external distribution; local plaintext files cannot enforce cloud-style role security. Never add password/portal-secret storage. |
| Integration later | Accounting CSV mappings and optional approved adapters | Keep financial account/tax identifiers in the appropriate accounting service; current version has no live external-service connections. |

No new agency requirement templates/text were introduced by this work. Existing City/County/Water Board material retains its prior source register and editable Verify items.
