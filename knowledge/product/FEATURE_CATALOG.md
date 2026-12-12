# CineNest implemented feature catalogue

Supplementary product documentation, authorized by CN-PRODUCT-DOCUMENTATION-001 on 2026-10-22. This is not a fifth canonical document or a replacement for the [requirement registry](../execution/requirements.json), [machine feature catalogue](cinenest-feature-catalog.json), [PROJECT](../PROJECT.md), [ARCHITECTURE](../ARCHITECTURE.md), [DESIGN](../DESIGN.md) or [PROGRESS](../PROGRESS.md). [Sinhala user guide](../guides/USER_GUIDE.md). Existing MVP obligations remain intact.

## Verification and classification

Initial records DOC-F001–026 were source-inspected at `24b73caf16eebda1490d0f3552c268d15e024229`; [exact-source CI 39807842759](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) COMPLETED / SUCCESS, attempt 1. That CI verifies the committed software, not physical/commercial acceptance. Existing evidence records include 686 backend and 403 frontend tests; this documentation task does not rerun those suites. Historical real-backend synthetic E2E 24 PASS is bounded campaign evidence, not proof of every current workflow or a new campaign execution.

Feature IDs `DOC-F001` onward are stable documentation identities, not new requirements or backlog IDs. Each record inherits this exact last-verified commit/CI receipt and operational classification: **synthetic/test software; production NOT AUTHORIZED, real banking/identity/admission NOT QUALIFIED**. Demo availability is conditional on an isolated synthetic environment, eligible session, independently authorized permissions and fixtures; no appointments or grants are supplied by this document. Never use real evidence or money.

Implementation status vocabulary: IMPLEMENTED (code exists), VERIFIED (bounded checks passed), PARTIAL (wider requirement remains incomplete), SIMULATED (implemented test behavior), DEFERRED (owner-deferred execution), BLOCKED (unmet prerequisite), NOT_IMPLEMENTED (no implemented capability). These are not formal requirement acceptance states. Records below use PARTIAL for wider MVP scope and SIMULATED for bounded test functions; verification evidence is identified independently.

<a id="doc-f001"></a>
## DOC-F001 — Account session

| Field | Evidence-backed value |
|---|---|
| Category / module | Customer Portal / Identity |
| Intended user | Customer / staff; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Inspect current backend session and explicitly log out of the current session. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/account` |
| Required permissions | authenticated eligible account; server remains authoritative |
| Known limitations | Production registration/provider onboarding is not supplied by this screen. |
| MVP / requirement / test plan | P1-C04 / CN-C02 / T-CN-C02 |
| Automated test evidence | [IdentityIntegrationTest](../../backend/src/test/java/com/cinenest/IdentityIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [session-panel.tsx](../../frontend/components/session-panel.tsx) |
| Screenshot | NOT_CAPTURED in this portable guide; source/tests are evidence, not an invented screenshot |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f002"></a>
## DOC-F002 — Room discovery

| Field | Evidence-backed value |
|---|---|
| Category / module | Cinema Rooms and Packages / Rooms |
| Intended user | Customer; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Filter discoverable rooms by venue, name, capacity and facility; open exact room details. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/rooms` |
| Required permissions | eligible customer; server discovery policy; server remains authoritative |
| Known limitations | Illustrative images do not verify room identity or physical facilities. |
| MVP / requirement / test plan | P2-C04 / CN-C01 / T-CN-C01 |
| Automated test evidence | [RoomsIntegrationTest](../../backend/src/test/java/com/cinenest/RoomsIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [rooms.tsx](../../frontend/components/rooms.tsx) |
| Screenshot | [Browser-fixture screenshot](screenshots/catalog.png); see provenance below |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f003"></a>
## DOC-F003 — Package discovery

| Field | Evidence-backed value |
|---|---|
| Category / module | Cinema Rooms and Packages / Pricing |
| Intended user | Customer; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Read published indicative package choices associated with a selected room. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/rooms/[roomId]` |
| Required permissions | eligible customer; published discovery policy; server remains authoritative |
| Known limitations | Indicative prices are not an accepted quotation; no standalone package route. |
| MVP / requirement / test plan | P2-C02 / CN-A12 / T-CN-A12 |
| Automated test evidence | [PublicationIntegrationTest](../../backend/src/test/java/com/cinenest/PublicationIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [packages.tsx](../../frontend/components/packages.tsx) |
| Screenshot | [Browser-fixture screenshot](screenshots/catalog.png); see provenance below |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f004"></a>
## DOC-F004 — Availability calendar

| Field | Evidence-backed value |
|---|---|
| Category / module | Booking and Availability / Booking / Inventory |
| Intended user | Customer; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Read one-room one-local-day minute-precision inventory; select an available candidate. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/rooms/[roomId]` |
| Required permissions | eligible customer; room visibility; server remains authoritative |
| Known limitations | Advisory only; PENDING_RECONCILIATION is unknown, not available. |
| MVP / requirement / test plan | P3-C02 / CN-C03 / T-CN-C03 |
| Automated test evidence | [InventoryIntegrationTest](../../backend/src/test/java/com/cinenest/InventoryIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#availability-calendar-backend) |
| Source | [customer-calendar.tsx](../../frontend/components/customer-calendar.tsx) |
| Screenshot | NOT_CAPTURED in this portable guide; source/tests are evidence, not an invented screenshot |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f005"></a>

Calendar discovery maps to P3-C02; explicit reservation holds additionally map to P3-C03.

## DOC-F005 — Explicit reservation hold

| Field | Evidence-backed value |
|---|---|
| Category / module | Booking and Availability / Booking / Inventory |
| Intended user | Customer; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Check an interval, explicitly create a temporary hold, refresh or release it. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/rooms/[roomId]` |
| Required permissions | eligible customer; owned hold; server remains authoritative |
| Known limitations | Server expiry/configuration/conflicts remain authoritative; no physical readiness. |
| MVP / requirement / test plan | P3-C03 / CN-C03 / T-CN-C03 |
| Automated test evidence | [InventoryIntegrationTest](../../backend/src/test/java/com/cinenest/InventoryIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [inventory.tsx](../../frontend/components/inventory.tsx) |
| Screenshot | NOT_CAPTURED in this portable guide; source/tests are evidence, not an invented screenshot |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f006"></a>
## DOC-F006 — Quotation and acceptance

| Field | Evidence-backed value |
|---|---|
| Category / module | Booking and Availability / Pricing |
| Intended user | Customer; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Review itemized immutable quote revision and explicitly acknowledge disclosures and accept. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/rooms/[roomId]` |
| Required permissions | eligible customer; owned quote and hold; server remains authoritative |
| Known limitations | Changed/expired quotes require refreshed context; acceptance is not payment or booking confirmation. |
| MVP / requirement / test plan | P3-C01 / CN-C04 / T-CN-C04 |
| Automated test evidence | [QuoteIntegrationTest](../../backend/src/test/java/com/cinenest/QuoteIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [quotes.tsx](../../frontend/components/quotes.tsx) |
| Screenshot | NOT_CAPTURED in this portable guide; source/tests are evidence, not an invented screenshot |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f007"></a>
## DOC-F007 — Synthetic identity verification

| Field | Evidence-backed value |
|---|---|
| Category / module | Guest Registration and Verification / Verification |
| Intended user | Customer / authorized reviewer; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Create consent-bound synthetic request, submit supported test evidence and inspect authoritative review state. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/verification` |
| Required permissions | ownership; staff verification.review; separate verification.evidence.read; server remains authoritative |
| Known limitations | No real identity documents, automatic age proof or physical admission. |
| MVP / requirement / test plan | P4-C03 / CN-C05 / T-CN-C05 |
| Automated test evidence | [VerificationIntegrationTest](../../backend/src/test/java/com/cinenest/VerificationIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [verification.tsx](../../frontend/components/verification.tsx) |
| Screenshot | NOT_CAPTURED in this portable guide; source/tests are evidence, not an invented screenshot |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f008"></a>
## DOC-F008 — Bank request and receipt claim

Backend configuration compatibility update: the two approved Payments policy/instruction boundaries can coexist with the existing local manual-auth synthetic profile. This does not establish a complete manual-auth banking journey; later credit/booking guards and real-money/receipt restrictions remain. [Scope and tests](../PROGRESS.md#payments-profile-compatibility).

| Field | Evidence-backed value |
|---|---|
| Category / module | Payments and Refunds / Payments |
| Intended user | Customer; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Continue from eligible verification, explicitly create a synthetic bank request, submit claim and receipt evidence. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/bank` |
| Required permissions | authenticated owner; protected readiness; server remains authoritative |
| Known limitations | Receipt submission is not independently verified credit; uncertain upload is not READY. |
| MVP / requirement / test plan | P4-C08 / CN-C10 / T-CN-C10 |
| Automated test evidence | [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [bank.tsx](../../frontend/components/bank.tsx) |
| Screenshot | NOT_CAPTURED in this portable guide; source/tests are evidence, not an invented screenshot |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

Current bounded verification update—CN-R1-BOOKING-JOURNEY-E2E-001:real browser/Next/Spring/PostgreSQL pending journey verified,including committed-response timeout→unknown→explicit original-command replay. OPEN/PENDING and UNFUNDED/NOT_CONFIRMED remain distinct;one request/receipt,no premature allocation/booking/access. Application behavior unchanged. [Current evidence and screenshots](../PROGRESS.md#release1-booking-journey);historical source-inspection receipt above retained. Real banking/identity/physical admission remain unqualified.

Current recovery verification—CN-R1-CUSTOMER-BOOKING-RECOVERY-001:existing pending request survives fresh-tab quotation reload and explicit owned-history refresh;hard refresh/lifecycle reload,original-command retry and session/logout denial verified through real stack. No new feature/API or automatic payment. [Evidence](../PROGRESS.md#release1-customer-recovery).

<a id="doc-f009"></a>
## DOC-F009 — Customer booking history and detail

| Field | Evidence-backed value |
|---|---|
| Category / module | Booking and Availability / Booking |
| Intended user | Customer; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Read exact purchased terms, synthetic booking state and booking detail. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/bookings` |
| Required permissions | authenticated owner; server remains authoritative |
| Known limitations | Only SIMULATED_CONFIRMED is synthetic confirmation; pending allocation is not confirmation. |
| MVP / requirement / test plan | P6-C01 / CN-C08 / T-CN-C08 |
| Automated test evidence | [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [customer-bookings.tsx](../../frontend/components/customer-bookings.tsx) |
| Screenshot | NOT_CAPTURED in this portable guide; source/tests are evidence, not an invented screenshot |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f010"></a>
## DOC-F010 — Synthetic guest roster

| Field | Evidence-backed value |
|---|---|
| Category / module | Guest Registration and Verification / Booking |
| Intended user | Customer / authorized staff; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Explicitly register synthetic guests within purchased capacity; staff inspect exact roster. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/bookings/[id]` |
| Required permissions | ownership; staff guest.synthetic.read independently; server remains authoritative |
| Known limitations | Self-declaration proves neither age nor physical admission; no real identity evidence. |
| MVP / requirement / test plan | P4-C03 / BR-08 / T-BR-08 |
| Automated test evidence | [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [guest-roster.tsx](../../frontend/components/guest-roster.tsx) |
| Screenshot | NOT_CAPTURED in this portable guide; source/tests are evidence, not an invented screenshot |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f011"></a>
## DOC-F011 — Booking amendment

| Field | Evidence-backed value |
|---|---|
| Category / module | Booking and Availability / Booking |
| Intended user | Customer; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Review and explicitly accept supported synthetic amendment proposals. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/bookings/[id]` |
| Required permissions | owned booking; current server eligibility; server remains authoritative |
| Known limitations | Bounded amendment support does not establish general cancellation or extension completeness. |
| MVP / requirement / test plan | P6-C01 / CN-C08 / T-CN-C08 |
| Automated test evidence | [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [booking-amendment.tsx](../../frontend/components/booking-amendment.tsx) |
| Screenshot | NOT_CAPTURED in this portable guide; source/tests are evidence, not an invented screenshot |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f012"></a>
## DOC-F012 — Access credential simulator

| Field | Evidence-backed value |
|---|---|
| Category / module | Cinema Access / Access |
| Intended user | Customer / authorized staff; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Inspect protected synthetic access state and perform only explicitly permitted simulator actions. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/access` |
| Required permissions | customer access.synthetic.* command grants; staff access.synthetic.review; server remains authoritative |
| Known limitations | No qualified lock, physical entry or emergency egress integration. Never share secrets/screenshots. |
| MVP / requirement / test plan | P6-C04 / CN-O01 / T-CN-O01 |
| Automated test evidence | [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [access.tsx](../../frontend/components/access.tsx) |
| Screenshot | NOT_CAPTURED in this portable guide; source/tests are evidence, not an invented screenshot |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f013"></a>
## DOC-F013 — Lighting simulator

| Field | Evidence-backed value |
|---|---|
| Category / module | IoT and Room Automation / IoT |
| Intended user | Authorized operations staff; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Inspect registered synthetic devices and explicitly exercise supported lighting command simulation. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/admin/iot` |
| Required permissions | iot.synthetic.read; independent command/simulate/reconcile grants; server remains authoritative |
| Known limitations | ACK is not observed physical device state; no physical control. |
| MVP / requirement / test plan | P8-C01 / CN-O02 / T-CN-O02 |
| Automated test evidence | [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [iot.tsx](../../frontend/components/iot.tsx) |
| Screenshot | NOT_CAPTURED in this portable guide; source/tests are evidence, not an invented screenshot |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f014"></a>
## DOC-F014 — Staff booking administration

| Field | Evidence-backed value |
|---|---|
| Category / module | Admin Dashboard / Booking |
| Intended user | Reception / authorized staff; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Search/page selected-venue bookings and reload exact booking details. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/admin/bookings` |
| Required permissions | booking.synthetic.read at exact venue; server remains authoritative |
| Known limitations | Access/refund/operations/guest sections each require independent permissions. |
| MVP / requirement / test plan | P6-C03 / CN-A02 / T-CN-A02 |
| Automated test evidence | [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [staff-bookings.tsx](../../frontend/components/staff-bookings.tsx) |
| Screenshot | NOT_CAPTURED in this portable guide; source/tests are evidence, not an invented screenshot |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f015"></a>
## DOC-F015 — Booking-linked operations read

| Field | Evidence-backed value |
|---|---|
| Category / module | Staff Operations / Operations |
| Intended user | Authorized operations staff; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Read explicitly booking-linked cases, historical captured revisions and fixed-page hasNext. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/admin/bookings/venues/[venueId]/[booking]` |
| Required permissions | operations.synthetic.read independently; server remains authoritative |
| Known limitations | Room-wide cases are not attributed to booking; empty list is not room readiness. |
| MVP / requirement / test plan | P8-C02 / CN-O03 / T-CN-O03 |
| Automated test evidence | [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [staff-booking-operations.tsx](../../frontend/components/staff-booking-operations.tsx) |
| Screenshot | NOT_CAPTURED in this portable guide; source/tests are evidence, not an invented screenshot |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f016"></a>
## DOC-F016 — Independent bank review

| Field | Evidence-backed value |
|---|---|
| Category / module | Payments and Refunds / Payments |
| Intended user | Finance staff with independent grants; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Review synthetic claims; independently verify synthetic credit and allocate only through permitted explicit commands. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/admin/bank` |
| Required permissions | bank.claim.review; separate evidence/credit/allocate grants; server remains authoritative |
| Known limitations | No real bank integration; duties/grants are separate; evidence review is not credit verification. |
| MVP / requirement / test plan | P4-C08 / CN-A13 / T-CN-A13 |
| Automated test evidence | [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [bank.tsx](../../frontend/components/bank.tsx) |
| Screenshot | NOT_CAPTURED in this portable guide; source/tests are evidence, not an invented screenshot |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f017"></a>
## DOC-F017 — Synthetic refunds

| Field | Evidence-backed value |
|---|---|
| Category / module | Payments and Refunds / Payments |
| Intended user | Customer / independently authorized finance staff; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Inspect obligations and explicit supported review, approval and simulated repayment stages. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/admin/refunds` |
| Required permissions | refund.synthetic.read/review/approve/destination.verify/execute/reconcile separately; server remains authoritative |
| Known limitations | APPROVED is not REPAID; simulated repayment is not real money movement. |
| MVP / requirement / test plan | P6-C05 / CN-A07 / T-CN-A07 |
| Automated test evidence | [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [refunds.tsx](../../frontend/components/refunds.tsx) |
| Screenshot | NOT_CAPTURED in this portable guide; source/tests are evidence, not an invented screenshot |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f018"></a>
## DOC-F018 — Synthetic bank reports and summary

| Field | Evidence-backed value |
|---|---|
| Category / module | Reports and Analytics / Reporting / Payments |
| Intended user | Authorized finance report reader; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Read explicit venue/currency/date synthetic credit/allocation/refund reporting; summary also appears on /admin. Load and Reload both validate the filters before requesting data. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/admin/reports/bank` |
| Required permissions | report.bank.synthetic.read; server remains authoritative |
| Known limitations | No qualified real balance, recognized revenue, export or financial acceptance. |
| MVP / requirement / test plan | P9-C02 / CN-M-BANK-PAYMENT-REVIEW-FINANCES / T-CN-M-BANK-PAYMENT-REVIEW-FINANCES |
| Automated test evidence | [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [bank-report.tsx](../../frontend/components/bank-report.tsx) |
| Screenshot | [Browser-fixture screenshot](screenshots/analytics.png); see provenance below |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f019"></a>
## DOC-F019 — Synthetic Booking Confirmations

| Field | Evidence-backed value |
|---|---|
| Category / module | Reports and Analytics / Reporting / Booking |
| Intended user | Authorized booking report reader; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Count persisted SIMULATED_CONFIRMED bookings by confirmed_at, daily venue-local buckets and current-room distribution. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/admin` |
| Required permissions | report.booking.synthetic.read; server remains authoritative |
| Known limitations | 31 local days maximum; latest revision room attribution; cancellation NOT_AVAILABLE; not session-start popularity. |
| MVP / requirement / test plan | P9-C02 / CN-M-BOOKING-STATISTICS / T-CN-M-BOOKING-STATISTICS |
| Automated test evidence | [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [booking-confirmations.tsx](../../frontend/components/booking-confirmations.tsx) |
| Screenshot | [Browser-fixture screenshot](screenshots/analytics.png); see provenance below |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f020"></a>
## DOC-F020 — Turnover and incident records

| Field | Evidence-backed value |
|---|---|
| Category / module | Staff Operations / Operations |
| Intended user | Authorized operations staff; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Load queue; explicitly create synthetic case, assign, record supported checklists/exceptions and review. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/admin/operations` |
| Required permissions | operations.synthetic.read; assign/record/review independently; server remains authoritative |
| Known limitations | occupancy UNKNOWN; readiness UNVERIFIED; inventory unchanged; no physical cleaning proof. |
| MVP / requirement / test plan | P8-C02 / CN-O03 / T-CN-O03 |
| Automated test evidence | [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [operations.tsx](../../frontend/components/operations.tsx) |
| Screenshot | [Browser-fixture screenshot](screenshots/operations.png); see provenance below |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f021"></a>
## DOC-F021 — Maintenance impact preview

| Field | Evidence-backed value |
|---|---|
| Category / module | Staff Operations / Booking / Inventory |
| Intended user | Independently authorized inventory reader; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Explicitly inspect exact room/local interval conflicts and completeness. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/admin/operations` |
| Required permissions | inventory.read independently; server remains authoritative |
| Known limitations | Read only; no canClose, reopening approval, roomReady or safeToEnter; fail closed above completeness boundary. |
| MVP / requirement / test plan | P2-C01 / CN-A03 / T-CN-A03 |
| Automated test evidence | [InventoryIntegrationTest](../../backend/src/test/java/com/cinenest/InventoryIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [maintenance-impact.tsx](../../frontend/components/maintenance-impact.tsx) |
| Screenshot | [Browser-fixture screenshot](screenshots/operations.png); see provenance below |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f022"></a>
## DOC-F022 — Account and audit reads

| Field | Evidence-backed value |
|---|---|
| Category / module | Identity and Security / Identity |
| Intended user | Independently authorized staff; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Load venue-scoped sanitized account and audit records. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/admin/accounts` |
| Required permissions | account.read; audit.account.read independently; server remains authoritative |
| Known limitations | No general account provisioning, role assignment or automatic administrator authority. |
| MVP / requirement / test plan | P9-C01 / CN-A06 / T-CN-A06 |
| Automated test evidence | [AdminReadIntegrationTest](../../backend/src/test/java/com/cinenest/AdminReadIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [admin-reads.tsx](../../frontend/components/admin-reads.tsx) |
| Screenshot | [Browser-fixture screenshot](screenshots/grants.png); see provenance below |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f023"></a>
## DOC-F023 — Managed grant inspection

| Field | Evidence-backed value |
|---|---|
| Category / module | Identity and Security / Identity |
| Intended user | Independently authorized grant inspector; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Read booking.synthetic.read and guest.synthetic.read subset with signed pagination and mandatory auditing. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/admin/accounts` |
| Required permissions | identity.grant.read at exact venue; server remains authoritative |
| Known limitations | Actual inspection assignments UNASSIGNED; bootstrap/delegation DISABLED; no assign/approve/revoke controls. |
| MVP / requirement / test plan | P9-C04 / CN-NFR-02 / T-CN-NFR-02 |
| Automated test evidence | [ManagedGrantReadIntegrationTest](../../backend/src/test/java/com/cinenest/ManagedGrantReadIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [managed-grant-inspection.tsx](../../frontend/components/managed-grant-inspection.tsx) |
| Screenshot | [Browser-fixture screenshot](screenshots/grants.png); see provenance below |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f024"></a>
## DOC-F024 — Inbox and synthetic delivery queue

| Field | Evidence-backed value |
|---|---|
| Category / module | Notifications / Notifications |
| Intended user | Customer / authorized staff; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Read inbox; mark read explicitly; inspect synthetic delivery attempts and permitted recovery. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/notifications` |
| Required permissions | own notification.read; notification.admin.read and separate queue-command grants; server remains authoritative |
| Known limitations | Live SMS/email disabled; synthetic delivery is not real customer notification. |
| MVP / requirement / test plan | P7-C03 / CN-C07 / T-CN-C07 |
| Automated test evidence | [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [notifications.tsx](../../frontend/components/notifications.tsx) |
| Screenshot | NOT_CAPTURED in this portable guide; source/tests are evidence, not an invented screenshot |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f025"></a>
## DOC-F025 — Venue and room configuration

| Field | Evidence-backed value |
|---|---|
| Category / module | System Administration / Rooms |
| Intended user | Venue manager with exact grants; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Read and explicitly edit authorized venue/room configuration. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/admin/rooms` |
| Required permissions | venue.read/write; room.read/write separately; server remains authoritative |
| Known limitations | Configuration is not proof of physical capacity, facility health or readiness. |
| MVP / requirement / test plan | P2-C01 / CN-A03 / T-CN-A03 |
| Automated test evidence | [RoomsIntegrationTest](../../backend/src/test/java/com/cinenest/RoomsIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [rooms.tsx](../../frontend/components/rooms.tsx) |
| Screenshot | [Browser-fixture screenshot](screenshots/catalog.png); see provenance below |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

<a id="doc-f026"></a>
## DOC-F026 — Package drafts and publication

| Field | Evidence-backed value |
|---|---|
| Category / module | System Administration / Pricing |
| Intended user | Package editor / independent publisher; descriptive training grouping, never an automatic role grant |
| Description / available functionality | Manage draft/version comparisons, publication review and explicit supported publish/deactivate commands. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic-test software only; not production-qualified |
| Demo availability | CONDITIONAL on isolated fixtures, session and exact permissions; no automatic provisioning |
| Route | `/admin/settings/packages` |
| Required permissions | package.read/edit/publish/deactivate separately; server remains authoritative |
| Known limitations | Independent publication rules and immutable purchased terms remain authoritative. |
| MVP / requirement / test plan | P2-C02 / CN-A12 / T-CN-A12 |
| Automated test evidence | [PublicationIntegrationTest](../../backend/src/test/java/com/cinenest/PublicationIntegrationTest.java); suite evidence in [PROGRESS](../PROGRESS.md#synthetic-booking-confirmation-report) |
| Source | [publications.tsx](../../frontend/components/publications.tsx) |
| Screenshot | NOT_CAPTURED in this portable guide; source/tests are evidence, not an invented screenshot |
| Last verified commit / CI | `24b73caf16eebda1490d0f3552c268d15e024229` / [39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759) |

## Unavailable or deferred capabilities

| Existing scope | Current truth |
|---|---|
| CN-C09 / CN-A09 loyalty, referrals, promotions | DEFERRED execution by owner; requirements and future acceptance obligations preserved |
| PayHere and commercial gateway | DEFERRED / BLOCKED; no live payment instructions |
| CN-M-POPULAR-TIME-SLOTS | PARTIAL; approved fixed hourly synthetic metric implemented; configured business bands/full acceptance outstanding |
| Full revenue/utilization/device analytics and exports | PARTIAL overall analytics; unimplemented measures must not display invented values |
| Grant assignment/approval/revocation administration | NOT_IMPLEMENTED commands; read capability is not delegation authority |
| Maintenance closure/reopening | NOT_IMPLEMENTED command scope; impact preview grants no closure authority |
| Production recovery / CN-NFR-04 | BLOCKED qualification; NOT_VERIFIED / NOT_ACCEPTED |

## CUSTOMER DEMONSTRATION OVERVIEW

CineNest supports private-cinema discovery and an explicitly controlled synthetic booking journey. AVAILABLE IN SOFTWARE: room/package discovery, inventory observations, holds, immutable quote review, protected booking history and scoped staff reads. SYNTHETIC DEMONSTRATION ONLY: identity evidence review, bank claims/credit allocation, SIMULATED_CONFIRMED bookings, guest registration, refund attempts, access and lighting simulators, turnover records, notification delivery and reports.

Customer sequence: discover room → inspect calendar/date and duration → explicitly check and create hold → choose supported package/quote → explicitly accept exact revision → consent and synthetic verification → eligible bank request → explicit claim/receipt → independent authorized synthetic review/credit/allocation → protected simulated booking/history. Each server gate can stop continuation. No automatic financial or identity action is implied by navigation.

Staff can inspect exact venue bookings and independently permitted roster/access/refund/operations context. Managers can manage configured rooms and package drafts/publications within granted scope. Administration supplies protected account/audit/grant-subset reads, not automatic grant administration. Reporting supplies synthetic bank summaries, confirmation-time statistics and [Popular Reserved Session Start Times](#doc-f027). These are bounded synthetic measures, not actual revenue or physical occupancy.

REQUIRES LIVE INTEGRATION: real bank/provider qualification, real identity processing, live SMS/email, physical access/devices and production disaster recovery. NOT YET IMPLEMENTED: the missing/deferred scope above and remaining registered MVP obligations. Demonstrating software neither holds D0–D6 nor supplies customer acceptance. P9-C02 remains unchecked.

## Screenshot provenance and coverage

The four images below were visually inspected during this task and copied byte-for-byte from existing local evidence; no screenshot was generated or altered. They are browser-test captures with synthetic fixture values, not production data, a new live demonstration or proof of real-backend integration. They predate this documentation commit; screen-specific freshness is limited to the recorded source/capture lineage. Features without a matching capture explicitly say NOT_CAPTURED.

- [catalog browser-fixture screenshot](screenshots/catalog.png): original `.cache/room-browser/catalog.png`; SHA-256 `4b1e661bfcd1698380978c5816ab9458ee25d9b8fa6d5d5dc7c5821dcdc0e51f`.
- [analytics browser-fixture screenshot](screenshots/analytics.png): original `.cache/booking-confirmations/after/1280.png`; SHA-256 `683c39bf5895f8f2870cd6517de7c4f5c94c398fd49a500b226e678275f89391`.
- [operations browser-fixture screenshot](screenshots/operations.png): original `.cache/operations-375.png`; SHA-256 `4da2255fa9a602778bb05fda9041f89ad1a5ca10297ac34ae7c0344f176dae88`.
- [grants browser-fixture screenshot](screenshots/grants.png): original `.cache/grant-inspection/after/results-1280.png`; SHA-256 `5b6ad59619588dd97c6574e207f6d3f25b81bcfdaed8360d92303f250c62e596`.

Approved design mockups (visual direction only, not implemented-function evidence): [Admin Mockup](../CineNest%20Cinema%20Admin%20Dashboard%20Mockup-1.png), [Dashboard Showcase](../CineNest%20Cinema%20Dashboard%20Showcase-2.png), [Customer Booking](../CineNest%20Private%20Cinema%20Booking%20UI.png). Mockup prices, customer examples, PINs, devices and charts must never be taught as actual product facts.

## Maintenance

For every user-visible change, review this catalogue and the corresponding guide workflow; update affected facts, source/test/screenshot references and exact source/CI evidence in the same bounded change set. Preserve historical evidence and synthetic/live distinctions. Backend-only changes update the catalogue when capability or restrictions change. New ideas belong in [FUTURE_FEATURES](../backlog/FUTURE_FEATURES.md), not here as implemented features. The four canonical owners retain policy/architecture/design/status authority.

<a id="doc-f027"></a>
## DOC-F027 — Popular Reserved Session Start Times

| Field | Evidence-backed value |
|---|---|
| Category / module | Reports and Analytics / Reporting and Booking |
| Intended user | Independently authorized venue reporting staff; job titles confer no authority |
| Description / available functionality | Explicitly load a source-backed distribution of synthetic reserved starting hours from latest committed purchased booking revisions;24 local-hour bands and an equivalent table. The Synthetic reservations column sorts the validated counts in either direction, with ties ordered by local hour. The chart stays chronological. Load and Retry both validate the required filters before requesting data. |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / synthetic test data;not attendance,occupancy,revenue or physical readiness |
| Demo availability | CONDITIONAL on authorized isolated synthetic fixtures/session;no grants assigned |
| Route | /admin;GET /api/admin/venues/{venueId}/reports/synthetic-popular-session-starts |
| Required permissions | Current eligible exact-venue member with report.booking.synthetic.read;fresh authorization after durable read audit |
| Known limitations | 31 local days;fixed hourly bands;latest purchased room and current venue timezone;no historical reconstruction;configured business bands outstanding |
| MVP / requirement / test plan | P9-C02 / CN-M-POPULAR-TIME-SLOTS / T-CN-M-POPULAR-TIME-SLOTS |
| Automated test evidence | [PostgreSQL cases](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java),[architecture](../../backend/src/test/java/com/cinenest/PopularSessionStartsArchitectureTest.java),[frontend](../../frontend/tests/popular-slots.test.mjs),[intercepted browser](../../frontend/tests/popular-slots-browser.mjs) |
| Source | [Public port](../../backend/src/main/java/com/cinenest/booking/PopularSessionStarts.java),[Booking adapter](../../backend/src/main/java/com/cinenest/booking/internal/PopularSessionStartsAdapter.java),[Reporting controller](../../backend/src/main/java/com/cinenest/reporting/internal/PopularSessionStartsController.java),[UI](../../frontend/components/popular-slots.tsx) |
| Screenshot | [375px](screenshots/popular-375.png),[768px](screenshots/popular-768.png),[1280px](screenshots/popular-1280.png);actual intercepted synthetic browser captures,not live operational evidence |
| Last verified commit / CI | New feature overrides initial catalogue default:local tested worktree based on338db745371a64c10845eee334d2d6a7104b1e6a;publication commit is this record's Git history;new exact-source CI PENDING until independently confirmed |

[Policy and actual verification](../PROGRESS.md#popular-session-starts). This existing MVP feature consumes no FF ID and closes no criterion.

<a id="doc-f028"></a>
## DOC-F028 — Synthetic pre-start booking cancellation

| Field | Evidence-backed value |
|---|---|
| Category / module | Booking and Refunds / Booking, Payments, Access, Identity, Notifications |
| Intended user | Eligible booking owner or independently authorized exact-venue staff |
| Description / available functionality | Explicit pre-start cancellation only with never-issued credentials,known reconciled synthetic funding and no pending amendment;source-linked100% allocated principal reservation and current purchased-block release |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED / no real repayment,physical vacancy or commercial acceptance |
| Demo availability | CONDITIONAL customer/staff booking-detail panels and backend;eligible session/exact permissions required;no grants assigned |
| Route | /bookings/[id] and /admin/bookings/venues/[venue]/[booking];GET /api/bookings/{bookingId}/cancellation;POST /api/bookings/{bookingId}/cancellations;matching exact-venue staff routes |
| Required permissions | Eligible owner;or exact-venue current eligible member with independent booking.synthetic.cancel;no implicit admin bypass |
| Known limitations | Reject started,ever-issued,amendment-pending or financially uncertain bookings;RESERVED_REVIEW_REQUIRED is not refund approval/execution/settlement;original allocations remain unavailable for spending |
| MVP / requirement / test plan | P6-C01 / CN-C08 / T-CN-C08 |
| Automated test evidence | [Frontend/proxy](../../frontend/tests/booking-cancellation.test.mjs),[intercepted browser](../../frontend/tests/booking-cancellation-browser.mjs),[PostgreSQL cases](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java),[architecture](../../backend/src/test/java/com/cinenest/CancellationArchitectureTest.java),[real-backend browser harness](../../frontend/tests/synthetic-e2e.mjs) and [live synthetic results](../PROGRESS.md#cancellation-real-backend-journey) |
| Source | [UI](../../frontend/components/booking-cancellation.tsx),[strict proxy](../../frontend/lib/booking-cancellation-backend.ts),[Booking service](../../backend/src/main/java/com/cinenest/booking/internal/CancellationService.java),[Payments adapter](../../backend/src/main/java/com/cinenest/payments/internal/CancellationFundingAdapter.java),[V24](../../backend/src/main/resources/db/migration/V24__synthetic_booking_cancellation.sql) |
| Screenshot | [Customer375](screenshots/cancellation-after-customer-375.png),[768](screenshots/cancellation-after-customer-768.png),[1280](screenshots/cancellation-after-customer-1280.png);[Staff375](screenshots/cancellation-after-staff-375.png),[768](screenshots/cancellation-after-staff-768.png),[1280](screenshots/cancellation-after-staff-1280.png);actual intercepted browser captures |
| Last verified commit / CI | Backend4b3ac401f510e97b4a21821530938e48fa8f0a20/CI39904035164 SUCCESS;frontend checkpoint based on that baseline;publication commit=this record's Git history;new exact-source CI PENDING |

[Actual verification and remaining obligations](../PROGRESS.md#synthetic-cancellation-frontend). Additional mappings:P6-C04/C05/C06,CN-A02/CN-O01/CN-A07/BR-10/BP-AC12 and their existing full plans. Existing MVP feature;no FF ID or criterion closure.

Current guard clarification: cancellation rejects an unresolved persisted ACTIVE extension reservation; expiry alone does not prove committed release. No refund settlement or physical clearance follows from cancellation.

<a id="doc-f029"></a>
## DOC-F029 — Synthetic owner extension eligibility and additional-price preview

| Field | Implemented boundary |
|---|---|
| Implementation status | PARTIAL |
| Category / module | Booking extensions / Booking, Pricing, Identity, Rooms, Access |
| Intended user | Current eligible booking owner only |
| Description / available functionality | Protected eligibility and exact frozen-term additional-price preview, with current booking context and labelled calculated end |
| Operational classification | SIMULATED;no real money or physical readiness |
| Demo availability | CONDITIONAL synthetic backend and customer preview UI |
| Required permissions | Authenticated eligible exact owner;no new staff capability or grants |
| Known limitations | Revision1/lifecycle0,pre-start,never-issued,no pending amendment;no reservation,funding or commit |
| Screenshot | Local before/after375/768/1280 screenshots;[evidence](../PROGRESS.md#extension-preview-frontend) |
| Routes | GET /api/bookings/{bookingId}/extension-eligibility;POST /api/bookings/{bookingId}/extension-quotes |
| Authority | Current eligible owner;synthetic confirmed revision1/lifecycle0,pre-start,no pending amendment,no credential ever issued |
| Capability | Frozen purchased whole-unit exact LKR additional-price preview;no duplicated base/guests/add-ons;no current-price substitution |
| UI availability | Existing customer booking detail:explicit Check Extension Options and Preview Additional Price;strict authenticated GET/CSRF POST proxies;no staff controls |
| Truth | Indicative synthetic extension preview.No additional time reserved,no payment requested,booking unchanged;occupancy UNKNOWN/readiness UNVERIFIED |
| Source | [Booking](../../backend/src/main/java/com/cinenest/booking/internal/ExtensionPreviewService.java),[Pricing](../../backend/src/main/java/com/cinenest/pricing/internal/ExtensionPricingAdapter.java) |
| Automated test evidence | [PostgreSQL](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java),[pure price](../../backend/src/test/java/com/cinenest/pricing/internal/ExtensionPricingTest.java),[architecture](../../backend/src/test/java/com/cinenest/ExtensionPreviewArchitectureTest.java) |
| MVP / requirement / test plan | P6-C03 / CN-A02 / T-CN-A02 |
| Last verified commit / CI | [Current verification](../PROGRESS.md#extension-preview);baseline030acef6177756e5f937d098d49323b1335b350f/CI39911829949 SUCCESS;customer UI baseline7a598de5e50a91b527cb76c67765fb09318c91b6/CI40010655685 SUCCESS;successor CI PENDING |

No extension hold,additional funding,refund,revision,credential,device or notification action;no commercial/physical acceptance.

Backend preview does not check competing blocking inventory or provide total price/expiry/proposed-end timestamp. The UI discloses these limits;calculated end is an elapsed-minute display,not a reservation. [Frontend](../../frontend/components/booking-extension-preview.tsx),[proxy](../../frontend/lib/extension-preview-backend.ts),[focused tests](../../frontend/tests/extension-preview.test.mjs).

<a id="doc-f030"></a>
## DOC-F030 — Synthetic customer extension inventory reservation

| Field | Implemented boundary |
|---|---|
| Category / module | Booking extensions / Booking,Identity,Rooms,Pricing,Access |
| Intended user | Current eligible booking owner only |
| Description / available functionality | Explicit durable temporary [B,B') extension coverage;600-second validity clipped to original start;protected status and withdrawal;audited expiry/invalidation |
| Implementation status | PARTIAL |
| Operational classification | SIMULATED;no funding,purchased extension commitment or physical readiness |
| Demo availability | CONDITIONAL synthetic backend and customer frontend;explicit approved server configuration required |
| Required permissions | Eligible owner,current session,revision1/lifecycle0,pre-start,never-issued,no pending amendment;no new staff permission/grant |
| Known limitations |5 creation attempts/rolling60s across owner bookings/venues;all non-replay eligible attempts count;verified committed replay free,no renewal;429 over budget. Pending reservation blocks conflicting booking changes. No payment/commit/credential/device/notification changes |
| Route | POST /api/bookings/{bookingId}/extension-reservations;GET .../{reservationId};POST .../{reservationId}/withdrawals |
| MVP / requirement / test plan | P6-C02 / CN-A02 / T-CN-A02 |
| Automated test evidence | [PostgreSQL](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java),[architecture](../../backend/src/test/java/com/cinenest/ExtensionReservationArchitectureTest.java) |
| Source | [Service](../../backend/src/main/java/com/cinenest/booking/internal/ExtensionReservationService.java),[worker](../../backend/src/main/java/com/cinenest/booking/internal/ExtensionReservationWorker.java),[V25](../../backend/src/main/resources/db/migration/V25__synthetic_extension_reservations.sql) |
| Screenshot | Before/after375/768/1280 intercepted-browser screenshots;[evidence](../PROGRESS.md#extension-reservation-frontend) |
| Last verified commit / CI | Current source a5f167971ac7f5688c400fa1bc25801a8295cc39/[CI40084047467 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/40084047467);[frontend evidence](../PROGRESS.md#extension-reservation-frontend). Earlier651a37b/CI39983888347 FAILURE is a historical checkpoint retained in [governance recovery](../PROGRESS.md#ci-empty-diff-recovery),not current qualification |

Original booking and purchased revision remain unchanged;temporary coverage is not permission to occupy or extend the session. Existing full requirements and financial/physical acceptance remain open.

CN-EXTENSION-CONTEXT-PORT-001 adds an internal typed owner reservation observation to DOC-F030 using its existing protected GET/audit path. No new customer control or API route;no payment request,matching,allocation or extension commitment. Caller transaction and current owner eligibility are required. [Evidence](../PROGRESS.md#extension-context-port).


CN-EXTENSION-RESERVATION-RECOVERY-READ-001 extends DOC-F030 backend capability with authenticated owner-only GET /api/bookings/{bookingId}/extension-reservations/commands/{commandKey}. A committed CREATE receipt resolves the opaque reservationId;existing status GET remains authoritative. Missing receipt is unresolved,not proof of failure. No replay,creation,renewal,withdrawal,funding or purchase change. Historical recovery-only checkpoint:frontend reservation workflow was PENDING;[contract](../ARCHITECTURE.md#extension-reservation-recovery),[tests/evidence](../PROGRESS.md#extension-reservation-recovery).


CN-EXTENSION-RESERVATION-FE-001 adds owner-only customer booking-detail Review/Reserve Extension Time,authoritative status,refresh/revisit command recovery and explicit withdrawal. Current configuration is read from existing calendar;CREATE remains final inventory authority. References only in account-scoped session storage;no financial/identity payload. Recovery404 remains UNKNOWN;no automatic replacement/renewal or paid extension. Four strict authenticated GET/CSRF POST proxies reuse existing routes. [UI](../../frontend/components/extension-reservation.tsx),[transport](../../frontend/lib/extension-reservation.ts),[tests](../../frontend/tests/extension-reservation.test.mjs),[browser fixtures](../../frontend/tests/extension-reservation-browser.mjs),[current evidence](../PROGRESS.md#extension-reservation-frontend). Wider funding/commit/physical scope remains unimplemented/unqualified.

DOC-F029/DOC-F030 verification update (CN-E2E-EXTENSION-RESERVATION-001):actual browser/Next.js/Spring Boot/PostgreSQL preview,temporary reservation,status,original-command recovery and withdrawal verified in the32-PASS synthetic campaign. Current owner/session,CSRF,conflict/expiry and unchanged purchase/finance/access behavior verified. This does not enable funding,paid extension,PIN changes or physical admission. [Source-backed evidence](../PROGRESS.md#extension-reservation-e2e).

<a id="doc-f031"></a>
## DOC-F031 — Protected staging bank instruction inspection

| Field | Implemented boundary |
|---|---|
| Implementation status | PARTIAL |
| Category / module | Bank instruction inspection / Payments, Identity |
| Intended user | Independently authorized staging venue staff |
| Description / available functionality | Exact immutable instruction revision and request-bound read;explicit load/retry/clear |
| Operational classification | SIMULATED / non-payable staging software |
| Demo availability | CONDITIONAL isolated fixtures and independently authorized test session |
| Required permissions | bank.instructions.read plus current membership;request reads additionally require existing bank.claim.review and bank.evidence.read |
| Known limitations | No real account,publication,collection,grants or commercial qualification |
| Automated test evidence | [PostgreSQL](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java),[frontend](../../frontend/tests/bank-instructions.test.mjs) |
| Source | [Backend](../../backend/src/main/java/com/cinenest/payments/internal/BankInstructions.java),[panel](../../frontend/components/bank-instructions.tsx) |
| Screenshot | Local375/768/1280 before/after evidence;hashes in existing execution receipt;not portable committed images |
| MVP / requirement / test plan | P4-C04 / CN-C10 / T-CN-C10 |
| Last verified commit / CI | Baseline46bf621/CI40185148738 SUCCESS;new exact-source publication CI PENDING |

PARTIAL wider MVP;implemented bounded non-payable staging software only. Existing /admin/bank offers explicit exact revision/request lookup,version/effective/approval/observation metadata and safe errors/retry;no real account details. Requires current membership/exact-venue bank.instructions.read;request reads additionally preserve bank.claim.review,bank.evidence.read and no-own-review rules. New synthetic requests bind atomically only when feature enabled;old requests are not backfilled. No grant assignments,publication,collection or commercial acceptance. Requirements CN-C10/BP-AC06/BP-AC09;tests T-CN-C10/T-BP-AC06/T-BP-AC09 remain formally unchanged. Source:backend BankInstructions/InstructionRepository/FixedInstructionResolver,frontend bank-instructions panel/proxy and V26. [Actual tests/screenshots/CI boundary](../PROGRESS.md#staging-bank-instructions). Source checkpoint baseline46bf621;successor exact-sourceCI pending until separately verified. Real receiving accounts/privacy/provider/finance/launch gates remain blocked.

DOC-F031 verification update: CN-R1-BANK-INSTRUCTIONS-E2E-001 supplies13 real-stack non-payable scenarios;see [actual evidence](../PROGRESS.md#bank-instructions-real-stack-e2e). No commercial/account-publication or grant authority added;PARTIAL operational classification unchanged.


## Local receipt adapter qualification
Developer-only synthetic/security-test storage/scanner harness verified with actual local containers;not a customer feature,real receipt intake or AWS qualification. Existing synthetic bank flow unchanged. [Evidence](../PROGRESS.md#local-receipt-qualification).


## Local synthetic receipt runtime integration
Existing synthetic receipt APIs can be exercised with opt-in local SeaweedFS and real ClamAV adapters. Closed fixtures only;quarantine,protected previews,audit and authoritative status remain. Developer-only qualification,not real receipt/bank acceptance. [Evidence](../PROGRESS.md#local-receipt-integration).


## Disabled receipt admission qualification utilities
Developer-only default-DENY policy and bounded PNG/JPEG validation are verified with fresh official28165 signatures and actual private local storage/Unix-socket scanning.3new and17retained named container checks PASS. No new customer feature,real receipts,permissions or financial capability. Existing synthetic fixture admission remains unchanged. [Evidence and limits](../PROGRESS.md#receipt-admission-qualification).


## Generic Smart Lock contract — developer-only S1
Access-owned typed SmartLock port and network-free test-source adapter establish a hardware-independent contract only. No customer capability or real lock compatibility is enabled. Existing synthetic access remains unchanged. CN-C07/CN-O01/CN-O04/BR-09 remain partially implemented beyond this slice;physical PIN,readback,re-entry,offline expiry,check-in and egress qualification remain blocked. [Evidence](../PROGRESS.md#generic-smart-lock-s1).


### Inactive Smart Lock Device Registry — qualification-only administration
CN-R1-LOCK-ADAPTER-001 now has an explicitly authorized,disabled-by-default IoT registry foundation. Independently venue-authorized registration,list,detail and immutable revision reads admit only closed synthetic qualification references. Duplicate-safe commands,immutable receipts/history and mandatory protected-read audit preserve recovery and authorization. Registration does not prove compatibility,assignment,health,installation or physical readiness. Hardware Management M1 now supplies /admin/hardware on the existing Admin shell: synthetic metadata registration, exact-venue registry/detail/revision reads and exact-room qualification assignments through existing APIs. Read, register and assignment authority remain independent. Other device categories, connection/compatibility tests and activation are unavailable; no customer screen,Tuya network transport,real PIN,device command,grant assignment or customer access is enabled. Existing synthetic lighting and Access workflows remain unchanged. [Policy](../PROJECT.md#lock-registry-foundation);[evidence](../PROGRESS.md#lock-registry-foundation). [M1 qualification](../PROGRESS.md#hardware-management-m1-publication) records436offline PASS, unexecuted live browser/PG checks and pending Owner/independent/physical acceptance; [workflow](../guides/USER_GUIDE.md#hardware-management-m1).


### Customer website local preview and authentication gaps — 2026-10-26
Existing customer homepage/room discovery and admin navigation/room/package screens are inspectable at local3000 using the approved launcher and real Spring/PostgreSQL backend. Empty isolated catalog/default protected-denial states are not a fabricated booking or authorized management demo. Account currently shows only the minimum backend session representation;manual registration,verification/password recovery,editable name/phone,liveGoogle/Facebook and banner management are requested/prepared,not implemented or provider-qualified. Current owner direction changes priority only;future B–G changes require separate admission. [Current evidence and bounded units](../PROGRESS.md#customer-website-preview);[local inspection guide](../guides/USER_GUIDE.md#local-customer-admin-preview).


<a id="local-customer-auth"></a>
## Current bounded capability — local customer authentication
CN-R1-CUSTOMER-AUTH-001 implements local synthetic-only registration and email/password login through /register,/login and existing /account. Only example.test addresses;private test-outbox ownership verification precedes login. Passwords are versioned PBKDF2 hashes;current eligibility,CSRF,rate limits,secure JDBC sessions,logout and mandatory audit apply. Google/Facebook,recovery,profile edits,real email and production onboarding are unavailable. Registration supplies no staff grants,banking/booking confirmation or physical access. This dated implemented-capability overlay supersedes earlier manual-auth-not-implemented descriptions only within the approved local scope. Exact tests/CI and limitations:[PROGRESS](../PROGRESS.md#local-customer-auth),status.json manualCustomerAuth. Existing DOC-F IDs,92requirements and formal acceptance unchanged.


<a id="google-sso-s1"></a>
## Google OIDC contract S1 — not live Google Login
Existing manual registration/login remain. A disabled-by-default,local synthetic S1 adds shared-session Google-named OIDC protocol integration for already associated eligible synthetic subjects. Test mode visibly says simulated provider;unknown subjects cannot register/link/merge through email. Tokens/secrets are not account DTOs. No operational association writes,new grants,migration or production activation. Facebook remains unavailable. Real Google is BLOCKED_PROVIDER until owner configuration and separately authorized qualification. [Evidence](../PROGRESS.md#google-sso-s1);existing DOC-F/requirement identities and acceptance unchanged.


<a id="google-sso-s2a"></a>
### Google adapter — S2-A software boundary only
Identity now supports a separate default-disabled live Google qualification configuration,strict discovery/endpoints,private backend secret resolution and existing associated-account sessions. Both live execution gates remain disabled;the UI can truthfully show configured/unqualified without offering login. Offline provider-contract/real-stack tests are software evidence only;actual Google login,customer admission/linking and production remain unqualified. Manual email/password and S1 synthetic regression coverage retained. [Implementation evidence](../PROGRESS.md#google-sso-s2a).


### Facebook Login — S1 synthetic-only overlay (2026-10-28)

CN-R1-FACEBOOK-SSO-001 implements a disabled-by-default local Facebook-shaped Web Login fixture adapter for pre-associated eligible synthetic accounts. Existing manual/Google/JDBC sessions remain. No account creation,email merging,linking,grants,migration or real Meta authentication. This dated overlay supersedes earlier Facebook-unavailable descriptions only when the isolated fixture is explicitly configured;default remains unavailable. FF-0001 remains incomplete for live-provider scope. [Evidence](../PROGRESS.md#facebook-sso-s1),[operator guide](../guides/USER_GUIDE.md#facebook-sso-s1). Requirement/DOC-F IDs and acceptance unchanged.


### Facebook S2-A — configured adapter,live execution disabled

Disabled-by-default Meta live-provider boundary implemented under explicit S2-A authority. Existing S1/manual/Google/session behavior preserved. Configured UI is not provider qualification;no real Meta account login,new-account/linking/grant/migration or production admission. [Evidence](../PROGRESS.md#facebook-sso-s2a),[guide](../guides/USER_GUIDE.md#facebook-sso-s2a). Existing feature/requirement identities and acceptance unchanged.


### Local HTTPS authentication compatibility
Development-only https://localhost:4443 ingress supports existing authentication qualification without public exposure or provider activation. Manual/JDBC behavior and synthetic-provider contracts remain the same;real Meta callback acceptance and live execution are separate gates. [Configuration](../ARCHITECTURE.md#local-https-ingress),[actual evidence](../PROGRESS.md#local-https-ingress).


### Local own customer profile (CN-R1-CUSTOMER-PROFILE-001)

In an explicitly enabled isolated local-synthetic environment, an eligible signed-in customer can read their profile and edit full name/optional unverified phone with conflict protection. Existing verified email, account status, ID and provider types are read-only. Existing session/logout and Booking-owned history are reused. No linking, eligibility changes, real-customer admission or new permissions. [Policy](../PROJECT.md#local-customer-profile), [contract](../ARCHITECTURE.md#local-customer-profile), [evidence](../PROGRESS.md#local-customer-profile).


<a id="admin-advertising-s1"></a>

### Local Admin Advertising S1 — CN-R1-ADMIN-ADVERTISING-001 / FF-0002

Existing Rooms module now supports explicitly enabled local synthetic venue-banner drafts, edits, fixed illustrations, schedules/order, protected preview, independent publishing/unpublishing, revision history and live homepage rendering. Existing manual/Google/Facebook software and financial workflows are unchanged; Facebook qualification stays HOLD. Production publishing/grants, uploads/cloud media and discounts remain excluded. This bounded result supersedes earlier not-implemented preview statements only for S1; no original requirement or formal acceptance is closed. [Evidence](../PROGRESS.md#admin-advertising-s1), [guide](../guides/USER_GUIDE.md#admin-advertising-s1).


Owner-interactive local UAT is confirmed on2026-10-29 for draft privacy, independent publishing, homepage visibility, unpublishing and retained revision history; this is bounded local confirmation, not formal MVP or production acceptance. [Owner UAT evidence](../PROGRESS.md#admin-advertising-s1).


Advertising public-media Unit A is an authorized backend-only qualification workstream,not an available customer/Admin upload feature. Rooms storage-port/test-adapter source passes the bounded local native-version/integrity/isolation/recovery/cleanup qualification;publication is pending source validation and exact-source CI. Existing fixed-illustration Advertising S1 and owner UAT remain unchanged;no public media delivery or production admission. See [scope](../PROJECT.md#advertising-media-unit-a) and [actual results](../PROGRESS.md#advertising-media-unit-a). Existing User Guide workflows require no new steps for this private test-only boundary.


### Local synthetic Room Blocking — CN-R1-ROOM-BLOCK-CONTRACT-001

Disabled-by-default Booking-owned temporary MAINTENANCE creation, protected scoped list/detail and /admin/room-blocking. The interface provides venue/room name selection with exact-reference fallback, separate date/time controls, authoritative venue-timezone conversion, local-time previews, field-specific validation and API-classified feedback. Saved detail preserves original instants, block identity and revision. Rooms remains configuration authority; existing inventory exclusion/calendar enforce overlap rejection including purchased cleaning coverage. Current exact-venue inventory.block.create and independent inventory.read, membership, CSRF, revision checks, immutable idempotent command/audit and audit rollback are required. No automatic reopening, canceled booking, financial/device mutation, production grants or physical-readiness qualification. [Boundary](../ARCHITECTURE.md#room-blocking-ddl-proposal),[local evidence](../PROGRESS.md#room-blocking-local-implementation).


### Synthetic credit profile compatibility

The closed synthetic-credit source now permits exactly synthetic-quotation alone or alongside local-synthetic,independent of ordering. Other sets remain denied;no credit,allocation,booking or real-banking authority is granted. No UI workflow changes. [Contract](../ARCHITECTURE.md#synthetic-credit-profile-compatibility),[offline evidence and publication gate](../PROGRESS.md#synthetic-credit-profile-compatibility).

### Room → Lock Assignment — qualification-only backend and M1 administration

CN-R1-IOT-ROOM-LOCK-ASSIGNMENT-001 now has protected exact-venue create/list/detail, current Rooms/device revision checks, stable command replay, mandatory immutable audit and exact owner-approved V33 persistence. Clean/upgrade and real local HTTP/PostgreSQL qualification PASS; published backend remains disabled by default. M1 /admin/hardware supplies protected exact-room assignment context and initial qualification binding through existing APIs. Every binding remains UNQUALIFIED/customerAccessEnabled=false; it neither makes rooms available nor provisions locks. No production grant,PIN or provider connection. [Scope and DDL](../ARCHITECTURE.md#qualification-room-lock-assignment); [actual qualification](../PROGRESS.md#room-lock-assignment-v33).

<a id="plug-play-lock-p1"></a>
### Provider-independent Smart Lock P1 — offline foundation only

Implemented inert IoT declarations,exact descriptor catalogue and fail-closed compatibility/replay/read-retry policy;existing S1/V33 reused. No runtime adapter,device discovery,onboarding,connection monitoring,provider traffic,PINs or customer-access activation. Capability declarations do not prove physical support;all assignments remain UNQUALIFIED/customerAccessEnabled=false. Exact model-specific integration and physical egress remain unqualified. [Contract](../ARCHITECTURE.md#plug-play-lock-p1);[execution](../PROGRESS.md#plug-play-lock-p1).


## Independent staging bank instruction publication — source preparation

CN-R1-BANK-INSTRUCTION-PUBLICATION-001: backend-only proposed/reviewed/published staging snapshots, separate exact-venue proposer/publisher/read permissions, immutable receipts and audit. SOURCE_PREPARED_OFFLINE_TESTED; default disabled; persistence/runtime/publication admission pending. Only existing non-payable references; real banking/receipts remain denied. No Admin UI added. See [canonical technical scope](../ARCHITECTURE.md#bank-instruction-publication-ddl) and [actual test evidence](../PROGRESS.md#bank-instruction-publication-preparation). No requirement acceptance inferred.

Persistence follow-up: exact approved V34 migration source now exists; no database execution/qualification or operational availability claimed. Existing non-payable/default-disabled boundaries unchanged.

Latest V34 qualification: BANK_INSTRUCTION_V34_PG_PASS. Actual clean/populated migrations, committed fixture, independent publication, real database concurrency/idempotency/mandatory-audit rollback and immutable history verified. Feature remains default-disabled and unpublished pending repository admission; no real banking or formal acceptance. Canonical evidence in PROGRESS.


### DOC-F001 amendment — offline local credential recovery contracts

CN-C02-LOCAL-SYNTHETIC-CREDENTIAL-RECOVERY-001 adds a default-disabled internal Identity planning contract and offline tests only. Exact synthetic account/actor/venue/capability/revision/expiry validation produces an append intent requiring audit and all-session invalidation. It does not reset a password or add a customer/operator workflow. Existing login still uses historical V28 credentials; there is no recovery endpoint, persistence adapter, issuer or session-epoch enforcement. Synthetic test PASS is not production authentication/recovery readiness. [Contract](../ARCHITECTURE.md#local-credential-recovery-contract),[tests and pending gates](../PROGRESS.md#local-credential-recovery-contract).


### DOC-F001 amendment — CN-C02 V35 qualified persistence schema

Recovery contracts are published;V35 Identity persistence schema is PostgreSQL18.6-qualified(26PASS),including immutable credential versions,single-use capabilities and mandatory audit/session-epoch persistence. Actual credential recovery remains unavailable:authentication/persistence-adapter integration,issuer endpoint and runtime session invalidation are pending and separately gated. No password reset or customer workflow is activated;production activation remains prohibited. This amends the earlier contract-only classification without changing historical evidence. [Architecture](../ARCHITECTURE.md#credential-recovery-v35),[qualification](../PROGRESS.md#credential-recovery-v35).


## CN-C02 qualified local synthetic recovery integration

Identity now provides the V35 transactional capability/consumption/version/audit adapter, latest committed credential selection and epoch-bound manual/OIDC session validation. Protected stale/epoch-less sessions fail401; valid authenticated sessions still require exact permissions/venue and fail403 when unauthorized. Recovery commands remain disabled by default and restricted to approved local synthetic accounts/actors/venues when separately enabled. This is branch publication of qualified software, not an operator password reset, public reset service, Owner UAT acceptance or production recovery approval. [Architecture](../ARCHITECTURE.md#cn-c02-qualified-identity-integration--publication-boundary), [evidence](../PROGRESS.md#cn-c02-qualified-publication).

<a id="day05-commercial-offline-planning"></a>
## Day05 commercial configuration — internal offline planning only

Pricing now includes an immutable versioned commercial planning contract and fail-closed assessment rules. This is source-level offline capability only:no Admin/customer UI,commercial quote issuance,endpoint,persistence or activation. Pending approvals and caller-supplied review references never establish commercial authority;known package components are not payable totals. Existing synthetic quotations and accepted/purchased history are preserved. [Owner preferences](../PROJECT.md#day05-commercial-owner-preferences),[architecture](../ARCHITECTURE.md#day05-commercial-offline-contract),[evidence](../PROGRESS.md#day05-commercial-offline-publication).

<a id="day05-commercial-policy-drafts"></a>
## Day05 commercial policy drafts — bounded synthetic implementation

Commercial policy drafts: synthetic Admin create/list/read/revise, complete-revision submission, separately authorized domain review and immutable history, with exact venue grants, CSRF, credential epochs, idempotency and audit rollback. Versioned policy proposals do not activate customer issuance, checkout or payments. Technical evidence is linked below; genuine commercial acceptance and human review remain pending.

[Technical evidence](../PROGRESS.md#day05-commercial-policy-drafts).

<a id="commercial-preview-room-qa"></a>
## Synthetic commercial preview and Room Blocking QA — 2026-11-06

Read-only synthetic commercial-readiness preview reuses the existing room/hold/package workflow, scoped current policy-candidate resolution and checked component arithmetic. It exposes missing commercial decisions without payable totals, new quotes/bookings or payment initiation. Existing synthetic quote create/history/accept remains separate and qualified. Room Blocking QA now records HTTP traces, exact unavailable interval, conflicts, scope denials, focus and responsive evidence. These are technical capabilities, not commercial or Owner acceptance.

[Technical evidence](../PROGRESS.md#commercial-preview-room-qa).

<a id="day06-room-blocking-ux-recovery"></a>

## Day 06 Room Blocking room identification

The synthetic Room Blocking view identifies the authorized room after exact-reference recovery and in saved block details. It shows a matching catalogue name when available, or the confirmed room reference. [Qualification](../PROGRESS.md#day06-room-blocking-ux-recovery).

<a id="day05-v37-policy-binding"></a>

## Day 05 V37 commercial policy binding foundation

The internal commercial-policy binding foundation supports synthetic qualification of exact scope, immutable policy revisions and mandatory audit. Operational approval intake and customer-facing issuance remain unavailable. [Qualification](../PROGRESS.md#day05-v37-policy-binding).


## V38 trusted commercial approval intake

V38 trusted commercial approval intake is a qualified synthetic-only capability with signed scope verification and immutable audited history. Operational trust and commercial activation remain disabled.


## V41 customer commercial quotation foundation

The quotation preview explains that customer commercial issuance is unavailable. V41 qualification verifies scoped, audited, immutable synthetic snapshots independently of checkout and customer admission.


## V42 operational commercial policy and quotation

Operational policy activation and quotation issuance are gated V42 capabilities under qualification. A quotation has no payment, checkout, confirmed-booking or admission effect.

### Synthetic extension funding request tracking

The owner-only reservation panel supports synthetic BANK request creation and owner-scoped status and original-key recovery. Pending, expired, inactive and temporarily unavailable results all keep funding unconfirmed. The local scope uses the Payments migration and existing Booking eligibility context, with four focused PostgreSQL cases and three direct authenticated funding HTTP regressions passed. [Policy](../PROJECT.md#synthetic-extension-funding-request-policy) · [Frontend](../../frontend/components/extension-reservation.tsx).

[Real-backend funding journey evidence](../PROGRESS.md#funding-recovery-real-backend-journey).

[Real-backend reschedule and synthetic refund journey disposition](../PROGRESS.md#reschedule-refund-browser-journeys).

[Package-to-booking browser qualification status](../PROGRESS.md#package-booking-browser-journey) records the qualified synthetic lifecycle, including new booking confirmation, selective withdrawal, and retained booking history.

### Continuous venue hours across midnight

Calendar availability and reservation holds share the same Booking rule. Seven explicit full-day venue-local windows permit a session and its cleaning interval to cross midnight, subject to minimum duration, capacity, maintenance and inventory guards. Any other schedule keeps its actual closing restrictions. The isolated PostgreSQL qualification covered next-day overlap and exact buffer adjacency. [Verification and scope](../PROGRESS.md#part-1-continuous-hours-inventory)

### Synthetic staff admission assessment

The booking detail panel reads a venue-scoped synthetic assessment separately from the roster. It compares the current confirmed purchase and roster with version-bound synthetic decisions and projects counts and coarse outcomes only. The default-off backend has no deployed decision adapter. A roster alone yields pending verification. Matching test decisions qualify staff review only and grant no physical entry. [Bounded policy](../PROJECT.md#synthetic-staff-admission-assessment)

### Synthetic staff check-in decision

The existing staff booking detail supports an attributable synthetic check-in decision when the isolated feature is enabled and staff have the explicit same-venue grant. Current confirmed booking and roster revisions, eligible synthetic decisions and PostgreSQL time within the purchased session are required. A recorded decision grants no physical entry. [Scope](../PROGRESS.md#synthetic-staff-check-in-v44)

### Independent synthetic turnover review

A different venue-authorized staff member reviews the assigned cleaner's completed checklist. The review records synthetic case resolution and attribution. Physical readiness and inventory controls remain separate. [Scope](../PROGRESS.md#independent-synthetic-turnover-review)

### Synthetic staff session lifecycle

The scoped staff booking panel records START and CHECKOUT with immutable history, replay protection and PostgreSQL timestamps. Late checkout keeps purchased terms intact. Explicit checkout-linked cleaning handoff can recover after failure without duplicating cases. Existing assignment, checklist and independent review remain authoritative within synthetic turnover scope. [Policy](../PROJECT.md#synthetic-session-lifecycle)

<a id="customer-turnover-real-backend-e2e"></a>
### Synthetic customer-to-turnover qualification

The opt-in customer-turnover scenario links the existing synthetic customer booking and manual-bank flow to roster, staff check-in, session events, cleaning handoff and independent review. Browser requests reach the actual backend; PostgreSQL observers verify persisted links and protected financial snapshots. Synthetic eligibility fixtures never establish original-document verification. [Actual results](../PROGRESS.md#customer-turnover-real-backend-e2e).


## Eight-principal synthetic demo qualification

The opt-in customer-to-turnover test harness accepts the approved SYNTHETIC_TEST_ONLY demo input and separates customer, Operations, Booking/Inventory, bank-credit verifier, allocator, admission, cleaner and independent review actors. It exercises existing customer/staff HTTP/UI with explicit test-only eligibility and statement facts. This is test functionality, not commercial/site approval or a persistent deployed environment. One PostgreSQL-backed method and eight real-backend Chromium groups passed with eight actors and verified cleanup; two screenshots are retained with capture-timing limitations. See [qualification record](../PROGRESS.md#eight-principal-demo-qualification).

## Cloud Run packaging qualification

CN-GCP-CLOUD-RUN-PACKAGING-001 provides an explicit deployment profile, minimal health observations, standalone frontend packaging and a non-deployable approval-placeholder contract for the existing modular application. Health UP establishes process/schema observation only, never payment, customer, physical readiness or release approval. No production feature, account, grant or environment is activated. Local image/runtime outcomes and their limitations are recorded at [qualification](../PROGRESS.md#cloud-run-packaging).

Current qualification: backend Docker build passed; frontend packaging omission corrected with an offline regression and host production compile. Corrected image/startup/PostgreSQL qualification remains blocked pending a fresh bounded runtime approval. No deployed environment is claimed.

Cloud Run packaging qualification update: backend/frontend production image builds and runtime-content inspection passed with bounded build workers. End-to-end container startup and database validation remain unqualified after PostgreSQL TLS readiness failure; no deployment or production use authorized.

Packaging evidence update: authenticated disposable PostgreSQL18.6 verify-full TLS passed. Schema and application startup remain unqualified because isolated Docker networking returned no published host ports; the bounded loopback test-relay correction is unit-qualified only. Do not use this as deployment or commercial authorization.

Cloud Run packaging is locally qualified:14/14 container groups PASS for production-compatible images,certificate-verified disposable PostgreSQL,validate-only startup,health/security,failure recovery and cleanup. This supersedes prior local packaging blockers; live cloud connectivity and production/commercial qualification remain pending.


## Offline cloud connectivity qualification

CN-GCP-CONNECTIVITY-CONTRACT-001 provides an inert operator validator for supplied JSON deployment configuration and explicit metadata/role snapshots. It checks private SQL18.6/PSC/DNS/TLS bindings,declared IAM/secret scopes,separate migration custody,disabled signing/feature activation,pool/capacity reserves,health and rollback consistency. FAIL,BLOCKED and OFFLINE_CONTRACT_VALID remain distinct. None grants deployment,actual Cloud Run access,effective permissions,real customer authentication,banking,admission or physical readiness. Current real resources remain incomplete;synthetic fixture success is not production evidence. Existing packaging and product acceptance are unchanged. [Operator instructions](../guides/USER_GUIDE.md#offline-cloud-connectivity-contract) and [evidence](../PROGRESS.md#cloud-run-connectivity-contract).


### Internal connectivity qualification artifact

The approved14path successor prepares an offline,nonproduction Java25 MIGRATE/PROBE artifact and separate restricted migration/probe job contracts. It adds no customer feature or business-policy approval. The new local restricted-role/credential flow passed;actual Cloud Run application connectivity remains NOT_RUN at this checkpoint. [Boundary](../ARCHITECTURE.md#cloud-runtime-activation-harness).


Internal connectivity qualification preserves the exact metadata/certificate DNS name,including its trailing dot,in service/job JDBC URLs. Offline regression uses the real pinned JDBC verifier and rejects stripped or invalid names. This source correction does not establish live Cloud Run connectivity,activate a login or close an acceptance gate.


### Managed-role qualification safeguard
The internal connectivity harness now distinguishes optional API metadata from fresh authenticated SQL authority. It records effective identities and membership options,denies missing/stale/revoked/wrong-scope evidence,and verifies revocation after entry or action failure.17local PostgreSQL groups and148offline harness tests passed. No application feature,production authentication,SQL privilege or commercial acceptance changes;fresh cloud execution remains separately gated.


## Internal qualification SQL staging and credential guards
CN-GCP-SQL-STAGING-TOKEN-SAFETY-001 qualifies an explicit ordered seven-file manifest,private all-or-nothing staging and protected IAM expiry checks. Missing .psql inputs,unexpected files,duplicate or reordered manifests,changed hashes,expired tokens and uncertain mutation retries fail closed.188offline harness tests passed;generated-controller review is offline only. Live LOGIN,migration and Cloud Run qualification remain NOT_RUN;productionNONE andPART1 acceptance4/7. [Results](../PROGRESS.md#cloud-sql-staging-token-safety).


<a id="private-google-access-recovery"></a>
### Internal qualification network recovery
The offline operator harness now prepares the dedicated Private Google Access API path with no-op,scoped-operation,uncertain-result,drift and attributed rollback guards. It preserves restricted NOLOGIN database state and reuses only approved pinned registry/service identities. This is source qualification tooling,not a customer feature or proof of Cloud Run connectivity. Runtime requires separate exact approval;live customer operations and production remain disabled. [Boundary](../ARCHITECTURE.md#private-google-access-recovery);[results](../PROGRESS.md#private-google-access-recovery).


## SSH qualification harness boundary
CN-GCP-SSH-TRUST-PATH-001 adds offline task-private known-host path quoting and redacted fail-closed SSH readiness to the internal qualification harness. Shared SSH/SCP options and strict host-key protection remain. No UI,application behavior,customer login,SQL or physical feature changes.13focused/227total offline tests pass;parser proof is not host authentication. The preceding cloud attempt failed before SQL;Cloud Run connectivity remains NOT_RUN. Official acceptance stays4/7;production NONE. See [current evidence](../PROGRESS.md#ssh-trust-path-qualification).


## SQL00 inactive retry-state qualification
CN-GCP-SQL00-RETAINED-STATE-001 adds source-bound revised SQL00/manifest/staging and effective authority confirmation for the existing internal qualification workflow.37real PostgreSQL groups,242offline harness tests and68Java architecture tests passed. Inactive original/configured pairs are distinguished;future activation still requires fresh expiry,verified authority and separate cloud authorization. No customer/admin UI,application business logic or migration changed. The last cloud attempt failed at the stale SQL guard;internal Cloud Run health remains NOT_RUN. Official acceptance4/7,production NONE. See [qualification](../PROGRESS.md#sql00-retained-state).


## Delegated custodian qualification boundary
CN-GCP-SQL00-DELEGATED-ACTOR-001 distinguishes a restricted revoked custodian from the approved temporary managed administrator,while keeping application identities strictly unprivileged.48real PostgreSQL groups,263offline harness tests and68architecture tests passed. The previous cloud attempt stopped at SQL00;credentials,migrations and Cloud Run health were NOT_RUN. No application UI,business logic or migration changed. A fresh cloud session remains separately unauthorized. See [actual evidence](../PROGRESS.md#sql00-delegated-actor). Official4/7;production NONE.


## Internal qualification execution monitoring
CN-GCP-EXECUTION-MONITORING-CLEANUP-001 adds fail-closed permission readiness,explicit execution states,single-launch monitoring and attributable cleanup convergence to the offline qualification tooling. It does not add customer/staff application functionality. Previous live qualification reached execution creation but failed status authorization;no Flyway history or running application was qualified. Current tests are mocked/source-only. See [evidence and limits](../PROGRESS.md#execution-monitoring-cleanup). Official PART1 remains4/7;production NONE.


## Secret-safe internal probe diagnostics
CN-GCP-PROBE-DIAGNOSTICS-SERVICE-CLEANUP-001 improves qualification diagnostics and exact deleted-service cleanup. It adds no customer/staff feature or production authority. Previous actual cloud migrations/startup passed; authenticated probe failed at an UNKNOWN later step. Mock status/authorization scenarios are offline contracts,not verified real IAM/customer sessions. See [evidence](../PROGRESS.md#probe-diagnostics-service-cleanup). PART1 remains4/7.


## Retained database qualification
CN-GCP-RETAINED-FLYWAY-QUALIFICATION-001 separates explicitly authorized fresh migration from read-only retained history verification. Valid retained44/V45 history must match exact artifacts,checksums and the trusted application-schema contract;new migration count remains zero. Invalid/partial state is denied without repair or data deletion. This is qualification tooling,not a new customer feature or production release. Local real PostgreSQL,image and mocked diagnostics are reported separately. [Evidence](../PROGRESS.md#retained-flyway-history);PART1 remains4/7.


## Provider-neutral customer lifecycle core
Identity now contains a default-disabled, package-private lifecycle/security planning contract for registration, email ownership, login and recovery. It has no public UI/API, delivery adapter or production persistence. Synthetic registration remains the only implemented onboarding runtime. See [architecture](../ARCHITECTURE.md#customer-credential-lifecycle-core).


## Manual-bank provenance preparation
Payments contains an inert review-eligibility contract separating trusted bank-source facts from customer receipts and keeping current independent authority,revision and replay classifications explicit. It does not activate real credit ingestion,allocation,confirmation or refunds. Existing synthetic banking remains unchanged. [Architecture](../ARCHITECTURE.md#bank-credit-provenance-core).


### Customer credential vertical — implementation admitted, unavailable
Complete registration,verification,login and recovery persistence/API/UI work is admitted under CN-IDENTITY-COMPLETE-CUSTOMER-VERTICAL-001. It is not implemented, tested, deployed or accepted at this checkpoint. Existing core/synthetic evidence does not establish a live customer feature. Real delivery/privacy/deployment remain blocked.

Credential vertical source candidate now includes persistence,REST/customer screens,resend and expired-registration recovery,protected mail work and reset-session invalidation. Offline checks passed and all7 actual-backend browser groups passed using private test mail;all35PostgreSQL/HTTP tests now pass after correcting two test-harness defects. Real provider/privacy/deployment acceptance remains blocked. This is not a COMPLETE workstream.

Final security review added exact schema,legacy-session isolation and generic stale/inactive-account responses. The hardened source passes offline checks;its new PostgreSQL/HTTP/browser regressions await exact local execution admission. Prior runtime evidence is retained separately;the workstream is not COMPLETE.

The final hardened source now passes41actual PostgreSQL/HTTP tests and7real-backend Chromium groups,including schema/session/enumeration regressions. This qualifies local software with private test mail;real delivery,privacy,deployment and acceptance remain blocked.

### Trusted manual-bank application — candidate,not qualified or activated
The approved application candidate separates customer claims,protected bank-source facts,independent review,duplicate-safe allocation,guarded booking confirmation and refund reservation/review. It reuses existing commercial quotation/authority and synthetic regression foundations. Customer/staff UI is available only as an explicit candidate view;default production bank source and key adapters are absent. Offline tests pass;V47/fixture execution admission,Identity compatibility admission and real PostgreSQL/Chromium qualification remain required. No real funds,settlement,commercial acceptance or live release is asserted. [Architecture](../ARCHITECTURE.md#trusted-manual-bank-vertical),[actual evidence](../PROGRESS.md#trusted-manual-bank-vertical-candidate).

Local qualification update2026-11-28:trusted manual-bank software candidate passes31database cases,45Java tests and11real-backend Chromium groups,including independent allocation,guarded booking persistence,rollback/retry and authorization. Protected bank movements and delivery remain explicit synthetic fixtures;upstream package/availability/quote rows are test-owned setup. No real bank connector,Finance approval,production deployment or commercial acceptance is established. See current PROGRESS for governed publication and external gates.


### Booking-to-cinema candidate (not qualified or released)

The admitted integration connects registered-customer package/hold/quote selection to trusted-bank booking reads, purchased-capacity guest rosters, scoped staff admission, START/CHECKOUT and independent Rooms turnover assertions. It reuses Identity and trusted-bank implementations rather than replacing them. V48 and the integrated real-backend browser journey require successful disposable qualification before publication. Production delivery, financial authority, privacy, venue safety and release gates remain blocked. See canonical PROGRESS for actual test outcomes.


The booking-to-cinema candidate is now locally software-qualified through all16real-backend browser groups,including funded-booking guest/staff lifecycle and independent turnover review. Earlier not-qualified candidate notes describe preserved checkpoints. Publication remains pending. External evidence is synthetic;real delivery,Finance,Privacy,physical safety and production release remain blocked. See PROGRESS for the current scoreboard.


Production deployment configuration candidate: separate customer/staff runtime realms and exactV48/read-only database admission are implemented under productionDeploymentSuccessor. Missing protected references,unqualified owning-module adapters,TLS/schema/privilege drift and unsupported idle worker execution fail closed. This is deployment configuration software,not live delivery,actual credit,staff appointment or production acceptance. Current-source container qualification and governed publication are separately recorded in PROGRESS.

Staff native OIDC successor: opt-in fixed admin callback, browser routing and same-realm session/CSRF/logout integration are implemented under qualification. Existing scoped grants and credential revocation remain authoritative. A configured reference is not a real staff/provider appointment; actual provider activation/deployment and Day03/05/06 acceptance remain pending.

Serverless deployment candidate — source-only checkpoint,2026-12-01: module-owned deferred-wakeup adapters,authenticated internal task boundary,polling suppression,and OpenNext build configuration are implemented as an opt-in candidate. Offline architecture/security/configuration and frontend checks pass;V49 SQL,queue/provider delivery,Neon behavior and end-to-end deployment are NOT_RUN. Existing business capabilities and qualification evidence remain unchanged. This is not a live feature,delivery-provider approval,financial acceptance or production release.


### Proposed Staff page security candidate

The source candidate protects Staff workspace rendering with a live Staff session check; generic eligible Customer sessions are insufficient. No venue permission is conferred by opening the workspace. Source admitted and offline-qualified; hosted CI/merge and provider qualification remain required. This is not production availability.


## Isolated Customer staging package — source only
The separate staging build reuses existing manual synthetic Customer login,package browsing,advisory availability,explicit temporary holds/overlap rejection and synthetic quotations. Protected Bank GETs can show separately admitted seeded pending/unfunded/unconfirmed observations;this does not create a bank request or verify money. Ledger-dependent purchased-booking management,Staff,public signup/recovery,real payments/notifications/physical devices remain unavailable. No hosted URL,live login or provider acceptance is established. [Technical boundaries](../ARCHITECTURE.md#customer-staging-source);[actual evidence](../PROGRESS.md#customer-staging-source).


### Production Customer mounted key-source adapter

The Identity module now includes an explicitly selected production Customer KeySource for fixed protected secret mounts, with numeric reference validation, distinct32-byte keys, ownership/permission/symlink checks, bounded reads and sanitized failure. Default-off and Staff/test isolation remain enforced. This is source-qualified with synthetic JVM controls, not a provisioned secret store or deployed login service. No public UI workflow changes; existing User Guide remains applicable. See [technical contract](../ARCHITECTURE.md#production-customer-mounted-keys) and [evidence](../PROGRESS.md#production-customer-mounted-keys-source).


Customer credential persistence hardening — CN-CUSTOMER-ACCOUNT-BINDING-001: commit requires matching account snapshot and lease facts before SQL. Existing registration/login/verification/recovery UI contracts are unchanged; no new user action, runtime grants or row-isolation promise. Installed-source and disposable database qualification remain separately recorded in the execution registry.

Customer commit-binding verification: installed23service/5architecture regressions and actual bounded PostgreSQL mixed-account rejection/unchanged evidence/subsequent valid verification PASS. This qualifies the adapter consistency correction; database row isolation, exact production runtime grants and real provider delivery remain unqualified. No UI workflow or formal acceptance changes.


## Public information website source
A separate information-only projection reuses existing CineNest design and displays Coming Soon messaging. It contains no real venue/package/price claims,sign-in,availability,booking,payment,refund or IoT actions. An illustrative hero is labeled as a concept. Source/build verification is separate from real public HTTPS deployment;no public URL is claimed. [Boundary](../ARCHITECTURE.md#public-information-release);[evidence](../PROGRESS.md#public-information-release).
