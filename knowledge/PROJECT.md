# CineNest Project

CineNest is the Smart Automated Private Cinema and IoT Management Platform. This document owns product scope, business rules, package/booking/payment lifecycles and acceptance. [Architecture](ARCHITECTURE.md), [design](DESIGN.md), [progress](PROGRESS.md).

Approved core: hybrid visuals (ADR-001); PR-PKG-001/CN-A12 admin-editable details, duration and price without per-edit code deployment (S8); PR-BANK-001/CN-C10/CN-A13 bank deposit/receipt/reviewer notification and independent authorized credit verification alongside gateway payment (S9). Broader supporting rules/designs remain draft or recommended. Bounded synthetic capabilities are implemented and tested as recorded in the [implemented feature catalogue](product/FEATURE_CATALOG.md) and [current progress](PROGRESS.md#current-status); full requirements remain NOT_VERIFIED / NOT_ACCEPTED. No new fee, deadline, role, capacity exception or policy is selected here. The three historical PDFs are available and reconciled at [recovered sources](#recovered-source-reconciliation); their draft proposals do not override later approvals.

Users include customers/bookers, booking/room operators, identity reviewers, bank reviewers/verifiers/allocators, finance/refund staff, package editors/publishers, auditors and responders. Capability allocation and thresholds remain open; admin login does not grant every sensitive capability. Business rules below own customer obligations; ARCHITECTURE owns technical enforcement; DESIGN specifies presentation and links to these rules.

## Navigation

- [MVP scope](#mvp-scope)
- [Supplementary future-feature intake](backlog/FUTURE_FEATURES.md)
- [Actors and access](#authorization-requirements)
- [Features](#features)
- [Business Rules](#business-rules)
- [Package Management](#package-management)
- [Bank Payments](#bank-payments)

<a id="auth-bounded-scope"></a>
## Approved first account/session scope

Owner approval 2026-10-15 makes CN-AUTH-001 READY for its existing bounded scope using explicitly associated synthetic/test accounts. Minimum own-account reads and grant-matched staff/service reads preserve ownership and authoritative venue/resource scope. No directory or administrator bypass, automatic production registration, email-based account merging or speculative SaaS identity behavior. Database-backed sessions require explicit expiry; deterministic test values are not production policy. Current-session logout invalidates server state. Every protected request evaluates current eligibility and applicable database-backed grants without a positive decision cache; suspension/ineligibility and revoked/expired grants deny subsequent requests. Authentication/audit must not leak tokens, credentials or private evidence.

[ARCHITECTURE](ARCHITECTURE.md#auth-bounded-policy) owns the approved technical contract and deferrals; OD-01's existing record owns approval provenance. Full admission/privacy/financial/device/production policies remain at their owning feature gates. This approval is not product implementation, acceptance of CN-C02/CN-A06/CN-NFR-02 in full, or approval of all future role bundles. No code is implemented in the decision-recording session.

<a id="organization-scope"></a>
## Approved MVP organization scope — OD-12

Owner decision 2026-10-15: **SINGLE-ORGANIZATION WITH VENUE-SCOPED AUTHORIZATION**. CineNest serves one operating business organization with one or more cinema venues. Customers, employees, administrators, finance reviewers, verification personnel and operations staff belong to this CineNest organization; customers are not tenants. Roles/permissions may differ by venue. Protected bookings, receipts and access credentials require ownership and applicable venue/resource authority. Permission and scope must match an applicable grant: finance at Venue A plus operations at Venue B never creates finance at Venue B. A system administrator label cannot bypass financial, evidence-access or independent physical-safety controls.

The MVP has no tenant subscriptions/billing/Super Admin product, holding-company hierarchy, organization signup/self-service provisioning, per-tenant databases/schemas, speculative tenant_id propagation, cross-organization sharing rules or tenant-aware infrastructure without another approved requirement. Venue IDs remain business authorization attributes. Future SaaS tenancy requires a separate evidence-backed architecture/product decision; avoid gratuitous coupling without adding speculative abstractions. [ARCHITECTURE](ARCHITECTURE.md#organization-scope) owns technical boundaries; existing OD-12 registry preserves the original question, current owner approval and NOT_VERIFIED implementation. This decision does not approve exact role bundles, limits, revocation/privacy policies or CN-AUTH-001 implementation.

<a id="authorization-requirements"></a>
## Actors and access requirements

S15 establishes the user-requested hybrid authorization direction, not implementation acceptance. Roles group action permissions; restrictions bind those permissions to the same authorized venue/resource grant, customer ownership, limits and relevant circumstances. Backend denial is the default. [Technical policy](ARCHITECTURE.md#authorization) owns evaluation/enforcement; [interface behavior](DESIGN.md#permission-aware-ui) owns presentation. Exact bundles and exception/independent-review procedures remain PROPOSED or OPEN. These groups are not staffing mandates; one person may hold multiple roles only as approved separation-of-duties rules allow.

| Proposed grouping | Responsibility and restrictions |
|---|---|
| Customer | Permitted own profile/bookings, bank evidence submission, receipts and protected access information; verified ownership plus appropriate permission. Booking ID knowledge is insufficient; no staff/payment approval authority. |
| Venue Administrator | Assigned venues and granted package/room/booking/local operations only; finance approval and identity evidence are not automatic. |
| Finance Reviewer | Scoped bank review/match/independent credit verification, reconciliation and explicitly granted refund actions; approved account/venue/currency/amount limits, no assumed unlimited financial authority. |
| Verification Officer | Authorized verification cases and necessary evidence for legitimate review purpose; dedicated evidence access, minimal disclosure and audited sensitive reads. |
| Operations Staff | Authorized room monitoring/readiness and permitted device commands; no default identity-document, bank approval or refund powers. |
| Platform/System Administrator | Explicit account/role/permission/configuration functions; no implicit financial, privacy or safety bypass and no ordinary self-escalation. |

Customers and staff have separate ownership versus venue-scoped access paths. Package edit and publication remain distinct; multi-venue publication requires authority over its whole intended scope and cannot rewrite purchased terms. Financial grants never replace independent bank-credit evidence, capped/deduped allocations or valid refundable balance. Prohibiting one's own customer-payment approval and additional independent refund approval are recommendations pending OD-28, not new approved policies. Third-party payer matching remains the approved-policy gate OD-27/28. General customer management cannot disclose identity documents; dashboard visibility cannot authorize a room command or role/bank-account assignment. Physical egress remains independent of authentication, payment and session validity.

Existing **CN-NFR-02** owns the additional 18 planned scenarios in [requirements.json](execution/requirements.json); **T-CN-NFR-02** references that authority in [test-plan.json](execution/test-plan.json). Existing CN-AUTH-001/CN-GATE-001/CN-VERIFY-001/CN-ADMIN-001/CN-ACCEPT-001 mappings remain, with financial/package/device/booking boundary cases exercised in their separately authorized slices. CN-C02/CN-A06 and all PK/BP/booking requirements remain intact. This documentation adds no feature/task denominator or product acceptance. Tests NOT_RUN, product implementation NOT_VERIFIED; exact role matrix, revocation policy, financial thresholds and accountable owners remain unresolved.

<a id="features"></a>
## Features

Full feature definitions (actors, workflow, rules, capabilities, ownership, pages, integration, failure and acceptance) are owned by the existing [feature catalog](product/cinenest-feature-catalog.json). The following overview is derived from it; no feature is removed or deferred by this table. Approval and implementation are independent. Core approval provenance: S8 explicit user confirmation for CN-A12; S9 explicit user feature request for CN-C10/CN-A13.

| ID | Feature / purpose | Module | Decision |
|---|---|---|---|
| CN-C01 | Discovery — Discover cinematic venue/rooms with photos, amenities, capacity and indicative prices | Venues/Rooms | DOCUMENTED_DRAFT |
| CN-C02 | Identity, profile and consent — Google sign-in, profile and secure session with explicit versioned policy acceptance | Identity & Access | DOCUMENTED_DRAFT |
| CN-C03 | Availability and temporary holds — Choose room/date/time with conflict protection | Booking | DOCUMENTED_DRAFT |
| CN-C04 | Quotation and add-ons — Authoritative guest/duration/PS4 itemization | Pricing | DOCUMENTED_DRAFT |
| CN-C05 | Booker verification — NIC/passport upload, OCR assistance, age policy and manual exceptions | Verification | DOCUMENTED_DRAFT |
| CN-C06 | Hosted payment and confirmation — Hosted checkout, receipts and authoritative confirmation | Payments | DOCUMENTED_DRAFT |
| CN-C07 | Protected access and delivery — Provisioning status, time-bound PIN and SMS/email access instructions | Access Control; Notifications | DOCUMENTED_DRAFT |
| CN-C08 | Self-service booking history — Upcoming/past records, receipt and permitted changes | Booking | DOCUMENTED_DRAFT |
| CN-C09 | Referral and loyalty — Proposed earning, expiry, redemption and referral rewards | Customer Engagement | OPEN_DECISION |
| CN-A01 | Operational dashboard — KPIs, charts, live rooms, activity and system health | Analytics | DOCUMENTED_DRAFT |
| CN-A02 | Booking administration — Search/filter/page/detail/manual creation/change/cancel/extend | Booking | DOCUMENTED_DRAFT |
| CN-A03 | Venue and room configuration — Amenities/photos/hours/maintenance/enable/disable/device mapping | Venues/Rooms | DOCUMENTED_DRAFT |
| CN-A04 | Equivalent room views — Card/table views of same rooms and permitted actions | Venues/Rooms | DOCUMENTED_DRAFT |
| CN-A05 | Live control and incidents — Health, acknowledged controls, timers and incident handling | IoT; Access Control | DOCUMENTED_DRAFT |
| CN-A06 | Account and verification review — Separate account/verification statuses and restricted evidence review | Identity & Access; Verification | DOCUMENTED_DRAFT |
| CN-A07 | Finance operations — Transactions, fees, refunds, reconciliation and scoped exports | Payments | DOCUMENTED_DRAFT |
| CN-A08 | Analytics and exports — Reports and financial/nonfinancial chart drill-down | Analytics | DOCUMENTED_DRAFT |
| CN-A09 | Engagement administration — Promotions, loyalty/referrals and audited adjustments | Customer Engagement | OPEN_DECISION |
| CN-A10 | Policy and notification settings — Versioned pricing/policies/templates/integration settings | Pricing; Notifications; Identity & Access | DOCUMENTED_DRAFT |
| CN-A11 | Audit visibility — Scoped immutable operational evidence | Audit | DOCUMENTED_DRAFT |
| CN-O01 | Access credential lifecycle — Install/activate/expire/revoke and supported re-entry | Access Control | DOCUMENTED_DRAFT |
| CN-O02 | ESP32 and room automation — MQTT lighting scenes, AC and supported projector control | IoT | DOCUMENTED_DRAFT |
| CN-O03 | End-of-session operations — Five-minute warning, checkout/exit recording, cleaning and overstay escalation | Booking; Notifications; Venues/Rooms | DOCUMENTED_DRAFT |
| CN-O04 | Connectivity and emergency recovery — Monitoring, tested offline entry, bounded retries/recovery and intervention | IoT; Access Control | DOCUMENTED_DRAFT |
| CN-A12 | Admin-editable package details duration and prices — Authorized administrators can modify package details, session duration, and prices through the Admin Panel, without editing application code or requiring a deployment for each configuration change. | Pricing (existing proposed owner); Booking owns purchased snapshots | APPROVED |
| CN-C10 | Bank deposit transfer and receipt claim — Customer bank deposit/transfer and receipt submission with confirmation after authorized independent verification; retain online gateway option | Payments; Booking; Notifications | APPROVED |
| CN-A13 | Bank payment review and reviewer notification — Notify scoped admins of review-required bank claims and enable independent receiving-account verification/approval | Payments; Booking; Notifications; Audit | APPROVED |

<a id="business-rules"></a>
## Business Rules

### Canonical initial draft defaults
[Rule specification](product/cinenest-draft-rules.json) is machine-readable documentation, never a runtime configuration change. All initial values originate in S1 and are reaffirmed/classified by S8, not unseen PDFs. These are configurable initial defaults, not immutable application values; package content and rates are distinct from operational constraints. Backend configuration must be versioned and approved before launch. Open items: [decision register](ARCHITECTURE.md#open-decisions).

| ID | Draft rule | Constraints |
|---|---|---|
| BR-01 | LKR; Asia/Colombo; operating window 09:00–24:00 local | End is next-day midnight; customer session must end by closing under this draft. Post-close cleaning is conditionally permitted under approved OD-10; illustrative hours remain draft. |
| BR-02 | Initial operational minimum and included package duration 180 minutes; extension increment 60 minutes | Separate minimum-policy control; package cannot bypass it. Extension calculations use the applicable package version/increment; purchased duration includes accepted extensions. |
| BR-03 | LKR 2,500 for up to 4 guests; maximum 5 | Fifth guest adds LKR 800; an individual room capacity may be lower and cannot be exceeded. |
| BR-04 | Additional hour LKR 1,000; PS4 LKR 1,000/session | Supported add-ons only; gaming availability/rights require validation. |
| BR-05 | Online convenience fee LKR 100 | Manual-booking fee treatment, taxes, discounts and refundable components undecided; label quote channel. |
| BR-06 | Cleaning buffer 15 minutes after session | Scheduled cleaning is a reservation buffer, not proof of physical cleaning. Readiness requires operational clearance. |
| BR-07 | Checkout hold proposed 10–15 minutes | Exact configurable duration OPEN_DECISION OD-09; no chosen default encoded. Display server expiresAt. |
| BR-08 | Baseline admission 18+ for every guest | Draft only; booker digital NIC/passport processing does not verify companions. All-guest original-document process OD-03. |
| BR-09 | PIN valid [session_start,session_end) | No 15-minute pre-entry allowance. Length, revocation/re-entry/offline compatibility remain OD-02. |
| BR-10 | Preserve booked price, refund-policy and consent snapshots | Future policy/admin edits affect new quotes; existing purchases never silently rewritten. |

Authoritative quote uses applicable package/fee/add-on versions and server line items; [parameterized calculation](PROJECT.md#package-management) handles included duration, eligible extension units and included extras without double charging. Labeled initial illustration (online, no discounts/decided tax treatment): Base booking = **LKR 2,600**; base plus PS4 = **LKR 3,600**. These examples are documentation fixtures, not operational prices or frontend constants. Pricing owns rounding, itemization and eligibility.

### Inventory, time and concurrency
`session_end = session_start + purchased_duration` and `blocked_until = session_end + cleaning_buffer`. Reservation blocking interval is **[session_start,blocked_until)**; guest access interval is **[session_start,session_end)**. Distinguish the two in APIs, calendars, UI and device scheduling. Back-to-back session beginning exactly blocked_until is permissible only when readiness is cleared. Operating checks use venue-local calendar boundaries; storage uses UTC instants with original timezone/config version. Post-close cleaning requires the approved OD-10 staffing/process condition; special-day exceptions remain unresolved.

Recommended PostgreSQL exclusion constraint or equivalent database-enforced conflict guard on room plus active blocking range; transaction serialization/locking validates holds, booking writes, extensions and reschedules together. Redis is an optional temporary hold/cache mechanism, never the sole overlap guarantee. If Redis fails, fail safe or fall back to authoritative database-backed holds; do not bypass reservation checks. Hold owner, expiry, quote version and consumed flag checked atomically. A hold is not a confirmed booking.

### Edge workflows
- Expired hold: mark expired, release inventory, refresh availability/quote. Do not extend from browser countdown alone.
- Late gateway capture: deduplicate verified provider event; recheck reservation under database guard. Confirm only if inventory/policy remains valid; otherwise payment exception and compensating refund/support. External capture is not undone by database rollback.
- Duplicate/out-of-order webhook: durable inbox keyed by provider event/transaction; preserve facts, version-aware state projection, reconcile provider status; do not move captured to failed on a late earlier event.
- Retry: reuse logical operation idempotency key; provider lookup before another charge/refund/access write. Unknown outcome is not safe failure.
- Reschedule: quote delta/terms, lock old/new scopes in deterministic order, atomically swap reservation; retain original history and agreed policy. If external delta fails, retain original booking or documented compensating path. No silent release before new slot secured.
- Extend: applicable configured whole increment (initially 60 minutes), accepted amendment delta quote, check next booking plus buffer/closing/readiness; replace reservation range atomically. Capture delta then update access only through durable workflow; payment success does not guarantee PIN end-time updated. Reconcile any partial outcome.
- Cancel/refund: authorization and policy snapshot eligibility, cancel inventory and revoke access safely; refund remains separate asynchronous state until verified successful. No automatic card re-billing without separately approved consent/provider capability (OD-07).

### Proposed lifecycle transitions
All tables are desired behavior, not implemented states. State changes are versioned and server authorized. Timeouts are policy-configured (not invented numbers); each requires a durable audit event containing actor, resource, reason, prior/new state and correlation ID without secrets. Trigger codes below are reused in contracts. Account active/suspended is separate from verification.

#### Booking
| Transition | Trigger / guard | Actor | Side effects | Timeout / recovery | Audit evidence |
|---|---|---|---|---|---|
| draft → held | HOLD_CREATED; available blocking range, capacity, owner | Customer or authorized booking creator | Hold + versioned quote | Server expiresAt; reselect | Hold ID/range/version |
| held → awaiting_payment | CHECKOUT_REQUESTED; valid hold, eligibility/consent | Owner / payments service | Payment attempt | Hold expiry; status lookup | Quote/policy IDs, attempt ID |
| held/awaiting_payment → expired | HOLD_EXPIRED; no confirmed reservation | Booking worker | Release hold; reconcile pending attempts | Late capture goes exception | Expiry and inventory result |
| awaiting_payment → confirmed | PAYMENT_VERIFIED; authenticated gateway or authorized bank-reconciled decision, sufficient allocated payment, valid inventory and pre-confirmation eligibility | Booking service | Final snapshots/reservation; durable access/notification work | Provision failures tracked independently | Verified event/reservation IDs |
| confirmed → confirmed (new revision) | CHANGE_ACCEPTED; modification/extension authorized, new range secured | Owner or booking.update actor | New agreed delta/snapshot, reschedule access | Partial payment/access reconcile | Old/new revision, consent |
| confirmed → cancelled | CANCEL_ACCEPTED; policy and safe revocation | Owner or booking.cancel actor | Release future inventory; refund/access work | Retries; support for partial result | Policy/reason/refund IDs |
| confirmed → completed | SESSION_FINISHED; session ended | Session service | Archive purchase/history | No exit/readiness inference | Session completion reference |
| awaiting_payment → payment_exception | LATE_CAPTURE_CONFLICT; capture but slot unavailable | Reconciliation service | Compensation request + incident | Manual support/refund reconciliation | Capture/conflict/compensation IDs |

#### Payment (attempt state and refund ledger separate)
These attempt/capture transitions describe gateway payment only. Manual receipt/funds/request/refund transitions are separately canonical in the bank specification; a bank credit is not a card capture.
| Transition | Trigger / guard | Actor | Side effects | Timeout / recovery | Audit evidence |
|---|---|---|---|---|---|
| created → pending | PROVIDER_CHECKOUT; valid quote/hold | Payments service | Hosted session/reference | Provider expiry; reconcile | Attempt/idempotency/provider refs |
| pending → authorized/captured | VERIFIED_PROVIDER_EVENT; signature, amount, currency and booking match | Webhook/reconciliation service | Persist capture ledger; booking event | Poll authoritative status on ambiguity | Event dedupe key, ledger ref |
| pending → failed/cancelled/unknown | VERIFIED_FAILURE/CANCEL or timeout | Provider adapter / worker | UI status; no success | Unknown → reconcile before retry | Safe reason and last observation |
| unknown/authorized → captured/failed | PROVIDER_RECONCILED; verified outcome | Reconciliation service | Exactly-once ledger effect | Escalate bounded failures | Reconciliation ref |
| refund requested → pending → succeeded/failed/unknown | REFUND_REQUESTED/VERIFIED_RESULT; refundable balance, policy | payments.refund actor / worker | Separate refund ledger; captured facts retained | Provider lookup/idempotent retry; escalate | Refund amount/policy/event refs |

#### Verification
| Transition | Trigger / guard | Actor | Side effects | Timeout / recovery | Audit evidence |
|---|---|---|---|---|---|
| not_submitted → submitted | DOCUMENT_UPLOADED; consent, allowed type/size | Booker | Private upload ref | Upload expiry/retry | Evidence ref, consent version |
| submitted → processing | OCR_REQUESTED; private validated input | Verification worker | OCR candidate facts | Provider timeout → review | Job/version/ref, no raw text in event |
| processing → review_required | AMBIGUOUS_RESULT; unreadable/uncertain/exception | Worker | Restricted review task | Staff SLA TBD, support | Reason code |
| processing/review_required → verified/rejected | VERIFICATION_DECIDED; approved eligibility process, not OCR alone | Authorized verifier | Minimal decision, expiry/scope | Appeal/reupload per policy | Reviewer, basis, policy version |
| verified → expired/revoked | VALIDITY_ENDED/REVIEW_REVOKED | Policy worker / restricted verifier | Block future eligible checkout | Reverify; existing session impact assessed | Reason/scope/time |

#### Access provisioning
| Transition | Trigger / guard | Actor | Side effects | Timeout / recovery | Audit evidence |
|---|---|---|---|---|---|
| not_requested → requested → pending | BOOKING_CONFIRMED; tested lock capability | Access service | Private credential + durable install command | Bounded retries before session; incident | Booking/credential ref, no PIN |
| pending → installed | INSTALL_ACKNOWLEDGED; correct lock/version/window | Device/vendor adapter | Provisioning success, eligible delivery | Unverified ack → lookup | Command/credential version |
| pending → failed/unknown | INSTALL_FAILURE/TIMEOUT | Adapter / worker | Support incident; no access-ready claim | Reconcile before reprovision | Safe error/last attempt |
| installed → active | WINDOW_STARTED; valid session and policy | Lock/local schedule / service | Permit entry per tested device behavior | Clock/offline risk OD-02 | Configured window + observation |
| active → expired/revoked | WINDOW_ENDED/CANCEL/SECURITY_REVOCATION | Lock schedule / access authority | Deny new entry; preserve independent egress | Offline revocation reconciliation | Reason, ack/unknown state |

#### Session
| Transition | Trigger / guard | Actor | Side effects | Timeout / recovery | Audit evidence |
|---|---|---|---|---|---|
| scheduled → active | SESSION_START; booking/window | Session worker | Approved scenes; status | Command failure does not falsify observed state | Booking/time/command refs |
| active → ending | FIVE_MINUTE_WARNING; five minutes before session_end | Scheduler | Idempotent notice | Late job says accurate remaining time | Scheduled vs delivered time |
| ending/active → ended | SESSION_END; server schedule | Scheduler | Expire entry, checkout prompt, cleaning task | No forced trap/power cut | End/revocation/task refs |
| active/ending → active (revision) | EXTENSION_CONFIRMED; range/delta/access reconciled | Booking/session services | New end, reschedule notices | Partial outcomes → incident | Revision and access result |
| ended → overstay_incident | OVERSTAY_SUSPECTED; evidence/operational check | Operator or monitoring service | Escalation to accountable staff | Never infer all occupants exited | Evidence type and intervention |

#### Room readiness
| Transition | Trigger / guard | Actor | Side effects | Timeout / recovery | Audit evidence |
|---|---|---|---|---|---|
| ready → reserved/in_session | RESERVATION/SESSION_START; schedule + cleared readiness | Booking/session service | Availability projection | Projection lag → refresh | Reservation/session IDs |
| in_session → cleaning_required | SESSION_END; readiness not presumed | Session service | Physical cleaning work item | Staffing SLA OD-04 | End/task refs |
| cleaning_required → cleaning → ready | CLEANING_STARTED/CLEARANCE; authorized physical checklist | Operations staff | Clearance evidence; enable booking admission | Buffer elapsed alone cannot clear | Staff/checklist/completedAt |
| any → maintenance/unknown | FAULT/STALE_CLEARANCE | Operator/health service | Block unsafe readiness | Inspection/reconciliation | Reason/observation |
| maintenance/unknown → ready | INSPECTION_CLEARED; no conflict, physical assurance | Authorized operator | Updated safe readiness | Escalate failed checks | Inspection result |

#### Device command
| Transition | Trigger / guard | Actor | Side effects | Timeout / recovery | Audit evidence |
|---|---|---|---|---|---|
| requested → pending | COMMAND_ACCEPTED; permission/capability/safety/expiry | device.command actor / worker | Durable publish with command ID | Bounded retries | Requested action/resource/actor |
| pending → acknowledged | DEVICE_ACK; correct command ID/version | Authenticated device adapter | Receipt acknowledgement only | Wait observed state if required | Device ack/observedAt |
| pending → failed/expired/unknown | DEVICE_NACK/TTL_END/OUTCOME_UNCERTAIN | Adapter / timeout worker | Error/incident, no invented OFF state | Query state before retry | Safe code/expiry/lastSeen |
| acknowledged → observed result recorded | TELEMETRY_CONFIRMED; matching expected state | Telemetry adapter | Separate observed state field | Missing telemetry remains unknown | Observation/correlation refs |
| unknown → acknowledged/failed | STATUS_RECONCILED; authoritative response | Worker/operator | Reconcile original command | Expired command never replayed | Original command + reconciliation |

See [IoT safety](ARCHITECTURE.md#iot-access) and [data contracts](ARCHITECTURE.md#data-api) for durable integration and failure ownership.

### Package configuration — CN-KB-PACKAGE-CONFIGURATION-001
[Package management](PROJECT.md#package-management) is canonical for PR-PKG-001/CN-A12. Initial defaults do not prevent authorized future package-duration/price/content changes. Global/venue minimum-duration policy, hours, cleaning and physical capacity remain separate operational constraints; a two-hour package requires separately authorized minimum and customer-terms changes. Shared Pricing add-on/fee definitions are referenced, not duplicated per package. No pro-rata discount or new tax treatment inferred.

Payment/eligibility revalidation checks the accepted quote version, verified amount/currency and current reservation eligibility, not a newly published catalog rate. Valid quote honor is RECOMMENDED, expired quote refresh needs acceptance; arrival time of a delayed webhook is separate from verified capture timing. [Package quote/amendment protections](PROJECT.md#package-management) qualify the existing late-payment and lifecycle recovery rules. Deactivation does not cancel purchased bookings; changing live catalog cannot rewrite snapshots, cleaning intervals or access credentials. Source PDFs remain missing and unchanged.

### Bank payment — CN-KB-BANK-PAYMENT-001
[Bank deposit/manual payment](PROJECT.md#bank-payments) owns PR-BANK-001/CN-C10/CN-A13. Core USER-CONFIRMED / APPROVED; supporting flow RECOMMENDED, implementation NOT_VERIFIED. Receipt submission, verified bank fund, allocation/satisfaction, inventory/booking, access and bank refund states are distinct; on-site original-ID entry checks remain separate. Payment verification accepts authenticated supported gateway result OR authorized receiving-bank reconciliation, not screenshot/OCR. Sufficient allocated payment plus current inventory/pre-confirmation eligibility gates one booking.

Bank request/hold uses durable shared inventory with session/cleaning/maintenance constraints and method-specific lead/payment/submission/review/hold/quote policies. Do not reuse gateway short-hold candidate or assume 24-hour minimum; no numeric bank default selected. Reuploads do not restart deadlines. Hold expires independently of price validity; timely compliance/operator delay requires accountable restoration/alternative/refund handling, never displacement/forfeit. Verify accepted quote/currency, not newest package. Underpayment, excess, late received funds and dual-method payments retain real ledger facts independently of booking resolution. Bank-method convenience fee is OD-25, not automatic LKR 100/waiver; no card token/damage re-billing assumed. All existing operational/package/safety constraints remain.

<a id="package-management"></a>
## Package Management

Task CN-KB-PACKAGE-CONFIGURATION-001 · 2026-10-14 (Asia/Colombo). Source [S8 user request](sources/CN-KB-PACKAGE-CONFIGURATION-001-request.txt). Core decision APPROVED (user-confirmed requirement); supporting design RECOMMENDED unless explicitly marked OPEN_DECISION. Implementation NOT_VERIFIED: no application manifest, package admin, API, database or execution test exists in inspected repository.

### Requirement and scope
**PR-PKG-001 / feature CN-A12:** “Authorized administrators can modify package details, session duration, and prices through the Admin Panel, without editing application code or requiring a deployment for each configuration change.”

This confirms the product capability, not a selected implementation, tested workflow, provider approval or legal authorization. Proposed listing/create/duplicate/edit/preview/publish/schedule/deactivate/archive mechanics below support that capability. Canonical ownership stays in existing proposed Pricing module; no second pricing module, generic rules engine, automatic demand pricing or implied unrelated promotion scope. Historical [ADR-001](DESIGN.md#adr-001)/[ADR-002](ARCHITECTURE.md#adr-002) remain; [ADR-003](ARCHITECTURE.md#adr-003) records this update.

### Actors and permissions (proposed capability labels)
| Actor | Capability and scope | Separation |
|---|---|---|
| Package viewer | package.read in authorized venue scope | Read drafts/history only if permitted; customer sees eligible published catalog |
| Package editor | package.edit; create/duplicate/edit draft in allowed scope | Edit does not imply publication or policy/physical-capacity modification |
| Publisher | package.publish; explicit allowed venue/room scope | Validates complete revision, schedule and policy before atomic publication |
| Archive/deactivation operator | package.archive / package.deactivate | Must preserve sold versions and respect current checkout policy |
| Auditor | audit.read within scope | Redacted old/new values/reason/version/effective dates; cannot mutate history |
| Operations/policy owner | Separate policy and room configuration capabilities | Controls approved minimum, hours, cleaning and physical occupancy, never through package-edit privilege |

Exact role names, capability allocation, self-publication and two-person approval thresholds remain OD-18. Backend authorization on every read/write/publish and scope mapping; hiding controls is insufficient. Customer only accesses applicable versions and own quotes/purchases.

### Fields and joint validation
Core editability is APPROVED; field representations and validation design below are RECOMMENDED. Publishing validates the entire candidate snapshot and related configured constraints in one authoritative operation, never partially updates duration/inclusions/price.

| Field/group | Decision | Representation and validation |
|---|---|---|
| Package name and description | APPROVED core editability | Required name, bounded accessible/sanitized description; limits/localization later selected |
| Included services and amenities | APPROVED core editability | Stable service references and customer-facing inclusions; only compatible/authorized services, no unverified streaming/gaming claims |
| Included customer session duration | APPROVED core editability | Positive integer minutes; no cleaning minutes; respects effective minimum policy and maximum selectable duration |
| Base package price | APPROVED core editability | Exact integer minor units plus ISO currency or exact decimal persisted/converted per approved currency scale; no binary floating point. Reject negative; zero requires explicit OD-17 decision |
| Promotional image/display order | RECOMMENDED | Approved asset reference, alt text, integer order with stable ID tie-breaker; rights/private-upload checks |
| Minimum/maximum selectable duration | RECOMMENDED | Positive integer minutes; minimum ≤ included ≤ maximum for proposed initial model; effective minimum also respects operational policy |
| Extensions, increment, charge | RECOMMENDED | Explicit enabled flag; positive integer increment and nonnegative exact unit charge; maximum/hours/conflicts validated; included duration not charged again |
| Included guest allowance/extra guest charge | RECOMMENDED | Positive integer allowance and compatible approved room capacity; price-policy reference for excess permitted guests, not physical-capacity change |
| Add-ons and inclusion/charge mode | RECOMMENDED | Versioned shared add-on references with included vs optional-charged flags; reject contradictory/unsupported selection, no double charge |
| Venue/compatible-room scope | RECOMMENDED | Authorized stable references, explicit compatibility and capacity validation; cannot publish into unowned venue |
| Sales effective interval and optional session-validity interval | RECOMMENDED | Timezone-aware half-open intervals and deterministic scope/version applicability; separate purchase time from cinema-service date |
| Availability/publication status | RECOMMENDED | Draft/scheduled/published/inactive/archived lifecycle; backend computed applicability separate from editing state |
| Versioned booking/refund policy reference | RECOMMENDED | Existing immutable policy version applicable to scope; preserve actual accepted consent version |

Do not duplicate shared fee/add-on definitions inside each package by default. Versioned references preserve the configured values used in quotes; intentional overrides need an explicit future design decision.

### Ownership and initial defaults
[Business rules](PROJECT.md#business-rules) / [draft JSON](product/cinenest-draft-rules.json) retain S1/S8-described initial defaults, not immutable code values. Original PDFs are missing; S8 reports a mandatory three-hour minimum, which is retained as a draft constraint pending final source/policy verification. No PDF rewritten or legal approval inferred.

Initial rates, duration, guest allowance, occupancy ceiling, fee and buffer are listed once in [business rules](PROJECT.md#business-rules), with owning modules in the existing draft-rules registry. Package settings cannot change the independent minimum/hours/cleaning/physical ceiling. References to physical capacity describe required approval, not evidence of certification (OM-04).

A two-hour package is eligible only after a separately authorized minimum-duration policy and corresponding customer terms are updated. A package editor cannot lower the venue minimum or exceed physical capacity by changing included guests. The current capacity ceiling is not a configurable safety exception. Exact scope/precedence of global versus venue minimum changes and approval gates are OD-21.

### Duration and server quotation model
Proposed initial extension-only model: selected duration ≥ included duration and effective minimum. `effective_min = max(package.minimumSelectableMinutes, operational.minimumSessionMinutes)`; include must also meet operational minimum; maximum ≥ included and effective_min. Selecting fewer minutes than included does not imply proration; unsupported shorter selection rejected until OD-17 resolves a different model. If extensions disabled, selected must equal included. If enabled, extra minutes must be an exact nonnegative multiple of configured increment and selected ≤ maximum. Check venue schedule and [session_end, blocked_until](PROJECT.md#business-rules) against reservations/cleaning readiness before quoting or amending.

Parameterized pseudocode (desired server behavior; not implemented):
```text
resolve applicable published package_version, room_constraints, pricing_refs, policy_refs
validate authorization, sale/session applicability, capacity, included services and currency
validate positive integer selected_minutes and effective minimum/maximum
extra_minutes = selected_minutes - package_version.included_minutes
if extra_minutes < 0: reject unless an explicitly approved shorter-session model applies
if not extensions_enabled and extra_minutes != 0: reject
if extra_minutes > 0:
    validate extra_minutes % extension_increment_minutes == 0
    extra_units = extra_minutes / extension_increment_minutes  # exact integer
else: extra_units = 0
line_items = [package_base_line(package_version)]
append extension line(extra_units * configured_extension_unit_minor) when extra_units > 0
append configured extra-guest lines only for guests beyond purchased included allowance
for selected_addon in supported_selections:
    if selected_addon is already included: record inclusion, do not add a payable line
    else: append configured versioned add-on line
append configured channel-fee line; approved discount/tax handling only when defined
total_minor = exact_sum(authoritative_line_items)
return versioned_quote(line_items, total_minor, currency, expiry, terms_and_package_refs)
```
Rates/counts never substituted from browser text or live catalog after acceptance. Tax, proration, rounding, zero-price and price/approval thresholds remain OD-17/18; no invented tax treatment. Labeled default examples only: three hours/four guests/no PS4 **LKR 2,600** with online fee; optional PS4 **LKR 3,600**, no discounts or decided tax treatment.

### Proposed administrative lifecycle
| Action/transition | Guard and result | Publication/recovery |
|---|---|---|
| List/search → view | package.read and scope; list applicable/draft/history versions | Safe pagination; no unrelated tenant assumption |
| Create/duplicate → draft | package.edit; duplicate copies permitted content with new stable identity; does not copy bookings | No sale until publish; changing draft retains history/version token |
| Edit/save draft → draft revision | Optimistic concurrency/version token, all draft fields submitted together | Preserve safe inputs; stale edit rejects/reload-diff rather than overwrite |
| Preview → preview only | Compute customer card/quote illustration from draft and policies; label not for sale | No payment, live rate or hardware side effect |
| Publish → published or schedule → scheduled | package.publish, complete joint validation, scoped effective ranges/policy/compatibility | Atomic immutable revision + audited schedule; no partial duration/price/inclusions |
| Scheduled → applicable at sales boundary | Validated schedule and operational validity; deterministic version selection | Worker/reconciliation refreshes projections; server applicability authoritative, cache invalidation monitored |
| Deactivate → no new quote sales under selected policy | package.deactivate; explain valid-quote handling and existing booking protections | Recommended honor valid issued quotes, no new quotes; explicit cutoff recorded |
| Archive → historical/read-only | package.archive; stable ID/versions referenced by purchases remain retained | Hide from new-sale catalog; never delete sold snapshots/history |

Two-person review is proposed, not approved. Suggested lifecycle state names are not implemented schema. Draft save is distinct from publish; exact state model/provider/deployment remains architecture work.

### Effective versions, scopes and concurrent publishing
Stable packageId owns immutable published packageVersionId/revision and purchased display/inclusion/price terms. Any sold-term edit creates a new revision; publication never destructively edits a referenced revision. Store sales [effectiveFrom,effectiveTo) and separate optional session/service [validFrom,validTo) with explicit venue-local timezone (Asia/Colombo), resolved UTC instants and policy version. Sales time selects new purchase applicability; service-time eligibility independently checks scheduled session. Date-only end boundary resolves to next local midnight exclusive.

Recommended: prevent overlapping sales intervals for the same stable package and intersecting venue/room scope. Joint validation and transactional version token/uniqueness guard reject ambiguity rather than “latest timestamp wins.” A superseding schedule closes prior sales eligibility atomically at cutoff, preserving immutable sold terms and audited prior schedule. More specific room scope does not silently override venue scope; ambiguous mappings rejected until OD-19 chooses precedence. Recheck concurrent policy/room revisions on publish; cached catalog never authorizes an invalid quote.

### Existing purchases and active checkout protections
Each confirmed booking stores package/version reference and purchased display details; included/selected duration, session_start/end and reserved cleaning-buffer snapshot; guest allowance and included/selected services; exact price line items, fees/discounts/final total/currency; accepted booking/refund-policy and consent versions; quote reference. Package name/description edits also cannot rewrite historical tickets/receipts/reports.

Catalog changes cannot silently alter existing bookings, receipts, historical duration/revenue reporting, inclusions or active PINs. Deactivation blocks new sales under defined cutoff; it does not cancel reservations. Sold versions remain referentially intact. Access reads booking/session snapshots, not live package duration.

Recommended quote policy: honor a still-valid authoritative quote with its package/fee/add-on/policy versions even if a new catalog version is published or package is deactivated. After quote expiry, return refreshed terms and require clear customer acceptance before a new attempt. Final policy for emergency withdrawal versus valid-quote honor is OD-20, not an automatic override. Quote/hold expire independently: a valid price quote cannot reserve unavailable inventory.

Payment confirmation validates **accepted quote** and expected amount/currency plus current reservation/eligibility and verified provider evidence; it never silently looks up a newly published rate. A callback arriving late is not proof of a late payment: compare verified capturedAt evidence with accepted quote validity and attempt linkage. Starting checkout in time is not evidence capture completed in time. Evidence requirements/authorization-versus-capture cutoff policy are OD-20. Valid in-time payment with delayed notification still requires safe inventory reconciliation; do not automatically reject solely because callback arrived after quote expiry.

Expired hold/late capture/conflict → durable reconciliation/payment exception and approved refund/support compensation; no duplicate reservation, retroactive reprice or unapproved charge. Dedupe callbacks/ledger by provider/operation ID; replay resolves original purchase references. Database rollback cannot undo external capture.

Purchased booking amendment is a separate authorized workflow: availability and capacity/readiness check → versioned delta quote and customer terms acceptance → payment/refund difference resolution → guarded reservation revision → access-window/notification coordination with durable retries/unknown outcomes. Do not derive amended terms automatically from latest package. Partial external outcomes require compensation/support while protecting previous purchase history. Package publication alone never sends access/IoT commands, extends a PIN, interrupts an active session or drops buffer/conflict guards.

### Proposed architecture/API and audit
Pricing owns stable catalog identities, immutable versions, applicability schedule and quote construction. Booking owns reservation/confirmed snapshot; Venues/Rooms own operational constraints/capacity; Identity & Access handles capabilities; Payments validates accepted quote and ledger; Access uses purchased session; Audit preserves evidence. No final tables, API routes, migrations, module additions or installed stack claimed. [Contracts](ARCHITECTURE.md#data-api) defines proposed capabilities: list/detail/history, create/duplicate draft, update with version, preview, publish/schedule, deactivate/archive, resolve applicable version and quote.

Persist atomic publication/audit intent; invalidate scoped catalog caches/durable projections without per-edit code release. Request idempotency and concurrent version tokens protect mutation retry/publish schedules. Audit actor, authorized scope, timestamp, reason, old/new values, stable package/version IDs, effective boundaries and policy references; no PII/PIN/card data. Booking amendment has its own audit and agreed difference. Exact table/ETag/event designs RECOMMENDED, not approved core capability.

### Future implementation acceptance (not tests run here)
| ID | Scenario / required evidence |
|---|---|
| PK-AC01 | Authorized admin edits details, included duration and price; eligible customer catalog changes without application-code edit/release; config/audit evidence |
| PK-AC02 | Unauthorized/out-of-venue reader/editor/publisher cannot access or publish; edit privilege does not grant publish/archive or operational-policy change |
| PK-AC03 | Backend rejects noninteger/nonpositive durations, negative charges, unsupported/duplicate charged inclusions and capacity excess |
| PK-AC04 | Two-hour edit rejected under 180-minute minimum; separately authorized minimum/terms update required before shorter package eligibility |
| PK-AC05 | New eligible purchase resolves deterministic package version by sales time, service window and scope; boundaries and overlapping versions tested |
| PK-AC06 | Confirmed purchase preserves display/rate/inclusions/duration/buffer/policy/receipt/report snapshots after edits/deactivation/archive |
| PK-AC07 | Valid quote honors accepted terms; expired quote requires refreshed explicit acceptance; inventory hold tested independently |
| PK-AC08 | Duplicate/delayed capture events reconcile accepted quote/capturedAt/amount/currency; no extra booking/reprice/charge; unavailable slot goes exception/compensation |
| PK-AC09 | Scheduled edits and simultaneous admins produce atomic complete publication or deterministic stale/conflict failure; no partial combination |
| PK-AC10 | Included PS4/service/add-on never charged twice; configured exact extension-unit and guest-charge calculations validated |
| PK-AC11 | Deactivation prevents new quote sales according to approved cutoff while preserving issued-quote policy and existing reservations/history |
| PK-AC12 | Purchased amendment rechecks availability/cleaning/payment/consent and coordinates PIN/notification revision safely; catalog edit alone leaves active session/PIN unchanged |
| PK-AC13 | Historical reports use purchased snapshots/ledger refs and correct metric time basis, not current catalog prices or durations |

### Open decisions and provenance
[OD-17–OD-22](ARCHITECTURE.md#open-decisions) track proration/rounding/zero/taxes, price and two-person thresholds, scope/version precedence, quote/deactivation/capture timing, minimum-policy ownership and shared-fee/add-on overrides. S8 confirms core admin editability only; S1/S8 defaults remain initial draft values. Original PDFs missing and no production configuration exists. Documentation validation cannot establish these acceptance outcomes or hardware/legal approval.

### Bank payment — CN-KB-BANK-PAYMENT-001
Package editability CN-A12/PR-PKG-001 and existing approved/no-release requirement are unchanged. [Bank payment](PROJECT.md#bank-payments) snapshots package/version/display/session/buffer/guests/inclusions/extras/item lines/consent/policy/quote and receiving-instruction version into request. Bank quotes preserve applicable explicitly approved method fee treatment; the online LKR 100 initial example does not decide bank fee (OD-25).

The earlier capturedAt/timing discussion applies to gateway. Manual timeliness distinguishes declared initiated time, actual bank credit, submission and authorized verification; selected authoritative clock is OD-24, not implicitly review time. Accepted quote/currency remains protected from catalog changes while valid; expiry/re-quote acceptance and independent received-fund traceability follow the method policy. Bank review/verification never modifies packages, cancels sold terms, auto-amends bookings or extends PINs. New bank-funded purchased amendments still use the existing separate guarded quote/payment/refund/access workflow, without assuming a stored card.

<a id="bank-payments"></a>
## Bank Payments

Task CN-KB-BANK-PAYMENT-001 · 2026-10-14 (Asia/Colombo). Source [S9 user request](sources/CN-KB-BANK-PAYMENT-001-request.txt). Provenance **USER-CONFIRMED**; core Decision **APPROVED**, Implementation **NOT_VERIFIED**. Supporting controls/workflows/data design **RECOMMENDED**; numeric deadlines, fee/config/provider/operational choices **OPEN_DECISION**. No code, real account details/bank connectivity, transactions, money movement or review/hardware test evidenced.

### Core requirement and scope
**PR-BANK-001 / CN-C10 and CN-A13:** Customers can deposit/transfer funds to the business bank account, upload payment evidence, and obtain confirmation after an authorized administrator independently verifies and approves payment; the system notifies authorized administrators when review is required. Existing online gateway payment remains available.

**RECEIPT UPLOADED is not PAYMENT VERIFIED. PAYMENT VERIFIED is not automatically BOOKING CONFIRMED or ACCESS READY.** Bank deposit/transfer is distinct from bank IPG online gateway; do not forge a webhook or record bank credit as card capture. A customer document is a payment claim, not a CineNest-issued receipt or proof funds arrived. Post-confirmation financial acknowledgement/receipt comes from verified ledger and allocation.

Recommended launch scope: full accepted quoted payment before confirmation, request bound to package/room/session/guests/extras; no installment booking, wallet, transferable credit, open-date voucher, subscription or multi-booking shared-deposit entitlement. Partial funds still recorded; additional top-up handling requires an explicit policy (OD-27), not an installment product. Third-party payer name may differ legitimately; collect adequate matching context, never reject solely for name difference.

### Actors, permissions and configuration
| Actor | Proposed capabilities | Boundary |
|---|---|---|
| Customer | bank.request.create/read; payment.claim.submit for own booking/request | No cross-owner preview; cannot verify funds or allocate credit |
| Review staff | bank.review; bank.evidence.read within authorized venue scope | Can inspect/request information/await credit/reject claim; evidence access audited |
| Financial verifier/allocator | bank.verify and bank.allocate, independently granted | Requires business receiving-account facts; assignment is not approval permission |
| Resolution/correction staff | bank.resolve / bank.adjust | Controlled auditable corrections; cannot delete financial facts or bypass booking guards |
| Refund staff | payments.refund.request/approve; bank.refund.execute/reconcile as selected | Recipient verification and amount/operation controls; approval != sent/confirmed |
| Receiving-account manager | bank.account.manage separate from review | Versioned independently verified account changes, role/threshold choice OD-28 |
| Booking/access/notification workers | Narrow service scope | Process durable verified facts and eligible reservation only; no automatic broad admin grant |

Capability names/role allocation are proposals, not existing code. Bank settings expose verified business account identity/instructions via authenticated request-bound view, with instruction version/check timestamp/account-manager audit. Do not invent a live bank name, account number, support, bank fee or integration. Secrets/credentials never displayed or requested. Changes do not rewrite issued requests; emergency redirect requires controlled direct customer verification, never an unauthenticated message.

### Customer workflow
1. Choose package, room/session, guests/add-ons; backend resolves versioned quote, scope and pre-confirmation eligibility.
2. Select **Online Payment** (existing hosted gateway) or **Bank Deposit / Transfer**. Bank option only enabled after receiving instructions, manual-review capacity, fee and timing policy are approved/configured.
3. Create linked bank payment request plus bounded durable provisional inventory hold. Display request/reference, account-instruction version, exact accepted amount/currency/fee treatment, separate deadlines/review hours and actual hold status.
4. Customer deposits/transfers using instructions. Never request banking password, PIN, OTP or card security code.
5. Submit own receipt file and declared payment amount/date/time, bank reference if available, optional payer name and note. Declared facts remain distinct from independently verified credit; preserve each correction submission and timestamp.
6. Acknowledge submitted claim and durably queue reviewer notification/work. Show **Payment Under Review**, not Paid/Confirmed. Safe microcopy: “Receipt submitted for verification. Your booking is not yet confirmed. We will notify you after review. Please do not pay again.” Add “Your provisional hold expires at [date/time]” only when a valid hold actually exists.
7. Staff matches actual receiving-account credit, records verified fund fact and lawful allocation. If payment sufficient and reservation/eligibility valid, confirm one booking and queue notification/access provisioning. Otherwise **Funds Received / Booking Resolution Required**, never discard actual money.
8. Customer tracks separate review/payment/booking/access/refund outcomes and corrections/support. Do not invite payment against expired request; accept late evidence through reconciliation intake without promising inventory.

### Proposed reviewer queue and actions
Location **Admin → Payments → Bank Deposit Reviews** (proposed subsection, no route invented). Queue columns: request/booking/customer, venue/room/session, package version, expected/declared amount/currency, submittedAt, review status/age, assignee, hold expiry, overdue/exception flag and notification status. Filters: scope/room/session date, review/hold status, assignee/overdue, safe request reference search; server pagination and privacy-scoped searches.

Detail: restricted safe preview, declared versus verified facts, accepted quote/item lines/policies/package, instruction version, full submission/correction history, receiving-bank match, verified/allocated/unallocated balance, current inventory/eligibility, timeline/audit and notification state. Controls **Verify Funds and Approve**, **Request More Information**, **Await Bank Credit**, **Reject Payment Claim** (reason), **Resolve Booking/Amount Exception**. “Verify Funds and Approve” is a composite UI action with independently persisted funds and guarded allocation/confirmation; display each result instead of conflating them. Server result controls pending/success/conflict/error. Rejection of claim does not delete funds or prevent later independent credit discovery.

### Independent verification, matching and allocation
Require receiving-account identity and instruction version; bank-side transaction/reference (or controlled statement-entry identity), bank credit date/time, verified currency/amount, reviewer and reason/notes with evidence reference. Customer screenshot/email/OCR/provider notification alone cannot authorize credit verification. No current bank connection assumed; manual matching against the business’s own authoritative records is the launch recommendation. OCR can suggest fields only; bank feeds/APIs are future scope after official support/account/privacy evidence.

Recommended matching key: receiving-account identity + genuinely bank-assigned stable transaction ID where available. Otherwise staff records controlled statement identity/period plus unique statement-entry/line and verified credit details, with cross-statement reconciliation/deduplication and ambiguity review. Customer-entered reference is a matching hint, not a globally unique ledger key. Same receipt hash is a duplicate-risk signal, not evidence of payment or allocation protection.

Verified incoming fund fact persists once regardless of booking fulfillment. Allocation is a separate append-only record linked to fund/request/quote/currency. Lock/conditionally version fund, payment request, aggregate payment attempts and reservation; total allocated/refunded/reserved balance cannot exceed actual verified credit. Initial single-request allocation scope rejects claiming the same credit against another booking; any multi-booking shared allocation is a future approved extension, not default. Underpayment remains unallocated/partial satisfaction and outstanding due; overpayment allocates only quote due, remainder retained for controlled resolution. Incoming receipt verification and allocation are not two receipts of money.

For a composite approval: (A) persist independently verified unique fund fact and audit, even if inventory later conflicts; (B) in guarded local transaction dedupe allocation operation, check aggregate bank+gateway satisfaction, accepted quote/currency/eligibility and shared reservation inventory, append bounded allocation and confirm one booking if all guards pass; otherwise record payment/allocation/booking exception as appropriate. If enough funds but no inventory, keep verified funds separately and resolution case; never silently displace another booking. Durable outbox queues notices/access only after committed eligible confirmation. External failure cannot roll back/erase actual received funds. Repeated review actions and concurrent reviewers resolve same operation/version; image hashes are not concurrency guards.

Error/suspicion correction appends a reversal/adjustment of match/allocation with authorized actor/reason/original references. It does not delete bank credit or rewrite approved history; actual credit later reversed by bank is a separate verified bank reversal fact and linked resolution. Booking/access consequences are explicit safe incident/amendment actions, never occupant trapping.

### Holds, quotes and deadlines (unapproved values)
Separate configurable settings: minimum session lead time; payment deadline; evidence-submission deadline; review service hours/deadline; provisional/review-hold expiry and bounded extensions; quote/payment-request validity; overdue/escalation thresholds. Exact values **OPEN_DECISION OD-23**; 24-hour lead time is only an earlier suggestion/example, not approved or selected. Do not copy gateway 10–15 minute candidates into bank flow, or create indefinite review holds.

Durable bank holds use the same database-enforced room/session+cleaning reservation ranges as gateway holds/confirmed bookings/maintenance. Redis may cache, never sole long-hold record. Timely submission may transition to policy-bounded review hold; repeated uploads/corrections do not reset clock automatically. Show separately quote validity, request validity and whether/through-when inventory is reserved. At approval recheck reservation atomically; expired hold never authorizes displacement. Manual review creates a real staffed service commitment, hours and escalation staffing OD-29.

Timestamps separate: payment_initiated_at (declared unless independently evidenced), bank_credited_at, evidence_submitted_at, verified_at, allocated_at and booking_confirmed_at. Which timestamp satisfies timeliness is **OD-24**, not implicitly verified_at or notification arrival. No quote repricing to newest catalog at approval. Valid accepted quote honor remains recommended with method-specific review/request validity policy; after expiry clear re-quote acceptance, received funds still traceable. Operator delay after timely customer compliance: restore slot if available under policy, customer-agreed alternative or appropriate approved refund if service unavailable; never silently forfeit or assume new terms. Hold extension/exceptions remain bounded and audited.

### Package, eligibility and confirmation invariant
Request snapshots package/version/display/duration/session/buffer/guests/inclusions/extras/item lines/fee treatment/currency/policy/consent/quote validity and receiving-account instruction version. Protect [package terms](PROJECT.md#package-management); bank-method convenience fee requires OD-25 decision, neither automatically LKR 100 nor waived. No invented tax/bank surcharge. Show selected approved treatment before paying and preserve it.

**Payment is verified through either an authenticated supported gateway result or an authorized bank-reconciled manual-payment decision. Booking confirmation additionally requires sufficient allocated payment, valid reservation inventory, and applicable pre-confirmation eligibility.** Independent on-site original-ID checks remain a separate entry requirement; bank approval cannot bypass identity/age/consent/capacity/hours/physical-safety rules. Verified partial payment or unmatched funds do not satisfy full quote. No PIN release while payment unverified; confirmed purchase then uses existing acknowledged provisioning and purchased [session_start,session_end) validity. Provisioning failure is access pending/incident, not payment failed.

### Money and service exception matrix
| Situation | Required desired handling |
|---|---|
| Underpayment | Persist actual received credit, partial allocation and outstanding; full-payment launch does not erase partial money or authorize confirmation; top-up policy OD-27 |
| Overpayment | Allocate ≤ accepted due; excess unresolved/refund balance, never extra booking or recognized revenue |
| Same credit/multiple receipts or bookings | Bank-side credit dedupe and locked allocation uniqueness; receipt hash helps review only; reject second unauthorized allocation |
| Bank plus gateway payment | Track both verified sources, one booking satisfaction/reservation; route duplicate/excess funds to resolution/refund, no blind additional charge |
| Rejected claim then later bank credit | Append discovery/reopen reconciliation; received money stays recorded |
| Wrong account/currency, missing reference, unmatched credit | Explicit matching exception; no invented FX/credit; correct declared details with history, only actual business credit recorded as received |
| Unreadable/malicious/suspicious evidence | Quarantine/safe correction/restricted review; no approval from OCR/hash |
| Expired/cancelled session with funds | Financial fact retained; agreed alternate/refund/support, never automatic new booking or silent forfeiture |
| Notification/review staffing delay | Work remains visible; delivery retry and overdue/escalation; operator accountability, no reset of customer compliance time |
| Access install failure | Payment verified + confirmed booking + access pending/incident; bounded recovery, no false payment reversal |
| Erroneous approval | Append reviewed adjustment/reversal and safe booking incident; never delete financial history |
| Bank refund | Separate requested/approved/initiated/sent/confirmed/failed/unknown; verify destination, outgoing evidence and actual completion; approval not completion |

No card token assumed for bank customer; automatic damage card re-billing is unavailable merely because bank booking was approved. Any alternate damage payment policy requires independent approval. Refund recipient identity/third-party payer/authority and high-risk controls remain OD-28; avoid directing refunds based only on a newly messaged account number.

### Security and instruction lifecycle
Authenticated owner/scoped uploads; proposed JPEG/PNG/PDF with approved size/retention limits **OD-26**. Validate true content type, generate private object keys, scan/quarantine and restrict PDF/image safe preview (no active document execution); approved storage/private encryption/short scoped signed links/access audit and deletion lifecycle. Receipt-upload requirements do not substitute for physical original-ID entry checks. Preserve original submissions for controlled review subject to approved retention, not infinite storage.

Keep raw receipt/statement/customer payer data, bank instructions/details, credentials and PINs out of public URLs, ordinary logs, event payloads and notification attachments. Notifications use authenticated links; instruction versions change only through separately authorized independently verified bank-account management. Evidence-view/review/verify/allocate/refund/account-change permissions distinct. Exact roles/approval limits independent review are recommendations or OD-28, not blanket Admin access. Audit account changes, evidence access, match/reject/approve/adjust/allocate/refund with actor/time/reason/scope/correlation and redacted before/after. No real bank setting changed here.

### Notifications and reporting
Durable customer submission acknowledgement, correction/await-credit, verification outcome, booking outcome, expiry and refund progress. Durable admin new-review, overdue, unmatched-funds and access-failure alerts with scoped deep links; send retries/bounded failure escalations never delete queue work. A sent notification does not verify funds, clear claim, confirm booking or prove PIN installed. In-app review queue remains authoritative; no sensitive attachments or credentials.

[Bank reporting](DESIGN.md#charts-metrics) defines pending-review age/population, verified credit, booking allocation, unmatched/excess and refunds/channel breakdown. Never use uploaded/declared amounts as collections; verification+allocation is one incoming credit with two processing timestamps. Keep bank_credited_at, verified_at, allocated_at and session_start_at separate. Collections ≠ recognized service revenue. Historical package/duration reports read immutable purchase snapshots; LKR/Asia/Colombo and existing chart semantic colors/authorization unchanged.

### Proposed architecture and acceptance
Within Payments (request/evidence/verified bank credit/allocation/review/refund/instruction metadata), Booking (durable hold/guarded confirmation/snapshot), Notifications, Access and Audit; no second booking system/microservice. Conceptual names/APIs/events are unimplemented. [Data/API contracts](ARCHITECTURE.md#data-api) detail safe evidence-source events and local atomic/durable boundaries. State-machine specification follows; all transitions are RECOMMENDED design and have actor/permission/evidence/guard/side effect/timeout/retry/audit. No numeric deadline approved.

#### receipt_review

| Transition | Actor / permissions | Evidence | Guards | Side effects | Timeout | Retry | Audit |
|---|---|---|---|---|---|---|---|
| none → submitted | Customer / payment.claim.submit, own request | Authenticated allowed upload and declared details; evidence submission timestamp | Valid own request or explicitly late-claim recovery; private scan/quarantine | Immutable submission revision; durable reviewer work/acknowledgement | Upload/submission deadline configurable; late claim retained, no hold reset | Retry same submission ID/idempotency; preserve history | Actor, request/submission refs, declared facts, correlation |
| submitted → review_required/quarantined | Upload worker / service scope | Actual file validation/scan outcome | File safe to preview; quarantined cannot be opened ordinarily | Safe preview or isolated quarantine; queue not dropped | Scan timeout pending/unknown with staff escalation | Bounded scan retry; no payment approval from scan | Scan/result/version refs; no raw image |
| review_required → reviewing | Reviewer / bank.review, venue scope | Assignment and current record version | Authorized reviewer, conditional version/assignment claim | Review ownership recorded; no fund allocation | Assignment timeout configurable; reassign without resetting customer deadline | Concurrent claims return conflict/current assignee | Reviewer/time/assignment history |
| reviewing → information_requested/awaiting_credit/rejected_claim | Reviewer / bank.review | Safe reason, receiving bank query if available | Insufficient matching/credit or suspicious/unreadable claim; rejection is not denial that money may later arrive | Customer correction/credit/rejection status and durable notice | Review/correction due times policy open; late funds trigger new reconciliation | New submissions retained; rejection reversible via auditable new decision | Reason/evidence/previous decision refs |
| reviewing/awaiting_credit → funds_matched | Reviewer / bank.verify | Independent receiving-account record and verified fund ID | Currency/credit identity and match sufficient, not screenshot/OCR; credited funds persisted separately | Link verified fund to claim; allocation/payment status checked separately | Review overdue escalates; no promised booking | Idempotent match; original bank fact retained | Bank match, reviewer, decision/version |
| information_requested/rejected_claim → review_required | Customer or reviewer / own submit or bank.review | New correction or independently discovered later credit | Preserve prior submissions/decisions; no deadline reset | Append history, reopen review/reconciliation | Late claim stays traceable even if inventory expired | Deduped reopen with new evidence ID | Reopen actor/reason/parent decision |

#### verified_funds_allocation

| Transition | Actor / permissions | Evidence | Guards | Side effects | Timeout | Retry | Audit |
|---|---|---|---|---|---|---|---|
| unmatched bank record → verified_unallocated | Reviewer / bank.verify | Receiving-account identity, bank-side reference/controlled statement entry, credit date, amount/currency, notes | Independent bank credit uniqueness/authentication within controlled process | Append immutable incoming bank fund ledger fact even if booking unavailable | No funds expiry; unresolved balance escalation policy open | Deduplicate bank-side identity, not customer ref/file hash | Verifier/evidence/credit identity and recordedAt |
| verified_unallocated → allocated/partially_allocated | Reviewer / bank.allocate (or approved verify command) | Accepted quote/request refs, sufficient outstanding balance | Lock fund/request; allocation ≤ available credit and due; initial no shared-deposit multi-booking scope | Allocation ledger append; payment satisfaction projection; excess remains unallocated | No silent forfeit; unresolved remainder tracked | Logical operation key + unique allocation constraints/versions | Fund/request/allocation refs, exact amounts and actor |
| allocated → adjusted/reversed allocation (new record) | Authorized correction reviewer / bank.adjust | Error/suspicion decision and linked original allocation | Approved correction process; no delete/overwrite bank receipt fact | Append compensating allocation entry; recalc satisfaction/booking incident, no egress trap | Incident/refund/recovery deadlines open | Idempotent correction ID; dual control threshold open | Old/new ledger refs, reason, reviewer, resulting incident |
| verified_unallocated/excess → refund_resolution | Finance / payments.refund or resolution scope | Verified balance, destination and approved resolution | No double allocation/refund; customer accepted resolution if alternative service | Link refund/resolution operation, funds remain traceable until completion | Escalation configured; never erase received money | Reconcile outgoing transfer before retry | Destination-check/result and ledger refs |

#### payment_request_satisfaction

| Transition | Actor / permissions | Evidence | Guards | Side effects | Timeout | Retry | Audit |
|---|---|---|---|---|---|---|---|
| draft → awaiting_payment | Customer / own bank.request.create | Versioned quote, receiving instruction version, scope/session/policy refs | Bank method enabled, lead time/deadlines approved, provisional inventory available | Immutable request snapshot/reference and durable bounded reservation hold | Separate payment/submission/quote/hold deadlines; no invented duration | Idempotent request creation | Quote/package/account instruction/hold IDs |
| awaiting_payment → under_review | Customer / payment.claim.submit | Submission revision timestamp | Timely under approved policy to qualify for bounded review hold; late goes resolution | Review work; hold condition displayed accurately, not Paid | Review service hours/deadline/hold bounded; repeated upload never extends automatically | Submission dedupe; do not request another payment blindly | SubmittedAt/hold transition and scope |
| under_review → satisfied/partially_satisfied | Reviewer / bank.verify + bank.allocate as permitted | Verified ledger allocations in accepted quote currency | Accepted quote/payment timing policy; total allocated capped at due; no latest-price lookup | Payment satisfaction only; booking transaction guard separately evaluated | Insufficient balance remains outstanding, no paid-in-full confirmation | Aggregate allocations idempotent; cross-method payment lock | Allocation/quote/verification refs and outstanding balance |
| awaiting_payment/under_review → expired/cancelled_resolution | Scheduler or owner / scoped request policy | Deadline/cancel facts | Expiry stops new payment invitation; verified credits retained; pending claims remain reviewable | Release hold when policy requires, resolution queue for late claims/funds | No indefinite extension; operator-delay escalation/open resolution | Dedupe expiry; recover with explicit re-quote/customer acceptance | Expiry/cancel/time and retained claim/ledger refs |
| expired/rejected resolution → funds_received_booking_resolution_required | Reviewer / bank.verify | Later verified actual credit | Request no longer eligible or quote/inventory conflict | Persist received funds; alternative/refund/support, not failed payment | Resolution SLA open; no silent forfeiture | Idempotent ledger and incident, no new booking automatically | Credit/exception/customer agreed resolution refs |

#### reservation_booking

| Transition | Actor / permissions | Evidence | Guards | Side effects | Timeout | Retry | Audit |
|---|---|---|---|---|---|---|---|
| available → provisional_bank_hold | Booking service / bank.request.create scope | Request/quote/config and room range including buffer | Database-enforced no conflict with gateway/manual holds, maintenance and confirmed bookings | Durable hold in same Booking inventory; no Redis-only guarantee | Exact hold policy OPEN_DECISION; bounded initial/review phases | Idempotent hold ID and conditional range writes | Range, expiry, policy, request refs |
| provisional_bank_hold → bounded_review_hold | Booking service / service scope | Timely submission and policy version | Current hold and policy permits review interval; repeated upload not reset | Controlled bounded extension/transition; show reserved vs not reserved | Review deadline/staffing gate; release on approved expiry | Version/transition key prevents repeated extensions | SubmittedAt/policy/old-new expiry |
| held → confirmed | Booking service / authorized verified payment decision | Sufficient allocated gateway/bank payment facts and accepted quote | Atomically validate inventory/current reservation, pre-confirmation identity/age/consent/capacity/hours; manual reviewer cannot bypass | One immutable booking snapshot; durable notifications/access work | Access result separate; unknown command/notice outcomes tracked | Request/booking identity and unique guarded confirmation | Evidence source, allocations, reservation/eligibility snapshot |
| expired hold + received funds → resolution, not displacement | Reviewer + Booking service / resolution scope | Verified credit, expired range and availability check | Never displace another confirmed booking; restoration only if available under policy | Customer-agreed alternate/refund if service unavailable; retain fund fact | Operator-caused delay after timely compliance escalates accountable staffing | Single resolution operation, explicit alternative/re-quote acceptance | Cause/timing/attempted restore/customer agreement |
| confirmed → cancelled/amended revision | Owner or booking agent / existing change permissions | Purchase policy + consent + delta quote and payment/refund facts | Existing amendment/cancel guards; bank method is no bypass | Durable allocation/refund/access revision, preserve history | Partial result incident; independent egress intact | Existing idempotent revision/compensation workflow | Original/new snapshot and financial/access refs |

#### access_provisioning

| Transition | Actor / permissions | Evidence | Guards | Side effects | Timeout | Retry | Audit |
|---|---|---|---|---|---|---|---|
| not_requested → requested/pending | Access worker / service scope | Confirmed booking with sufficient verified allocated payment | No PIN release while payment unverified; accepted session window and tested lock capability | Durable credential install; protected instruction delivery when eligible | Bounded before-arrival retries; expiry prevents stale install | Same credential/command version, reconcile before retry | Booking/allocation/credential/command refs, no PIN |
| pending → installed/failed/unknown | Authenticated adapter / device scope | Actual acknowledgement/status lookup or safe failure | Never infer installed from dispatch or bank approval | Access-ready only with verified install outcome; payment remains verified on failure | Incident/escalation if unresolved; no payment-failed fiction | Bounded retry/status reconciliation | Device evidence, observation time and incident |
| installed/active → expired/revoked | Access schedule/authority / existing scope | Purchased session end/cancel/security decision | Keep purchased validity, independent egress; no bank review override | Deny new entry safely; actual revocation acknowledgement tracked | Offline revoke remains unknown until evidence | Idempotent command/version; no replay of expired action | Reason/window and actual device result |

#### bank_refund

| Transition | Actor / permissions | Evidence | Guards | Side effects | Timeout | Retry | Audit |
|---|---|---|---|---|---|---|---|
| resolution → requested | Customer/finance / own request or payments.refund | Verified unallocated/excess or eligible allocation/refund-policy snapshot | Refundable balance, currency and legitimate recipient; no card token assumed | Separate refund case; bank receipt/ledger retained | Policy review deadline open | Idempotent request and balance reservation | Reason, funds/booking refs and requester |
| requested → approved/rejected | Reviewer / payments.refund.approve | Destination check, entitlement/amount/currency and review | Approval threshold/account verification policy selected | Approval only, no refunded flag | Escalate review delay; preserve reason/history | Version conflict check; append decision | Approver, amount/destination verification ref |
| approved → initiated → sent | Finance operator / bank.refund.execute | Authorized outgoing transfer instruction then bank-side sending evidence | Locked refundable amount; independent controls if policy requires | Persist outgoing operation/reference; neither approval nor initiation proves final transfer | Unknown send outcome → bank reconciliation before resend | Same operation ID; prevent duplicate outgoing refund | Executor/approval/outgoing transaction/time refs |
| sent/unknown → confirmed/failed | Reconciler / bank.refund.reconcile | Receiving/outgoing bank settlement evidence appropriate to selected bank | Supported verified completion/failure; do not invent connectivity | Final outgoing ledger fact or safe retry/incident; failure retains obligation | Bounded reconciliation and escalation | Bank lookup before retry, no blind repeat transfer | Confirmed/failedAt, bank reference and reconciliation evidence |

### Future implementation acceptance (not run in this task)

| ID | Scenario | Evidence needed |
|---|---|---|
| BP-AC01 | Successful bank approval | Own request, independent receiving credit, full allocation/current valid inventory/eligibility → one confirmed snapshot, separate acknowledged access |
| BP-AC02 | Partial/excess/wrong funds | Persist partial/excess credit, cap allocation, reject wrong currency/account proof, no full-paid/extra revenue fiction |
| BP-AC03 | Duplicate receipt/credit/approval | Hashes do not authorize; bank-side dedupe, repeated operation and simultaneous reviewers allocate once |
| BP-AC04 | Cross-user/scope denial | Own upload/preview and reviewer venue/permission gates; assignment does not grant verify/account/refund power |
| BP-AC05 | Mixed gateway/bank | Record both sources, one reservation/quote satisfaction, excess resolution; no forged webhook/card token |
| BP-AC06 | Stale package rates/expiry | Accepted quote/version/fee/instruction retained; clear accepted re-quote after expiry; no latest rate substitution |
| BP-AC07 | Expired hold/operator delay | No displacement, timely compliance evidence separate from reviewAt; available restoration/agreed alternative/refund, no forfeit |
| BP-AC08 | Malicious/corrected evidence | True type/size/quarantine/safe preview, correction history/late claims; OCR alone never approval |
| BP-AC09 | Instruction/account changes | Version old requests; independent changes and controlled verified emergency communication; no live account overwritten |
| BP-AC10 | Notification failure | Claim stays in queue, bounded retry/escalation and accurate submitted/under-review labels; no sensitive attachment |
| BP-AC11 | Access failure/safety | Verified payment remains, incident/retry, no PIN until eligible confirmed provisioning; egress and original-ID checks intact |
| BP-AC12 | Refund/correction | Destination/outgoing proof, no completed refund from approval, unknown send reconciles before retry, append correction audit |
| BP-AC13 | Historical reports | Declared amounts excluded, credits counted once, allocations/excess separated, timestamps/quote snapshots/recognition basis correct |

### Open decisions and source limits
OD-23–29 in [decision register](ARCHITECTURE.md#open-decisions) track lead/payment/submission/review/hold validity, time basis, fee treatment, upload/retention, matching/allocation/top-ups, roles/account/refund thresholds and operational-delay staffing. All owners TBD. Suggested 24 hours and gateway hold candidates are not bank defaults. Original PDFs missing and not rewritten; no banking/provider/legal claim inferred. Core USER-CONFIRMED does not approve every supporting proposal or imply implementation. [ADR-004](ARCHITECTURE.md#adr-004) records the gateway-only wording correction and separate financial state semantics.

<a id="mvp-scope"></a>
## MVP scope and customer demonstration responsibilities

S17 requests phased delivery planning, not product execution authority. [PROGRESS P0–P10](PROGRESS.md#mvp-roadmap) owns74 planning criteria, one delivery-home projection for all92 canonical requirements and links to their existing test/task IDs. Preserve27 features and detailed business/package/bank rules above. Approved core remains hybrid visuals, editable packages and bank-review capability; other target functionality retains its existing draft/recommended status. Loyalty/referrals/promotions remain full requirements; execution is owner-deferred for initial commercial release under OD-08, with future commercial rules still unapproved. Approved execution deferrals: loyalty, referrals and promotions for initial commercial release; see [owner decision](#engagement-execution-deferral). Full scope retained. A proposed one-venue/representative-room pilot is not scope reduction or evidence multi-venue isolation is unnecessary.

Customer outcomes progress from discovery/versioned offers through valid inventory/quotes, eligibility, independently verified money, amendments/refunds, timed access, safe physical turnaround, truthful reporting and supported handover. [D0–D6](PROGRESS.md#customer-demonstrations) reviews happen during development, with held and accepted scope recorded independently. Product/owner and customer reviewers must be assigned for each scoped acceptance; finance and qualified physical/safety reviewers remain separate responsibilities, all named people TBD. No invitation, agreed meeting date, staffing commitment or completed demonstration is established. Planned tests/design artifacts cannot meet acceptance until actual evidence exists.

<a id="room-operating-decisions"></a>
### Approved operating and content direction — OD-04 / OD-10 / OD-14

Owner approval recorded 2026-10-16 from the current instruction; exact original questions and prior statuses are preserved in the [decision registry](decisions/cinenest-open-decisions.json). These three policy decisions are APPROVED; implementation and physical/legal acceptance remain NOT_VERIFIED. No CN-ROOM-001 implementation authority is granted.

- **OD-04:** MVP operations are staff-supported. Responsible personnel perform or supervise required check-in, physical cleaning, room-readiness confirmation, maintenance intervention, incident and emergency response. Do not claim fully staffless operation. A timer, door event or device acknowledgement never certifies an empty, clean or safe room. Emergency egress is independent of application, payment, network and credentials. Detailed staffing levels, responder drills and physical acceptance remain separate gates.
- **OD-10:** Customer sessions end by configured venue closing unless an explicitly approved exception applies. Cleaning/reset may extend after closing only when an approved staffing/operational process supports it; that interval is never sellable viewing time. Customer start/end, cleaning buffer and inventory blocked-until remain distinct. Interpret boundaries in venue-local time. No illustrative operating hours or buffer duration is approved as a default; special-day policies remain unresolved. Without the required post-close approval, configurations must not imply permission for post-close operation.
- **OD-14:** Restrict media/content offerings until commercial rights and provider terms are independently verified. Neutral physical capabilities (projector/display, sound, inputs, equipment/console compatibility and approved facilities) may be described. Do not advertise unverified screening/streaming/gaming-content entitlements, or treat consumer subscriptions as commercial exhibition rights. Independent licensing/legal review remains a separate acceptance gate; this is not legal certification.

The [bounded room implementation proposal](ARCHITECTURE.md#room-scope-proposal) remains PROPOSED/BLOCKED for separate owner approval. These approvals select policy direction, not physical acceptance, production defaults, package content rights or operational staffing commitments.


Historical pre-approval wording below is retained for source provenance only; the approved operating decisions above supersede its unresolved-policy statements.

> | BR-01 | LKR; Asia/Colombo; operating window 09:00–24:00 local | End is next-day midnight; customer session must end by closing under this draft. Cleaning beyond closing remains OD-10. |
> `session_end = session_start + purchased_duration` and `blocked_until = session_end + cleaning_buffer`. Reservation blocking interval is **[session_start,blocked_until)**; guest access interval is **[session_start,session_end)**. Distinguish the two in APIs, calendars, UI and device scheduling. Back-to-back session beginning exactly blocked_until is permissible only when readiness is cleared. Operating checks use venue-local calendar boundaries; storage uses UTC instants with original timezone/config version. Cleaning ending after midnight needs OD-10 resolution.

### Bounded room implementation evidence

CN-ROOM-001 implements only the approved catalog/configuration portion of CN-C01/CN-A03/CN-A04; [technical boundary](ARCHITECTURE.md#room-implemented-boundary) and [evidence](PROGRESS.md#room-implementation). No real photography, prices, availability, reservations, package publication or physical readiness is inferred. Full existing-reservation-impact acceptance for CN-A03 remains future; no requirement or later task is dropped. OD-04/10/14 policies are unchanged; physical, operational and licensing acceptance remain separate.

<a id="package-bounded-approval"></a>
## Owner-approved CN-PKG-001 policies — 2026-10-16

Current owner instruction and attachment approve the preceding conversation proposal and explicitly authorize only CN-PKG-001. Exact request SHA-256 and scoped decision payloads are retained in existing decision/task registries. OD-17/18/21/22 remain globally OPEN_DECISION; boundedPackageApproval satisfies only this task's draft gates. No source PDF verification, published commercial terms or whole future plan approval is inferred.

- OD-17: LKR scale2, integer minor units/checked overflow, reject excess decimal precision rather than rounding; positive base and nonnegative supplementary charges; positive integer durations, whole-unit extension-only model/no proration. Unpublished draft increases/decreases allowed. Zero-base packages, discounts, tax, convenience fees, refund calculations and final payable quotations remain unresolved. No illustrative selling amounts seeded. Previews show known package components and separate unselected optional rates; no payable total.
- OD-18: package.read and package.edit; edit implies same-venue read/preview. Create/edit/duplicate require edit; read/preview/history/options require the applicable read/edit grant. Initially one venue per draft; no cross-venue copying/shared administration, grant stitching or admin bypass. Current eligibility/validity, optimistic revisions and attributable audit required. No publication approval needed for saving an unsellable draft. Final role bundles, publish/deactivate authority, published-price thresholds and two-person publication review remain open.
- OD-21: Owner explicitly approves initial configurable minimum 180 customer minutes, not missing-PDF evidence. Rooms owns immutable approved policy revisions/effective time/provenance. Missing policy blocks validated save/preview; included duration must satisfy current minimum. Package editing cannot alter policy. Changes require revalidation, future publication rechecks it, and future quote/purchase workflows preserve their terms. No global engine or policy administration API. Controlled initial bootstrap may be explicitly configured; no implicit venue seed or live production operation is authorized.
- OD-22: Pricing owns shared service definitions/immutable rate references. Each package service is INCLUDED or OPTIONAL; included never creates a second charge. Fixed per-session optional units; no arbitrary package overrides/shared-master administration/fee or tax engine. Room compatibility comes from Rooms configuration, not live availability/content rights. No approved definitions means no selectable extras. Broader shared-fee, final quotation and publication decisions remain their existing gates.

[Implemented boundary](ARCHITECTURE.md#package-draft-boundary) and [actual evidence](PROGRESS.md#package-draft-implementation) cover only drafts. Core package editability is demonstrated without per-edit code release; full PR-PKG-001/CN-A12/PK-AC01 customer publication and later purchase scenarios remain future. No approved requirement is removed or silently deferred.

<a id="publication-approved-policy"></a>
## Approved bounded publication policies

OD-17: Indicative-only LKR exact components, unresolved tax/fees disclosed, purchasable=false; no zero-base/discounts/overrides; sales deferred
OD-18: Separate venue publish/deactivate; independent exact-revision author/publisher; content/scope/dates/hash/reason bound; current authority rechecked including activation; no edit implication or grant stitching
OD-19: Immutable single-venue versions, frozen room set; separate half-open sales/service intervals; venue-local conversion rejects DST gaps/ambiguity; reject intersecting room/sales overlap; explicit atomic replacement; durable fail-closed activation/recovery; quote honor deferred
OD-21: Rooms current/known future effective policies authoritative; initial180 unchanged; publication/activation/catalog revalidation; persist invalidation; restoration requires new publication approval; no policy API
OD-22: Freeze shared selected rate/display/mode/currency/basis/amount; INCLUDED zero additional; OPTIONAL displayed separately; current service/room compatibility; no auto-upgrade or fee engine
Owner authorization SHA256 f27c9494bea4951f6d8c66abe001f01d0813d5bc82556a114109880aeb5b18a2. Earlier draft approvals preserved; all wider decisions remain open. Publication means indicative catalog, not commercial sale. Full purchase/quote acceptance deferred to owning endpoints.

<a id="inventory-approved-policy"></a>
## Owner-approved bounded inventory policies

CN-BOOK-001 owner approval is retained at [PROGRESS](PROGRESS.md#local-development-maintenance) and explicitly reconfirmed for implementation in the current conversation. OD-09's inventory subset approves configurable initial **600 seconds (10 minutes)**, expiry at the earlier of creation plus configured TTL and customer session start, using fresh PostgreSQL time after locks. Browser countdowns, retries, logout and abandonment never extend a hold. An idempotency replay returns the original hold, including terminal state; another hold requires an explicit new request/key. No bank deadline/provider timing is selected.

OD-21's Booking subset uses Rooms-owned current and known future effective minimum policy throughout the intended session. Missing or incompatible policy fails closed. Unpaid holds are revalidated on reads, commands and reconciliation; expiry or invalidity releases the inventory block and records an attributable transition atomically. Never rewrite the accepted duration or cleaning buffer silently. Broader minimum-policy administration/precedence remains unresolved. OD-10 applies unchanged: customer time ends by venue closing; post-close cleaning requires approved staffing/process evidence; missing configuration fails closed. Future nonoverlapping inventory is not certification of physical readiness.

Only eligible associated synthetic/test accounts may hold their own inventory in this slice, at most one ACTIVE hold per account. Explicit server-configured create-rate limits and provenance are required; absent configuration disables creation. Staff inspection requires an applicable inventory.read grant at the target venue; other permissions do not imply that grant. No production admission, financial terms or role-administration policy is approved.

<a id="quotation-approved-policy"></a>
## Approved synthetic quotation policy — CN-QUOTE-001

Owner instruction 2026-10-16 and attachment 51bdfb3e-a05e-4f12-acb7-59f4ec9d5bd5 approve only bounded synthetic OD-17/20/22/25 policies (existing decision registry retains provenance and wider OPEN decisions). LKR integer minor units, positive base/nonnegative supplements, whole extension units; no proration, rounding, discount or package override. Frozen published prices/service-rate selections; INCLUDED zero extra, OPTIONAL PER_SESSION quantity0/1. Versioned explicit zero CineNest-added BANK/GATEWAY fee is independent of external provider costs; method changes require a new reviewed revision. Missing applicable policy fails closed.

Only explicitly labelled isolated development/test tax fixtures are permitted; no Sri Lankan commercial tax rate/exemption/applicability is approved. Real commercial issuance, real customer acceptance, checkout, payment and booking confirmation remain disabled. Synthetic quote acceptance is not a purchase or booking. Expiry never exceeds original hold expiry; no renewal/latest-price substitution. Ordinary catalog edits/withdrawal preserve issued snapshots; operational invalidity and expiry deny unsafe acceptance. Wider tax, payment/provider timing, refund and commercial acceptance gates remain open. [Technical boundary](ARCHITECTURE.md#quotation-boundary).

<a id="synthetic-verification-policy"></a>
## Bounded booker verification approval

Owner 2026-10-17 approves OD-03/05 only for CN-VERIFY-001 synthetic manual review. Initial minimum booker and attendee age18 is a business rule, not independently verified law. Digital submission belongs to the quotation owner only; no delegation, transfer, Google/OCR approval or automatic age exception. Human decisions require attributable reasons; corrections retain history and a changed booker requires new verification. Rejection is distinct from account suspension. All-guest original documents, staffing and physical admission remain separate gates. Real-person processing, production retention/provider/region and qualified legal/privacy acceptance remain unresolved. [Technical boundary](ARCHITECTURE.md#verification-boundary); [bounded evidence](PROGRESS.md#verification-implementation). Full OCR assistance remains planned, disabled in this slice.

<a id="synthetic-bank-request-policy"></a>
## Approved synthetic bank request policy — CN-PAY-BANK-001

Owner approval 2026-10-17 permits internal dry-run requests using current accepted synthetic BANK quotations and current synthetic digital verification. Zero CineNest-added synthetic BANK surcharge stays explicit; external costs and commercial fees remain unresolved. Real instructions, receipts, payment collection, independent credits, allocations, confirmation and refunds are excluded. A claim/receipt/review is not proof of money.

Distinct configured test request/initiation/submission/review/inventory/escalation deadlines and venue-local review windows have no production defaults. Only server evidence-finalization establishes receipt-submission timeliness; an empty claim or customer-declared payment time cannot establish it. Reuploads/corrections/review delay never renew inventory. Late claims remain reviewable with actual expired/released inventory shown. No displacement or silent forfeiture. Physical admission remains separate.

Synthetic receipts are built-in visibly watermarked JPEG/PNG fixtures only, two per submission,5MiB each,20MP decoded. PDF/real receipts fail closed. Synthetic private retention/deletion, simulated scanning and local encrypted storage do not qualify production financial privacy/scanning/backup obligations. Customer ownership and current exact venue review/evidence/escalation grants apply; no self-review, administrator bypass or grant stitching. Reviewer actions cannot verify funds, change receiving accounts, allocate, refund or confirm bookings. Full bank requirements and BP-AC01–13 remain unaccepted. Technical contract: [approved boundary](ARCHITECTURE.md#bank-request-boundary).

<a id="synthetic-bank-ledger-policy"></a>
## Approved bounded synthetic financial policy

Owner attachment 5030b7c9-38bf-4189-9705-39caebae3640 approves CN-PAY-BANK-002 only. Independent synthetic creditedAt determines credit timeliness; declared/submitted/reviewed/verified/allocated/confirmed clocks remain separate. Request-bound accepted terms survive original quote TTL only within valid request and inventory; delays/late discovery never restore inventory. Multiple verified top-ups may fund one request; each credit funds one request, allocations capped to credit and accepted outstanding, excess/unmatched/disputed facts retained. Independent verifier/allocator and correction approval require current scoped synthetic authority. Durable exceptions retain funds after confirmation failure. Real banking, commercial terms/timing, staffing/SLA/compensation/refunds remain open and disabled. [Technical scope](ARCHITECTURE.md#bank-ledger-boundary); no full requirement/phase/customer acceptance inferred.

<a id="manual-payment-first"></a>
## Owner-approved manual-payment-first direction

Approval source: owner's explicit instruction dated 2026-10-17, “I approve the phased manual-payment-first direction.” This is a roadmap/execution-priority decision only. Initial intended commercial payments are manual bank transfer/deposit with independent staff verification; hosted online gateway development is deferred to a later stage. The full MVP and all gateway requirements, research and prior bounded decisions remain retained. Existing synthetic bank software is not qualified for real commercial use.

Approved development direction: (1) source and accountability readiness; (2) commercial manual-payment readiness; (3) manual-payment booking and customer services; (4) physical operations and customer acceptance; (5) hosted online payment gateway integration. This priority overlay does not replace P0-P10 or D0-D6, reduce acceptance scope, authorize implementation or change task dependencies. [Execution interpretation](PROGRESS.md#manual-first-phases) and [dependency controls](ARCHITECTURE.md#manual-first-dependency-impact).

A real manual payment path requires approved receiving-bank instructions, customer claim/private evidence, independent incoming-bank-credit verification, authorized allocation, guarded booking confirmation, financial reconciliation and accountable late/unmatched-funds handling. Receipt reviewed, funds verified, funds allocated and booking confirmed remain separate facts. A receipt upload never establishes payment success. Money evidence survives failed booking confirmation; expired inventory is not silently revived. Existing financial separation, refund obligations and independent emergency-egress requirements remain intact. This direction enables no real collection, commercial issuance, production deployment, live delivery or physical operation.

<a id="recovered-source-reconciliation"></a>
## Recovered S2–S4 source reconciliation — 2026-10-17

Owner conversation “CN-GATE-001 — Source Confirmation and Reconciliation” confirms the exact historical versions in the [source register](sources/cinenest-source-register.json). Local SHA-256 and pdfinfo verified S2 26 pages, S3 14 pages, S4 12 pages; all readable and unencrypted. S3 is image-only: all 14 slides visually reviewed. S2 English terms and parallel-language sections and S4 Sinhala/English text and architecture image were inspected; legal translation equivalence and authorship are not certified. Historical missing-source records remain historical. These are evidence, not current commercial/legal/privacy/safety policy approval.

| Source evidence (physical PDF pages) | Reconciliation and retained authority |
|---|---|
| S2 pp5–6; S3 pp2/10–11; S4 pp3/9–11: staffless automation, exit/reset assumptions | OD-04 staff-supported operations supersedes staffless claims; cleaning/readiness needs personnel. Door events, timers and acknowledgements cannot certify physical readiness. Independent emergency egress remains mandatory. |
| S2 p4; S3 p5; S4 p6: hours/session plus cleaning | OD-10 separates customer start/end, reset buffer and inventory blocked-until. No illustrative hours or buffer becomes a global default; venue-local time and special-day gates remain. |
| S2 p1; S4 pp6–8: streaming/game offerings | OD-14 permits neutral physical capabilities only until appropriate commercial rights/provider terms are verified. Consumer subscriptions do not establish exhibition rights. |
| S2 pp4–5; S3 pp4/6/14; S4 pp4–6: Redis/JWT, alternate stack, fixed prices | Approved stack/database sessions and durable work prevail; Redis deferred. CN-BOOK-001 PostgreSQL V6/10-minute hold governs. Approved versioned package/quote policies prevail over sample rates; no new commercial defaults. |
| S2 pp5/8–9; S3 p9; S4 pp8–9: webhook confirmation, saved-card damages/refunds | Manual-payment-first remains approved; receipt reviewed, funds verified, allocated and booking confirmed are separate. No automatic rebilling/forfeiture/refund rule approved from source text. PayHere remains BLOCKED; synthetic evidence is not commercial qualification. |
| S2 pp2–3/7–10; S3 p8; S4 pp7–8/12: OCR/age, refusal, legal and privacy claims | CN-C05/CN-NFR-02 and OD-03/05 retain qualified admission/privacy/legal gates. Real IDs/OCR remain disabled. Source legal assertions, disclosure claims and translation equivalence are not verified law or approved policy. |
| S2 pp6/10; S3 pp10–12; S4 pp9–12: hardware guarantees, broad admin control and passcode logs | CN-NFR-05 physical inspection/offline/safety evidence remains external. Scoped grants and sensitive-data redaction prevail; no raw PIN logging or unrestricted administrator bypass. |
| S3 p13: referral rewards | Existing loyalty requirements remain; no reward values or new task/dependency inferred. |

No requirement/test-plan counts or dependency edges changed. Detailed legal claims, content licensing, staffing levels and hardware acceptance remain their existing gates. Source custody, admission/operations, privacy accountability, qualified privacy/legal review, physical safety, cleaning/maintenance and manual-payment finance still require named appointments with accepted authority/venue scope. Finance independence must be explicit. Source confirmation does not supply these appointments or close CN-GATE-001.

<a id="accountability-appointments"></a>
## CN-GATE-001 accountability acceptance — 2026-10-17

History: owner initially accepted source custody, operations, privacy accountability, cleaning/maintenance and finance roles; personal name, venue and authority details were pending. Current approval source: owner conversation “CINENEST — OWNER ACCOUNTABILITY APPROVAL”, 2026-10-17, explicitly approves the latest five-role authority/delegation/escalation proposal. At that approval the name/venue fields were placeholders. Superseding explicit owner confirmation in this session: “I confirm my full name is Hasitha Wijerathna. Venue assignment remains pending.” The current confirmed appointee is **Hasitha Wijerathna**; venue status is **VENUE ASSIGNMENT PENDING**. This direct confirmation satisfies the attachment’s confirmation prerequisite; no repeated identity or role approval required. Effective date for the recorded bounded approval is 2026-10-17 (owner specified date of recorded approval); this does not backdate or complete named venue appointments. No identity inferred from workstation/account metadata.

| Role | Person / acceptance | Approved scope and responsibility | Approved authority/delegation/escalation limits |
|---|---|---|---|
| Source custodian | Hasitha Wijerathna; role/boundaries ACCEPTED; named project-wide custody appointment RECORDED | PROJECT-WIDE; preserve original S2–S4 sources, provenance, hashes and reconciliation history | Maintain evidence and identify conflicts, not approve new policy or alter history. Delegate attributed document handling/verification. Escalate missing/changed/conflicting evidence to relevant accountable owner/reviewer. |
| Admission/operations owner | Hasitha Wijerathna; role/boundaries ACCEPTED; venue-specific authority PENDING | Venue PENDING; staff-supported admission procedures, operating coordination, incidents/support | Apply approved rules only. Delegate routine checks/duties to competent staff. Admission exceptions require appropriate policy/legal review; safety incidents qualified response. No unilateral age exception, forfeiture rule or egress override. |
| Privacy accountable owner | Hasitha Wijerathna; role/boundaries ACCEPTED; venue-specific authority PENDING | Venue PENDING; data inventory, access accountability, privacy requests/incidents and qualified review | Coordinate under approved policy; delegate documented administrative duties with controlled access. Real ID processing, provider/region, retention/deletion, disclosure and legal-basis decisions retain separate gates. No legal qualification inferred. |
| Cleaning/maintenance owner | Hasitha Wijerathna; role/boundaries ACCEPTED; venue-specific authority PENDING | Venue PENDING; staff checklists, cleaning/readiness records, maintenance response | Withhold readiness where evidence insufficient; delegate cleaning/routine inspections to competent staff. Electrical/lock/egress/safety-critical defects require qualified review and applicable clearance before reopening. Timers/door events/device acknowledgements cannot certify readiness. |
| Manual-payment finance owner | Hasitha Wijerathna; role/boundaries ACCEPTED; venue-specific authority PENDING | Venue PENDING; finance procedures/reconciliation and unmatched/late/excess/disputed/refund obligations | Delegate only approved duties with matching permissions/scope and separation. No same-credit verification/allocation by the same actor where independence required; no self-approved corrections or other independently reviewed actions. Bank-account changes/refunds/limits retain separate gates. Escalate unresolved obligations to accountable reviewer; retain genuine funds evidence on booking failure. No invented deadlines, limits or compensation; no real-money authority. |
| Qualified privacy/legal reviewer | PENDING; no named appointment/qualification/acceptance | Applicable venue/data scope PENDING | Qualified admission/privacy/terms review; no qualification inferred from ownership. |
| Physical-safety reviewer | PENDING; no named appointment/competence/acceptance | Venue/inspection scope PENDING | Relevant physical/egress/electrical/fail-mode review; no software-only safety certification. |
| Independent finance reviewer/allocator | PENDING; no named appointment/acceptance | Venue/action scope PENDING | Separate applicable credit verification/allocation/correction approvals; no independent approval of own work. |

Named identity, five management role acceptances, authority/delegation/escalation restrictions, PROJECT-WIDE source custody and effective approval date 2026-10-17 are confirmed. Venue assignment is explicitly pending, not missing confirmation and not authority over all venues. Venue-specific operating responsibilities cannot become active venue authority until an applicable venue is identified. Qualified privacy/legal, physical-safety and independent finance appointments remain PENDING with their previously recorded competence/independence/evidence requirements. No reviewer qualifications or application grants inferred.

Documentation closure approval — owner instruction “CN-GATE-001 — Approve Documentation Closure Boundary and Reconcile Task Status”, 2026-10-17: **“Verified original sources and named management accountability may satisfy this documentation task when all outstanding venue-specific and qualified specialist appointments are explicitly recorded as downstream acceptance gates.”** This interpretation is now approved; it does not waive, complete or remove any appointment/review/evidence. Earlier blocked scope-clarification conclusions are preserved in Git and dated PROGRESS history, superseded only for documentation closure.

DoD verification: “Missing/available sources and accountable launch gates explicit.” S2/S3/S4 originals, registered hashes/pages and reconciliation are verified; all five management responsibilities name Hasitha Wijerathna with approved boundaries, PROJECT-WIDE source custody and effective date17 October2026. Venue assignment and qualified privacy/legal, physical-safety and independent finance reviewers are explicitly PENDING. Their future scope, competence, independence, appointment/evidence and operational acceptance requirements remain in the role table. Task dependency CN-AGENT-SETUP-001 is closed. Current instruction supplies documentation closure authority. Under this explicit interpretation no independent mandatory documentation input remains missing: **CN-GATE-001 VERIFIED/CLOSED for documentation only**. The task's retained OD-03/05/15 references identify downstream unresolved policy/reconciliation acceptance, not silently approved decisions.

| Acceptance boundary | Current state / retained gate |
|---|---|
| A. Documentation source/accountability gate | VERIFIED/CLOSED with existing source register, appointment record and PROGRESS evidence |
| B. Venue-specific operational appointment | PENDING; no venue identified and no all-venue authority |
| C. Qualified privacy/legal review | PENDING appointee, competence, accepted scope, review and privacy evidence; OD-03/05 remain OPEN |
| D. Physical safety acceptance | PENDING specialist/venue/inspection/egress/offline evidence; no certification |
| E. Independent financial approval | PENDING independent reviewer/allocator appointment and applicable financial policy/evidence; no self-approval |
| F. Production launch authorization | NOT_GRANTED; real identity/money/physical operations remain disabled/unaccepted |

Source confirmation does not establish legal correctness; later approved policies retain precedence over historical proposals. OD-15 historical missing-PDF question is addressed by recovered sources, but accountable downstream review/any residual source-fidelity qualification remains open; no global OD-15 status change. P0-C07 and P0 acceptance are separately evaluated and remain unchecked: wider early decisions and P0-C08/pilot scope remain unresolved. Documentation closure changes no requirement/test acceptance or task dependency edge.

No real identity documents, customer collection, unreviewed financial allocations/corrections, production deployment or physical certification authorized. Manual-payment-first and confirmed historical S2–S4 precedence remain; PayHere deferred/BLOCKED. Approved delegation is management accountability, not automatic application grants.

<a id="refund-bank-only-policy"></a>
## CN-REFUND-001 bounded synthetic bank-only policy — 2026-10-17

Current implementation authorization: owner inline instruction and attachment9cc7b569-fe73-44e6-9ca7-7052cca6fb06 authorize the approved synthetic bank-only slice. Earlier recording-only approval below is preserved as historical provenance. Real transfers, allocated-booking/commercial/gateway refunds and live notifications remain excluded. [Execution evidence](PROGRESS.md#refund-implementation).

Owner attachment52fba128-5ee2-427a-bf2b-e14421ad555f approves recording/readiness only, not implementation. Bounded OD-07: return independently verified synthetic BANK credits only, controlled-matched to an eligible owned request, undisputed, unallocated and otherwise uncommitted. Permit partial/full eligible returns, excess and distinct independently established duplicate movements; no deductions. Do not infer eligibility from a receipt or duplicate image. Allocated booking payments, commercial cancellation/no-show/tax adjustments, gateway refunds, unmatched ownership and arbitrary third-party destinations are excluded. Full OD-07 stays OPEN; no commercial refund values selected.

Bounded OD-28: versioned independently verified synthetic original-payer destination; explicit request/review/approval/execution/reconciliation capabilities and same applicable venue grant; current eligibility/revocation; mandatory configured positive synthetic financial limits, no missing/unlimited default. No self-approval, grant stitching, admin bypass or reviewer approving their own outgoing action. Requester/beneficiary cannot approve own return; destination verifier independent of proposer; approver distinct from outgoing executor/recorder; completion verifier independent of outgoing recorder. Existing incoming verification/allocation separation remains. No production role bundle, real limit or named specialist appointment supplied by this decision.

Approval != repayment. Unknown outcome retains obligation/reserved balance; no blind resend. Safe retries require authoritative failed/no-completion evidence, current authority and durable idempotency. Source credit/allocation/correction/audit history is retained. A receiving-account identity is not original-payer destination evidence; synthetic fixture source-to-payer/destination mapping must be explicit, not inferred from the booker or customer input. External notification disabled; in-app state truthful. No real destination data/identity upload or new production retention policy.

Shared invariant: verified credit minus allocated funds minus confirmed returns minus active refund reservations. Approval, allocation and refund commands serialize on the same authoritative credit; confirmed evidence replaces reservation without double subtraction. No double refund/over-reservation or reuse of returned funds. [Approved implementation plan](ARCHITECTURE.md#refund-bank-only-scope) and [readiness](PROGRESS.md#refund-readiness-reconciliation). Full CN-A07/BP-AC12/CN-NFR-02 acceptance remains incomplete; full gateway/refund/financial policy obligations retained. Real manual disbursement requires separate qualified destination/bank authority/independent review/outgoing-proof/reconciliation/staff acceptance; no real money authorized.

<a id="access-bank-only-policy"></a>
## Approved synthetic bank-only access policy — 2026-10-18

Owner attachment a4b10ac1-ca52-4cb3-9189-beac04e0fb0c and subsequent explicit reply select **record approvals and reassess readiness only**. CN-ACCESS-001 policy approval does not authorize implementation. Its unchanged bounded DoD is “Software behavior verified only with simulator; physical gate remains open”. No software behavior is verified in this session.

Approve purchased **[session_start, session_end)**, authoritative server time and retained venue timezone; no early or cleaning-buffer access. A 32-byte JDK secure-random opaque synthetic credential is single-use; another simulated entry requires explicit authorized reissue atomically superseding the prior active version. No hardware PIN compatibility or physical re-entry is approved.

At issue, reveal, reissue and simulated attempt, recheck current account and synthetic identity eligibility, confirmed synthetic booking/revision, owner, venue/room, purchased window and sufficient independently verified SYNTHETIC_BANK allocations without funding dispute/reversal. A consumed reservation hold is not a confirmed-booking eligibility test. Return of unrelated unallocated excess does not cancel a booking or revoke access. No cancellation/amendment feature is included.

Require protected versioned credential material, deliberate owner-only disclosure after matching simulator provisioning evidence, and no plaintext in URLs, analytics, audit, logs, browser persistent storage or admin lists. No SMS/email delivery. Distinguish pending, simulator-installed, failed, unknown and reconciliation-required provisioning; unknown must be reconciled before retry. Test-only attempt, retry, rate, disclosure and retention limits must be explicit and positive; missing configuration fails closed, with no invented commercial defaults. Current grant-matched venue authorization separates status review, revocation and simulation administration; no admin bypass or grant stitching, with attributable audit.

OD-02 remains globally OPEN for actual lock/controller/firmware, outages/offline/re-entry/revocation/clocks/power/override/egress qualification. Physical-safety reviewer remains PENDING. Emergency egress is independent of software, network, credentials and payments. Simulator acknowledgment proves neither movement, occupancy nor readiness. Real doors/admission/ID/money/production remain disabled; manual-payment-first and deferred PayHere retained. [Architecture](ARCHITECTURE.md#access-bank-only-scope) owns approved implementation design, not implementation evidence.

CN-ACCESS-001 implementation authority was separately granted on2026-10-18 by owner attachment fafad47b-3401-4902-af63-7ca426db46f1. The bounded software implementation follows the policy above; [actual evidence](PROGRESS.md#access-implementation) is distinct from these approvals. No actual door/admission, notification delivery, gateway, cancellation/amendment or commercial acceptance follows. Manual-payment-first and all downstream physical/qualified-review gates remain.

<a id="notification-synthetic-policy"></a>
## CN-NOTIFY-001 approved synthetic-only policy — 2026-10-18

Owner attachment1db81f84-416d-436b-924d-c8919d0d7255 approves the latest bounded proposal. Inline implementation wording conflicted with the attachment; owner expressly selected **Record approvals and reassess readiness only**. Policy/design approval is retained; implementation authority is NOT_GRANTED. No application, V14 or live message is authorized in this session.

Bounded OD-01: approve **IN_APP_SYNTHETIC** as the single authenticated channel with **LOCAL_CAPTURE_SIMULATOR** test adapter, only explicitly configured synthetic test accounts, existing PostgreSQL sessions and current recipient eligibility/venue authority. No production email, SMS, WhatsApp, external messaging APIs, Kafka, Redis, microservice or provider provisioning. Existing approved auth/session behavior is reused without reopening it. Global OD-01 remains OPEN for unresolved provider/cloud/production qualification.

Bounded OD-05: allow only source-event/resource references, applicable venue, type/status code, template version, protected relative destination and authorized recipient reference. No access token/PIN, document/receipt image, raw identity evidence, complete bank details, sensitive financial evidence, arbitrary URL/HTML or untrusted free-form payload. Require explicit positive test-only expiry, retention, attempt, retry and rate configuration; absent/invalid configuration fails closed. No production retention period is chosen. Real personal data, storage/providers/regions, legal retention/erasure/holds/backups and qualified privacy/legal acceptance remain globally OPEN. No general legal-hold or production erasure mechanism is approved by this slice.

Bounded OD-29: resolve only currently eligible, applicable scoped synthetic recipients. Missing staff recipients create explicit UNASSIGNED/unresolved work, never a broadcast or invented appointment. Failed/unknown delivery remains visible for bounded configured recovery. Production staffing, hours, SLAs, response deadlines, escalation contacts and compensation remain OPEN; no venue authority is inferred from management appointments while venue assignment is PENDING.

Include bank claim-submission acknowledgement and staff review prompt; customer review outcomes REVIEWED/NEEDS_INFORMATION/REJECTED (review is not verified credit); matching simulator-installed Access readiness; authoritative versioned Access expiry/revocation; implemented synthetic bank/access exceptions and notification delivery exceptions for authorized staff. Exclude general account-security notices, Ledger credit/allocation notices, Booking confirmation integration, session reminders, Refund integration, cancellation/amendment notices, physical-operation alerts and production delivery. These requirements/test plans remain intact for future separately approved scope; none is silently cancelled or accepted.

A notice never verifies money, confirms a booking, changes Access eligibility, supplies a credential or proves reading/admission. Financial/business source facts stay authoritative. Delivery failure must not delete review work, alter credit/booking/access truth or imply acknowledgment. Emergency egress and all physical gates remain independent. Manual-payment-first retained; PayHere remains deferred/BLOCKED. [Architecture](ARCHITECTURE.md#notification-synthetic-scope) owns approved schema/contracts and recovery; [readiness](PROGRESS.md#notification-readiness-reconciliation) owns current authority/evidence.

<a id="customer-bank-only-policy"></a>
## CN-CUSTOMER-001 approved synthetic bank-only policy — 2026-10-18

Owner attachmentcec635bf-b205-4ca9-a861-6947a88d9ddd approves the latest bounded review. Inline implementation wording conflicted with its explicit recording-only restriction; owner expressly clarified **Record approvals and reassess readiness only**. Bounded policy/scope/dependency approvals retained; implementation NOT_GRANTED. No current application change or migration authorized. [Architecture](ARCHITECTURE.md#customer-bank-only-scope) owns contracts and tests; [readiness](PROGRESS.md#customer-readiness-reconciliation) owns execution evidence.

Bounded OD-07: display retained purchased terms, existing independently verified/controlled-matched/undisputed/unallocated/uncommitted synthetic BANK returns, obligations and authoritative refund history/status. No commercial booking-cancellation/no-show/partial-cancellation eligibility, penalties, nonrefundable components, add-on refunds, tax adjustments, service-charge rules or card re-billing. Existing refund policy remains authoritative, not reimplemented in the customer UI. APPROVED != repayment; SIMULATED_CONFIRMED != real money transferred. Wider OD-07 stays OPEN.

Bounded OD-20: show immutable purchased package/quote versions, original amount/currency/window and recorded deadline/review/financial/inventory facts. Historical terms remain readable after original quote TTL; reading history does not reauthorize payment or revive inventory. No latest-price substitution, hold extension, invented commercial deadline, receipt-as-credit assumption, attribution of unmatched funds from customer claims, change to confirmation guards or new gateway prerequisite. Existing configured deadlines may be displayed only as synthetic/test information. Preserve source provenance and distinguish declared/submitted/reviewed/credited/allocated/confirmed times. Wider OD-20 stays OPEN.

Bounded OD-28: redacted customer-owned financial reads only, with current eligibility, ownership and applicable venue/resource association. Existing independent credit verification/allocation, refund/destination/outgoing evidence/reconciliation separation, audit and immutable history remain unchanged. No new finance approval, destination modification, outgoing transfer, bank-account administration, blanket admin authority or cross-venue visibility. Actual production role bundles/limits/specialist appointments stay pending; wider OD-28 stays OPEN.

Support in this bounded task means existing unresolved business state, customer-visible recorded reasons, currently permitted next actions and protected navigation to existing workspaces. No tickets, assignments, chat/live support, contact details, response SLAs, staffing promises or compensation rules. Do not say a support request was filed, accepted or handled without authoritative workflow evidence. Unconfigured contact remains explicitly unavailable. Preserve full CN-SUP-01 acceptance and OD-29 staffing/escalation gates; this is not an operational support service.

Upcoming/current/past are display groups derived from purchased timestamps and authoritative time, not new Booking states. Past does not mean completed; pending payment requests are separate from confirmed synthetic bookings. Booking history, receipt review, funding, refund, Access and notification facts stay separate. A credit return cannot cancel a booking; notification availability cannot verify funds or physical admission. Cancellation/amendment/extension and new payment mutations remain excluded. Real payments/refunds, real identity processing, live messaging, door control, admission and production remain disabled; venue/specialist appointments, full requirements and manual-payment-first/deferred PayHere obligations are preserved.

Separate owner authorization2026-10-18 (attachment5c0c34f5-bf45-4f67-9f68-7687f547a88f) now grants only the recorded bounded synthetic implementation; the preceding recording-only sentence is historical. No wider commercial/support policy approval. [Implementation evidence](PROGRESS.md#customer-implementation).

<a id="amend-synthetic-policy"></a>
## CN-AMEND-001 approved bounded synthetic policies — 2026-10-18

Current authority update: separate owner attachmentbdf9e9b5-02cc-40c7-a5d0-b37a97eecb7e authorizes only this previously approved synthetic implementation; [execution evidence](PROGRESS.md#amend-implementation) owns current status. Earlier implementation-withheld statements below are historical approval-session context. No broader commercial/physical acceptance.

Historical scope approval attachment031b3bde-78b5-47cb-8d37-bc7163711434 selected recording/readiness only. [Technical scope](ARCHITECTURE.md#amend-synthetic-scope), [UI](DESIGN.md#amend-synthetic-ui) and [readiness/evidence](PROGRESS.md#amend-readiness-reconciliation) own their respective details. That invocation granted no implementation authority; the separate current authorization and actual evidence are linked above. Previous unapproved amendment proposals remain historical; this approval is bounded, not full commercial acceptance.

One successful synthetic rescheduling per eligible booking, revision1→2 only, requested and explicitly accepted by its currently eligible owner before both original and target session starts. Same customer,venue,room,duration,purchased package version,guest count and add-ons; replacement interval disjoint from the original blocking interval; current availability/policy eligibility and no access credential ever issued. Reject every change outside that boundary. Extensions,shortening,package/guest/add-on changes,multiple successful amendments,cancellations,additional payment,allocated-fund refunds and post-issuance amendments remain future requirements, not cancelled scope.

Bounded OD-07: exactly zero financial difference, no amendment fee/additional payment/refund/credit/reallocation. Preserve original financial lines,total,currency,credit/allocation/purchase/refund history; any changed monetary line or nonzero difference denies. No commercial cancellation,tax,penalty,no-show or refund policy approved; OD-07 globally OPEN.

Bounded OD-20: fresh authoritative proposal and exact explicit acceptance; preserve purchased package version,financial snapshot,payment evidence and revision history. No current-catalog repricing. Revalidate the original version for the target interval; withdrawn,invalidated or otherwise ineligible version denies the amendment and leaves the original unchanged. Original quote expiry does not erase an existing purchase. OD-20 globally OPEN.

Bounded OD-21: Rooms owns applicable current/authoritative future-effective minimum-duration and target-window policies. No package/room minimum bypass or policy editor. Ineligible unchanged duration denies without altering the original. Wider operational-policy authority/change process remains OPEN.

Bounded OD-24: reuse independently verified,undisputed synthetic allocated funding; no restarted historical bank deadlines or new payment invitation. Proposal expires at the earliest of authorized replacement hold expiry,original start,target start. Expiry preserves original booking. No new operator-delay compensation or additional-payment timing policy; OD-24 globally OPEN. Receipt submission/review is not verified credit,approval is not repayment,and funding is not physical readiness.

Manual-payment-first retained. Real bank payments/refunds,PayHere,door control/admission,live messaging,real identity processing,commercial extensions and production remain disabled. Venue/specialist appointments and unresolved physical/legal/privacy/financial policies remain at their existing gates.

<a id="iot-synthetic-policy"></a>
## CN-IOT-001 approved bounded lighting policy — 2026-10-18

Owner attachment9a452227-ca2d-4d1c-af01-7e74489141d2 explicitly selects recording/readiness only. Approve one room-bound synthetic lighting device, LIGHT_SET_STATE with ON/OFF, controlled synthetic bootstrap/assignment,enabled/disabled and simulated online/offline state. No automatic production inventory. Physical occupancy remains UNKNOWN regardless of booking,entry,commands,acknowledgements,simulated observations,timers or checkout; none proves cleanliness or readiness. Emergency egress remains independent of software,network,payment,credentials and commands.

Bounded OD-01 reuses existing modular monolith,PostgreSQL durable work,authentication/scoped RBAC/ABAC,audit and frontend foundation; no Kafka,Redis,MQTT broker,cloud IoT,microservice,provider or additional infrastructure. Bounded OD-02 approves simulator capability only,not electrical switching,lock/controller compatibility,offline entry,physical revocation,power/manual override or egress qualification. Bounded OD-13 approves unknown occupancy and no automatic room READY; qualified physical/operational evidence remains required. All three remain globally OPEN with prior decisions preserved.

Defer AC,projector,audio,physical sensors,customer controls,automatic preparation/end shutdown,physical maintenance and warning notifications. Preserve full92 requirements/92 plans,manual-payment-first,PayHere deferred/BLOCKED and all existing task dependencies. Venue/specialist/legal/privacy/physical/commercial acceptance remains separate. [Architecture](ARCHITECTURE.md#iot-synthetic-scope) owns approved design; at that historical decision-recording checkpoint implementation was NOT AUTHORIZED and no simulator evidence was claimed.

Current implementation authority: separate owner attachmentfbeb2cd0-09c6-4160-b862-583cd0e6a1c0 grants only the approved synthetic lighting slice. Earlier readiness-only authority statements are historical. [Actual implementation evidence](PROGRESS.md#iot-implementation) governs bounded status; no real equipment or production acceptance.

<a id="ops-synthetic-policy"></a>
## CN-OPS-001 bounded operations policy — 2026-10-19

Owner attachment234b31a6-28fa-487a-8609-fb6d88620901 and inline approval authorize recording/readiness only. Bounded OD-13: physical occupancy UNKNOWN; physical readiness UNVERIFIED. Checklist, cleaning-completion assertion and synthetic review never establish physical clearance. Booking confirmation, timers, door events, credential consumption, IoT acknowledgements and simulated observations cannot certify readiness or change availability. OD-13 globally OPEN.

Bounded OD-29: explicit synthetic case creation, venue-scoped assignment, UNASSIGNED visibility, acknowledgement, checklist assertions, review, linked exceptions, durable unresolved work, attributable audit and restart recovery. Current authentication/eligibility and matching scoped permissions required. No named staff, shifts, response deadlines, contacts, SLAs, compensation or cleaning certification invented. Hasitha Wijerathna's five accepted management boundaries remain unchanged; venue authority and qualified reviewers remain pending. OD-29 globally OPEN. Manual-payment-first retained; PayHere deferred/BLOCKED. Real operations and physical acceptance not authorized. [Technical boundary](ARCHITECTURE.md#ops-synthetic-scope).

Current CN-OPS-001 implementation authority: owner attachment2cf3fc9d-4024-46f8-9e8e-71dd7b326ce8 grants only the approved synthetic turnover slice. Historical recording-only restrictions remain historical. Synthetic actor assignment is never a real venue appointment. All required checklist codes are explicit synthetic configuration and recorded assertions, not a physical inspection standard. [Actual evidence](PROGRESS.md#ops-implementation); full OD-13/29 and physical/commercial acceptance remain open.

Current CN-OPS-001 bounded status: VERIFIED/CLOSED for synthetic software only; [exact-source CI and acceptance limits](PROGRESS.md#ops-implementation). No physical, operational, inventory or production acceptance follows.

<a id="report-bank-synthetic-policy"></a>
## CN-REPORT-001 approved synthetic bank reporting policy — 2026-10-19

Owner attachment9a0a5ae3-8e0f-4b87-ad64-c26728c3c9de and inline approval authorize recording/readiness only; implementation NOT_GRANTED. One synthetic bank-credit balance reconciliation report: complete-population summary and redacted paginated credit rows, scoped venue/currency, allocations/returns/reservations/residuals/disputes/exceptions and protected source drilldowns. No totals from frontend page sums.

Bounded OD-16 approves only synthetic credit balances and authoritative allocation/refund effects. No recognized commercial revenue, profit, real bank balance/cash flow, taxes, sellable-minute utilization, occupancy percentage or production performance. OD-16 globally OPEN. Claims/receipts/review/allocations are not additional incoming money. UNKNOWN outgoing outcomes remain reserved. Disputed/reversed credits are not allocatable. No currency conversion, silent negative-to-zero fallback, financial writes or real-money acceptance. Manual-payment-first and PayHere deferred/BLOCKED retained.

Explicitly defer export, booking purchases/package/customer/Operations/IoT aggregates, utilization/recognition/production accounting and gateway/mixed-channel reporting from this slice. All22 mapped reporting requirements/test plans and full92/92 remain intact and unaccepted at their actual status; no silent requirement cancellation or downstream readiness. [Definitions/contracts](ARCHITECTURE.md#report-bank-synthetic-scope); [readiness](PROGRESS.md#report-bank-readiness).

Current CN-REPORT-001 implementation authorization: owner attachment9fa5036c-0274-4825-9591-d16ceb075448 supersedes historical readiness-only authority for this slice only. Source credits,allocations,refund commitments/confirmed synthetic returns remain distinct; no financial command or policy changed. [Current implementation evidence](PROGRESS.md#report-bank-implementation) owns bounded status; OD-16 wider recognition,OM-06 wider mapping,exports/gateway/production qualification remain open.

Current CN-REPORT-001 bounded status: VERIFIED/CLOSED for synthetic current bank-credit balance report only; [exact-source evidence and acceptance limits](PROGRESS.md#report-bank-implementation). No real financial/export/gateway/commercial acceptance follows.


<a id="engagement-decision-brief"></a>
## CN-ENG-001 engagement owner choices — prepared 2026-10-19

**PROPOSED OPTIONS, NOT SELECTED POLICY.** Owner authorized documentation-only preparation in the current conversation and attached CN-ENG-001 Customer Engagement Decision Brief. This is engagement, not engineering hardening. OD-08 remains OPEN_DECISION: “Loyalty earning, reversal, expiry/redemption and promotion stacking undefined.” No rate, amount, cap, date, expiry, feature deferral or retroactive change is approved here. CN-C09/CN-A09 and their full test/acceptance obligations remain unchanged. Manual-payment-first and deferred/BLOCKED PayHere remain unchanged; synthetic booking, funds, access or reporting facts cannot establish commercial reward eligibility or attendance.

### Owner decision matrix

Choose independently for **LOYALTY**, **REFERRALS** and **PROMOTIONS**:

| Choice | Exact proposed owner wording | Consequence |
|---|---|---|
| DEFER EXECUTION | “I defer execution of [FEATURE]. Preserve CN-C09/CN-A09, their test plans and full product acceptance obligations. Keep this feature unavailable and unadvertised until explicit reactivation and implementation approval.” | No scope removal, passed test, implemented feature or automatic phase acceptance; future reactivation requires approved rules/contracts. |
| APPROVE RULES | “I select [FEATURE OPTION] for [eligible customers and venues], subject to the complete rule schedule below. Only explicitly completed values are approved; unspecified choices remain blocked. This does not authorize implementation or production rewards.” | Complete the shared schedule plus feature-specific fields; separate schema/API/UI/security/test scope and implementation authorization follow. |

Shared rule schedule for each APPROVE RULES selection: eligible account states/customer groups and named venue scope; qualifying event and authoritative evidence; earn/activation timing and any attendance requirement; reward/discount unit and value/rate; calculation basis, exclusions, rounding and currency; per-event/account/campaign caps and budget behavior; effective start/end and venue-local timezone; expiry or explicit no-expiry decision, clock and boundary semantics; redemption threshold, conversion, eligible purchases, partial use and remainder; stacking precedence/exclusivity across all three features; cancellation, partial/full refund, charge correction, no-show and amendment treatment; reversal timing, rounding and already-spent/negative-balance recovery; correction/appeal process; abuse controls and review/dispute workflow; scoped administrative permissions, independent review and adjustment limits; privacy notices, retention/deletion and investigation access. Mark genuinely inapplicable fields explicitly with rationale, never silently omit them. Values/durations/limits and named approvers remain UNSELECTED.

### Loyalty alternatives

| Option | Eligibility and qualifying evidence | Earn, attendance and reversal choices | Expiry/redemption and abuse | Accounting, authority, complexity and proposed tests |
|---|---|---|---|---|
| A. No loyalty in initial release | No earning/redemption eligibility; explicit deferral only | No earn event; retain future obligations | No balance/earn CTA; no phantom rewards | No reward liability created; verify unavailable/not advertised and preserved requirements; lowest complexity |
| B. Booking-based points | Choose eligible owners/venues and qualifying paid booking facts; hold/receipt/confirmation alone insufficient | Choose verified allocation vs completed service as trigger, maturity and attendance proof; define cancellation/refund proportional reversal | Specify points basis, rounding, expiry, redemption and caps; unique source event/rule/customer prevents duplicate credit | Finance reviews point liability and reconciliation; scoped adjustment/review authority; medium/high complexity; test rounding, duplicate events, races, expiry and spent-reward reversal |
| C. Fixed reward for qualifying purchase | Define qualifying purchase/version, minimum criteria and repeat eligibility | Choose activation event and attendance requirement; define revoked purchase/partial-return handling | Specify fixed benefit, validity, redemption restrictions and duplicate purchase limits | Finance approves benefit cost/treatment; scoped audited issue/reverse; medium complexity; test qualification boundaries, refunds, double issue/use and correction |
| D. Tier membership benefits | Define eligible customers, tier qualification basis/window, thresholds and venue portability | Choose qualifying events/attendance evidence and upgrade/downgrade timing; define refund impact | Define benefit validity, tier expiry/grace and redemption/stacking | Highest complexity: status history plus liabilities/benefits; restricted versioned administration; test threshold races, downgrade, window boundaries, historical protection and abuse |

No option B–D is selected. Recommendation for review: avoid tier implementation before simpler qualification and finance rules exist; this is advice, not deferral approval.

### Referral alternatives

| Option | Benefit recipient | Required choices and risk/test impact |
|---|---|---|
| A. Defer rewards | None | Explicit defer decision; retain requirements and hide active referral/reward claims |
| B. Referrer only | Referring customer | Define new-customer proof, attribution window/conflict priority, reward type/value, qualifying purchase and maturity; incentivized account farming remains a risk |
| C. Referred customer only | New customer | Define first-use eligibility and attribution; test repeated signup/claim and shared-account abuse without assuming shared device/address proves fraud |
| D. Both customers | Both | Separate eligibility, issue and reversal records for each side; higher cost, coordinated farming and partial-reversal complexity |

For B–D: define trusted account-based referral identity, self-referral denial, duplicate-account investigation, per-account/campaign rate limits and retention; no raw identity-document processing or new invasive tracking is authorized. Define consent/intentional sharing, minimal attribution disclosure, new-customer classification, competing referrers, cancellation/refund reversal and appeals. Bind each issue to unique qualifying event/recipient/rule version; define concurrent claims, replay, suspension and failed-review recovery. Do not expose the referred person's booking/payment/contact details to the referrer. Audit actor and basis without secrets; retained investigation evidence needs approved privacy scope. No codes, links, live messages or amounts are created by this brief.

### Promotion alternatives

| Option | Choices required before approval | Principal risk and proposed tests |
|---|---|---|
| A. Defer | Explicit defer wording | No active campaign CTA; requirements retained |
| B. Fixed-value discount | Exact value/currency, eligible price base, floor, usage/budget caps | Underflow, currency mismatch, rounding and concurrent last redemption |
| C. Percentage discount | Exact percentage, calculation base, rounding, maximum discount and floor | Precision/order and cap boundaries |
| D. Package-specific | Package/version applicability plus B/C benefit mechanics or separately specified benefit | Never mutate published/sold versions; test compatible/incompatible revisions |
| E. Venue-specific | Exact venue scope plus approved benefit mechanics | Wrong-venue denial; no stitching of unrelated grants |
| F. Time-limited campaign | Explicit validity/timezone/boundaries plus approved benefit mechanics | Local-time/DST boundaries, expired quotes and concurrency |

D–F constrain a campaign; they do not themselves specify a discount. Owner must select permitted combinations and stacking order/exclusions with loyalty/referrals, limits per customer/booking/campaign and conflict priority. Future backend pricing must snapshot applied campaign/rule versions and re-quote changed terms; no automatic repricing of accepted purchases. Define quote-honor, cancellation/partial refund allocation, exhausted budgets, disabled campaign behavior and reversible administrative correction. Effective dates and discounts remain unselected.

### Proposed controls and acceptance questions

Proposed implementation controls require separate scope approval: immutable effective policy versions; eligibility/evidence snapshots; append-only earn/redeem/reverse/adjust history with causal reference; idempotent source processing; atomic balance/cap reservation and concurrent-claim control; independent review of privileged adjustments with scoped authority, reason and audit; explicit retention/privacy and investigation access. Never silently recalculate previously earned rewards under a newer rule. Administrative roles do not imply finance bypass. Reversal/correction must preserve purchased terms and original evidence, with separately approved debt/compensation treatment where rewards were already spent.

T-CN-C09/T-CN-A09 remain NOT_RUN. Future tests must cover permitted/denied owner and venue access, revoked authority and grant stitching, no rewards from receipts/synthetic facts, eligibility and caps, duplicate/replayed/out-of-order events, concurrent final redemption, partial/full refund and amendment reversals, expiry/timezones, spent-reward corrections, failure rollback/retry, privacy-limited referral disclosure and immutable history. Approving rules does not mark these tests passed or permit real commercial operation. [Technical feasibility](ARCHITECTURE.md#engagement-feasibility); [UI safeguards](DESIGN.md#engagement-presentation-boundary); [preparation status](PROGRESS.md#engagement-brief-preparation).


<a id="engagement-execution-deferral"></a>
## Owner-approved engagement execution deferral — 2026-10-19

This current owner instruction supersedes the unselected options in the historical [prepared brief](#engagement-decision-brief) only as follows:

| Feature | Explicit owner decision | Boundary |
|---|---|---|
| Loyalty rewards | DEFER EXECUTION | Initial commercial release only |
| Customer referral rewards | DEFER EXECUTION | Initial commercial release only |
| Promotional discounts | DEFER EXECUTION | Initial commercial release only |

These are three separate approved execution deferrals, not removal from the approved full product/MVP scope. CN-C09/CN-A09, all92 requirements/92 plans, historical evidence and dependencies remain intact. No earning rates, values, redemption thresholds, expiry periods, referral payments, discount percentages or stacking rules are approved. Keep unavailable features unadvertised: no balances, earned points, referral benefits or active promotions without separately approved and implemented functionality. Source inspection finds Promotions only as a non-actionable Planned future-module item in the shell, with no active loyalty/referral/reward component; no code changed and no rendered-browser qualification is claimed in this session.

Future execution requires explicit owner reactivation; approved versioned eligibility and commercial rules; fraud/abuse controls; financial reversal/correction treatment; privacy assessment; separate bounded schema/API/UI and implementation authority; and independent acceptance evidence. Do not retroactively change reward history or purchased terms. Synthetic facts remain ineligible evidence for real rewards. Manual-payment-first remains; PayHere remains deferred/BLOCKED.

P9-C01 and full CN-C09/CN-A09 acceptance obligations remain open. This direction does not waive them or permit calling an initial release fully MVP-accepted; if an initial-release signoff needs to exclude those commitments, an explicit separately approved acceptance-boundary decision is required. No such waiver, launch authority or denominator change is recorded here.


<a id="synthetic-guest-roster-policy"></a>
## CN-GUEST-REGISTRATION-001 — approved synthetic roster only

Owner attachment4e2016aa-ece7-4c9a-a1eb-ca886fda8fd4 explicitly approves this policy and separately authorizes implementation. Only an eligible customer's own SIMULATED_CONFIRMED booking may be registered before authoritative session start. One automatically server-bound BOOKER counts toward the immutable purchased guest count; companions are explicit additions. Both purchased count and applicable current Rooms-owned capacity bound the total. A reduced capacity never removes historical entries or permits further over-limit additions. Fail closed when current room facts are unavailable. Client limits,venue,ownership,verification and admission claims are never authority. No edits/removals or guest-count/price changes are authorized.

Labels are nonpersonal synthetic identifiers only. Implementation uses the closed numeric vocabulary SYNTHETIC-1 through SYNTHETIC-999999 (NFKC,trim,locale-independent uppercase normalization); real names,contacts,DOB,documents and age declarations are rejected,not collected. Duplicate canonical labels within one booking are rejected;different labels do not prove different people. Every entry remains UNVERIFIED/SYNTHETIC. Initializing the roster automatically binds one BOOKER;reads do not initialize or add guests. Creation and companion commands are replay-safe. Customers read/add their own roster;staff have read-only access through a dedicated same-venue guest.synthetic.read grant. Finance/account/room/access grants do not imply roster permission;no administrator bypass.

Registration supplies no physical entry,check-in,age/identity approval,access credential or lock authority. Full BR-08 remains NOT_ACCEPTED. Wider OD-03/05,venue/staff/specialist appointments,privacy/retention/real identity processing and physical acceptance remain unresolved at their downstream gates. Disposable synthetic test-data lifecycle is not a production retention policy. Manual-payment-first,PayHere deferred/BLOCKED and all existing dependency/requirement/test-plan obligations remain unchanged. [Technical contracts](ARCHITECTURE.md#synthetic-guest-roster),[UI](DESIGN.md#synthetic-guest-roster),[evidence](PROGRESS.md#guest-roster-implementation).


<a id="scoped-grant-admin-policy"></a>
## Owner-approved bounded synthetic grant administration — 2026-10-22

Decision CN-SCOPED-GRANT-ADMIN-POLICY-APPROVAL-001 explicitly approves policies A–G and the following bounded selections. This is policy/recording authority only,NOT implementation authority. It supersedes prior recommendations only within this scope;existing broader authorization/financial/physical decisions retain their status.

| Policy | OWNER_APPROVED bounded rule |
|---|---|
| A — managed scope | Only booking.synthetic.read and guest.synthetic.read may be managed. Financial,evidence,access,device,publication and administrative delegation permissions remain excluded. No role bundle,account provisioning or membership change implied. |
| B — delegation | Dedicated administration authority AND explicit owner-approved,versioned exact-venue/exact-permission allowance required. Holding a permission alone does not authorize delegation. No wildcard venue authority or Super Admin bypass;this workflow cannot delegate administration authority. |
| C — independence | Proposer,approver and recipient must be three distinct eligible accounts. No self-grant or self-approval;an administrator label cannot bypass separation. |
| D — revocation | Authorized same-venue revokers may immediately and explicitly revoke either managed permission regardless of issuer,with mandatory audit;self-target and administration grants excluded. No second approval delays this restrictive action. |
| E — validity/overlap | Maximum managed-grant lifetime8hours,additionally limited by current delegation authority. Maximum proposal lifetime30minutes. Finite validity required;new overlapping managed grants rejected. These are synthetic administration ceilings,not booking holds,commercial defaults or automatic renewals. |
| F — delegation removal | Removing delegation authority invalidates affected pending proposals. Previously approved recipient grants retain independent validity until expiry or separately authorized revocation;no automatic cascading cancellation. |
| G — atomic evidence | Identity-owned grant mutations,command receipts and mandatory audit commit atomically or all roll back. Preserve idempotency and immutable history;no success when mandatory audit fails. |

Initial administration authority requires separate explicit audited owner-authorized bootstrap,DISABLED until separately configured. Allowances require owner approval and versioned exact venue/permission scope. Actual bootstrap accounts,venue assignments,independent reviewers and delegation allowances remain UNASSIGNED and DISABLED pending separate authorization. Existing management appointments do not populate runtime grants or real venue scope. Three distinct account identifiers do not establish unverified real-world reviewer appointments or qualifications.

Legacy grants/history remain preserved and overlaps must be reported truthfully. Revoking one grant never automatically proves all equivalent authority removed. No policy approval silently edits or cleans up legacy rows. Missing policy/authority configuration fails closed. New grants must respect the current delegation-authority ceiling when issued;later removal follows F and does not retrospectively erase independently approved recipient validity. Actual enforcement remains NOT_IMPLEMENTED.

No new runtime permissions,grants,bootstrap,commands,migrations,production operations or full acceptance authorized. OD-18 and OD-28 remain globally OPEN_DECISION;financial and physical separation controls remain intact. Manual-payment-first,PayHere deferred/BLOCKED,synthetic-only restrictions and all existing dependencies/requirements/test plans remain. [Proposed read-only backend slice](ARCHITECTURE.md#scoped-grant-admin-policy),[recording evidence](PROGRESS.md#scoped-grant-admin-policy).


<a id="identity-grant-read-approval"></a>
## Approved identity.grant.read capability definition — 2026-10-22

Explicit owner decision CN-IDENTITY-GRANT-READ-APPROVAL-001 approves defining identity.grant.read solely for protected,venue-scoped,read-only inspection of booking.synthetic.read and guest.synthetic.read. This resolves the named-capability policy gate;it creates no runtime grant and does not add the capability to application code in this recording session.

Caller must be authenticated and currently eligible,with current venue membership and an ACTIVE,unexpired identity.grant.read grant for the exact requested venue. No cross-venue stitching,account.read/booking.synthetic.read/administrator-label implication or Super Admin bypass. Existing independent staff/customer ownership and financial separation controls remain intact;no tenant/SaaS or wildcard authority introduced.

The capability grants no assignment,proposal approval,revocation,delegation-allowance creation,membership modification,account provisioning,administrator bootstrap,financial/device permission management or frontend administration authority. All actual identity.grant.read assignments,bootstrap accounts,venue authorities and delegation allowances remain UNASSIGNED/DISABLED until separately authorized. Prior reviewer gaps and A–G policy remain unchanged;approval is not an appointment or qualification.

Owner authorizes recording this capability decision. Subsequent code work remains limited to the separately scoped CN-SCOPED-GRANT-READ-001 backend read contract;the existing implementation request attachmenta10051a0-9441-48f8-b76d-8ff41472d359 remains retained,not executed by this recording. Any additive audit migration must only support mandatory protected-read auditing and must not activate grant administration. No endpoint,permission assignment,bootstrap,migration,production or acceptance signoff occurs here. OD-18/28 remain globally OPEN_DECISION. [Technical gate reconciliation](ARCHITECTURE.md#identity-grant-read-approval),[recording evidence](PROGRESS.md#identity-grant-read-approval).


<a id="future-feature-intake"></a>
## Supplementary future-feature intake

Owner decision CN-FUTURE-FEATURES-BACKLOG-001 authorizes the single supplementary [Future Features Register](backlog/FUTURE_FEATURES.md), alongside continued approved MVP delivery. It owns discovery records only;PROJECT,ARCHITECTURE,DESIGN and PROGRESS remain the four canonical documents. Existing requirements,approved deferrals,dependencies and acceptance obligations never move there to reduce the MVP workload. An IDEA or prioritization is not feature approval;bounded owner approval and separate implementation authority precede execution. Owner-approved future work may proceed alongside MVP delivery without silently changing MVP scope or acceptance counts. [Setup evidence](PROGRESS.md#future-features-backlog).


<a id="synthetic-booking-confirmation-policy"></a>
## Bounded synthetic booking confirmation reporting — owner approval

Owner approval2026-10-22 for CN-BOOKING-COHORT-METRICS-001: use persisted `confirmed_at`, labelled **Synthetic Booking Confirmations**, never Bookings Created. Include only authoritative SIMULATED_CONFIRMED synthetic bookings; exclude holds,amendment proposals,inferred ongoing/completed/cancelled states and real/unverified payment outcomes. Cancellation statistics NOT AVAILABLE;no cancellation percentage. Stored venue IANA timezone,daily local buckets,half-open [from,to),maximum31 local days. One consistent snapshot,count each booking once,latest committed revision for current room attribution;no historical reconstruction. Independent current eligible membership and exact-venue `report.booking.synthetic.read`;no inherited booking/bank permission,administrator bypass,automatic grants,bootstrap or delegation.

The separate CN-BOOKING-COHORT-METRICS-V22-AUDIT-APPROVAL-001 explicitly permits only one additive Booking-owned V22 protected-read audit table,constraints,one venue/time index and existing append-only guard. Successful disclosure requires durable audit commit and fresh authorization;failure returns sanitized503 without report. No existing lifecycle/business table or prior migration change. The generic createdAt creation-cohort metric remains a separate full-scope obligation. OD-16 globally OPEN_DECISION;CN-M-BOOKING-STATISTICS partially implemented only;P9-C02 unchecked;0/92 requirements accepted. PayHere DEFERRED/BLOCKED. [Implementation](ARCHITECTURE.md#synthetic-booking-confirmation-report);[evidence](PROGRESS.md#synthetic-booking-confirmation-report).

<a id="product-documentation"></a>
## Implemented product documentation

Owner-authorized supplementary [FEATURE_CATALOG](product/FEATURE_CATALOG.md) describes evidence-backed capabilities; [USER_GUIDE](guides/USER_GUIDE.md) provides English UI labels with Sinhala training explanations. These do not replace the machine feature/requirement registries or the four canonical owners. See root instructions for ongoing user-visible change maintenance.

<a id="popular-session-starts-policy"></a>
## Bounded Popular Reserved Session Start Times policy

Owner approval2026-10-22,CN-POPULAR-SLOTS-001: **Popular Reserved Session Start Times — Synthetic** counts each persisted synthetic=true/SIMULATED_CONFIRMED booking once by latest committed purchased `booking_revision.snapshot.sessionStart`,never confirmed_at. Current purchased room supplies optional exact-venue room attribution;amendment proposals,holds,draft/unconfirmed/unverified outcomes excluded. Fixed24 half-open local hourly bands00:00–24:00,version LOCAL_HOURLY_24_V1;configured business bands remain outstanding. Venue-local date interval[from,to),maximum31 local days. Current stored venue IANA timezone is server authority;fold occurrences share a local-hour band,gaps invent no records. Current revisions/current timezone mean previous reports can change after confirmed amendments/configuration;no historical-as-of reconstruction.

Explicitly extended exact-venue report.booking.synthetic.read requires eligible current membership and fresh pre-disclosure authorization;no booking/bank/admin-label substitutes or stitched grants. No new permission,assignment,bootstrap or delegation. Mandatory attributable read audit must durably commit before disclosure;failure returns sanitized503 without aggregate data. Owner explicitly authorizes only Booking-owned audit V23,one table/constraints/one index/existing append-only guard;V22 and all business tables preserved.

Bounded synthetic dependency exception allows this report without live PayHere;existing CN-PAY-BANK-002/CN-PAY-GW-001 references and wider gateway/provider obligations remain unchanged. OD-16 globally OPEN_DECISION;P9-C02 and P1-C02 unchecked;CN-M-POPULAR-TIME-SLOTS partially implemented only,0/92 requirements accepted. No attendance,arrival,occupancy,revenue,utilization or physical-readiness measure. [Contract](ARCHITECTURE.md#popular-session-starts);[evidence](PROGRESS.md#popular-session-starts).

<a id="synthetic-cancellation-policy"></a>
## Bounded synthetic cancellation policy — 2026-10-23

CN-BOOKING-CANCELLATION-001 owner explicitly approves policies A–L and minimum additive V24 Booking/Payments/Notifications schema. Only an eligible owner, or eligible exact-venue member independently granted booking.synthetic.cancel, may explicitly cancel a persisted synthetic confirmed booking before database time reaches its latest purchased session start. No automatic grants/bootstrap; no administrator/read-permission substitution. Reject any ever-issued credential (including expired/revoked), pending amendment or disputed/incomplete/pending/unknown funding. Recheck authority and deadline under existing locks.

Reserve 100% of eligible source-linked allocated purchased principal with zero deductions as Payments-owned RESERVED_REVIEW_REQUIRED entitlement. This is no approval, execution, settlement or repayment. Original allocations remain immutable and non-spendable. Atomically cancel lifecycle, release only current purchased confirmed block, retain history, receipt, mandatory audit and deduplicated notification fact. No emergency/post-start/issued-credential path. Live delivery, real funds, physical vacancy, commercial fees/taxes and wider OD-07/20/28 remain unapproved. [Implementation/evidence](PROGRESS.md#synthetic-cancellation); [contract](ARCHITECTURE.md#synthetic-cancellation). Cancellation is existing MVP scope; no FF entry or criterion/full requirement acceptance.

<a id="extension-preview-policy"></a>
## Approved synthetic owner extension preview — 2026-10-23

Owner attachment7baf82b8-a415-4ea5-8b76-6be5eec83bc3 approves CN-BOOKING-EXTENSION-PREVIEW-001 policies A–J and this bounded backend implementation. Current eligible owner only;persisted SIMULATED_CONFIRMED,purchased revision1,lifecycle0,strictly before purchased start by database time,no persisted pending amendment and no credential EVER issued. No staff authority,grant/bootstrap or new permission. There are no extension-proposal records/commands in the current schema;this slice creates none.

Positive added minutes must use frozen purchased package whole increments and maximum;zero-price cases excluded. Pricing reproduces original base/guest/add-on/method/tax line items and total using the existing pure calculator,then returns only the exact positive extension difference in integer LKR minor units. No current-publication repricing,new taxes,fees,proration or duplicated purchased charges. Current room constraints may deny a preview;no overlap read promises inventory. Disclosure: “Indicative synthetic extension preview. No additional time is reserved. No payment has been requested. Your booking has not changed.”

Approval excludes reservations,proposal persistence,payment requests/allocations/refund obligations,purchased revisions,credentials,device timing and notification events. Only existing mandatory denial auditing is reused;no new successful-read audit policy/schema is introduced. OD-07/20/28 wider OPEN_DECISION preserved. Full extension reservation,funding,expiry/abandonment,commit,staff and issued-credential/in-session rules require separate authority. [Implementation](ARCHITECTURE.md#extension-preview),[evidence](PROGRESS.md#extension-preview).

<a id="extension-reservation-policy"></a>
## Owner-approved synthetic extension reservation — 2026-10-23

Owner attachmentc578ad5b-622f-4b21-a62b-700805ffff49 approves CN-BOOKING-EXTENSION-RESERVATION-BE-001 policies A–O,three customer APIs and one bounded Booking-owned V25. Attachment37311f1f-ca44-4d4d-bb43-1958c83c4493/CN-EXTENSION-ADMISSION-BUDGET-APPROVAL-001 amends only Policy M:5 creation attempts per rolling60 seconds per authenticated eligible owner across all bookings/venues,separate from ordinary holds. Valid,invalid,conflicting/rejected attempts count;verified committed same-owner/key/canonical-payload replay is free. Changed-payload replay consumes budget and conflicts;over-budget429 takes precedence. Reads and withdrawal excluded from creation budget;current session/ownership/eligibility/CSRF and mandatory audits remain required. Durable PostgreSQL bookkeeping,not local counters;missing/invalid configuration disables creation without invented test defaults.

Current owner,SIMULATED_CONFIRMED,purchased revision1/lifecycle0,pre-start,no pending amendment,no credential ever issued. One ACTIVE reservation per owner and booking. Lifetime exactly600 elapsed seconds clipped to original start;exclusive database deadline,no grace/renewal/replacement. Recalculate frozen positive whole-unit delta at creation and persist acknowledged versioned terms;price expires with reservation. Original session/purchase and confirmed [S,B) block remain unchanged;reserve only [B,B') using EXTENSION_HOLD after whole proposed-session InventoryRules validation. Current authoritative timezone/buffer must match purchased context;captured configuration changes invalidate through audited tail-only release.

ACTIVE/WITHDRAWN/EXPIRED/INVALIDATED are reservation states only. While ACTIVE persists,shared guards reject reschedule,cancellation and credential issuance,including expired-but-unreleased reservations. Dedicated durable worker expiry/invalidation and explicit owner withdrawal release only tail atomically with mandatory audit/receipts. GET never reconciles. Expired/invalid persisted blocking tail is PENDING_RECONCILIATION,not available;mandatory audit failure retains prior state for recovery. No payment request,allocation,funding/refund reservation,financial settlement,purchased extension commit,staff authority,grant/bootstrap,credential/device/notification change. Late funding cannot revive inventory;financial handling remains separate. Occupancy UNKNOWN/readiness UNVERIFIED. Wider OD-07/20/28 remain OPEN_DECISION;full P6 and formal requirements not accepted. [Architecture](ARCHITECTURE.md#extension-reservation),[evidence](PROGRESS.md#extension-reservation).


<a id="release1-owner-priority"></a>
## Owner Release1 priority — 2026-10-25

Owner attachment “CINENEST — 21-DAY CUSTOMER RELEASE” authorizes release planning/prioritization and controlled documentation publication only. The first customer-release target prioritizes **online cinema booking, independently verified manual bank payment and qualified physical Smart Lock access**. Online booking does not mean hosted online payment. Proposed21-calendar-day window:25October–14November2026 inclusive,Asia/Colombo;this is a target,not a confirmed launch or staff/vendor commitment.

All92requirements,74criteria,P0–P10,11workstreams and existing dependency/acceptance/demonstration gates remain intact. Other full MVP clauses may be scheduled later,not removed or accepted. The [existing execution registry](execution/change-sets.json) release1DeliverySlice is a scheduling projection;[PROGRESS](PROGRESS.md#release1-delivery) owns schedule/evidence/blockers. No business/financial/tax/identity/PIN/re-entry/room-readiness policy,grant,provider,hardware,real operation or deployment is approved here. In particular,existing gateway-dependent launch/demonstration edges remain blocking unless separately reconciled by the owner;manual-first priority is no waiver.

Reuse existing software and backend-authoritative order:discovery/calendar → explicit hold → immutable quotation/review/explicit acceptance → required verification → eligible bank request → independent receipt review/credit verification/allocation → guarded confirmation. A request is not a confirmed booking;read-only calendar is advisory. Current bank/identity/confirmation/access implementations remain synthetic;receipt review is not verified credit,verified funds are not safe inventory/admission,and SIMULATED_CONFIRMED is not a real commercial confirmation. Actual real-bank mode,private payslip handling,hardware PIN adapter,re-entry,enforced original-ID check-in and physical readiness require separately authorized bounded implementation and qualified evidence. Emergency egress stays independent of payment,PIN,network and cloud.

### 2026-10-30 owner critical-path reset — current priority

The owner supersedes the later authentication/advertising next-work priority with the original customer journey: Booking → real manual bank payment → independent bank-credit verification → guarded commercial confirmation → booking-bound physical Smart Lock access. Preserve completed Customer Website, manual authentication, Google software/qualification evidence, Customer Profile, Advertising S1/owner UAT, public-media A, existing booking/payment software and SmartLock S1. These bounded outcomes are not production acceptance.

Execution priority HOLD: Facebook S2-B; advertising public-media B–F and further advertising storage/scanner work; optional analytics/UI enhancements. Existing authorizations, code, immutable evidence and unresolved exact-owned Unit B resources are retained. HOLD is not deletion, cleanup permission, acceptance, cancellation or a new implementation authorization. Do not resume these workstreams without a new owner instruction. No further Unit B diagnostic/cleanup work is on the Release1 development critical path; destructive cleanup still requires its verified safety conditions and bounded authority.

Priority order: approved commercial quotation rules; authoritative room availability/blocking; real bank instructions; real-receipt privacy/admission; independent bank-credit verification; guarded commercial confirmation; booking-bound PIN lifecycle; physical access/independent emergency egress; customer UAT; GO/NO-GO. Existing G-COMMERCIAL/G-ROOM-BLOCK/G-BANK/G-PRIVACY/G-HARDWARE/G-ADMISSION/G-DELIVERY/G-RECOVERY/G-LAUNCH gates are retained. Actual prices/tax/terms, bank authority/staff independence, qualified privacy review, exact device/installer and safety evidence cannot be invented. GP-01/02/08/10 bounded approvals remain; real receipt admission stays DENY.

Maintain original Release1 denominator21 and full MVP denominator74 separately. Local authentication/profile/advertising evidence is supplementary mapped scope, not new original checkpoint passes. Owner Advertising UAT is local and feature-specific, not end-to-end customer-release UAT. All92 requirements,15/74 checked criteria and existing formal acceptance remain unchanged. [Current execution and proposed next bounded task](PROGRESS.md#release1-critical-path-reset).

### Room Blocking bounded implementation authority — 2026-10-30

The current owner explicitly authorizes CN-R1-ROOM-BLOCK-CONTRACT-001 disabled-by-default local synthetic create/detail/list, explicit interval/conflict rejection, existing inventory integration, idempotency, optimistic revision checks, atomic audit, inventory.block.create definition, minimal Admin UI and tests. This supersedes only the prior missing implementation approval for this slice. Rooms configuration authority and Booking inventory ownership remain; no direct cross-module repository access. No silent cancellation, automatic reopening, production grants, payment/refund/access/provider changes or production activation. The owner subsequently approved the exact two-table DDL and the separately bounded empty-journal TRUNCATE guard correction at [ARCHITECTURE](ARCHITECTURE.md#room-blocking-ddl-proposal), for isolated synthetic validation only. No broader release gate or formal acceptance is closed.

<a id="staging-bank-instructions-policy"></a>
## Bounded staging bank instruction approval — 2026-10-25

Owner explicitly approves BI-01–BI-08 and implementation of CN-R1-BANK-INSTRUCTIONS-001:Payments-owned immutable revision metadata,version-specific secure references,independent exact-venue bank.instructions.read definition without assignments,immutable new synthetic-request binding,mandatory audit,two protected GETs and existing Admin Bank panel. Additive migration authorized only after checking current schema/migrations;V26 clean/populated upgrade tests verify the approved DDL. This is non-payable staging only,not commercial receiving-account approval.

Initial catalogue contains only fixed NO REAL RECEIVING ACCOUNT/DO NOT TRANSFER MONEY fixtures. No arbitrary URL/path/provider or mutable latest reference,no real account records,seeds,financial transactions,role/grant assignments or runtime publication/approval/account-change commands. Historical requests are not backfilled;new explicitly created staging requests pin the effective revision matching their existing immutable synthetic instruction version. Read and replay never rebind. Audit failure prevents disclosure/binding commit. Account labels never substitute for current exact-venue authority;request-bound reads additionally retain existing independent staff request-read restrictions.

BI-07's wider production compromise/customer correction procedure is not implemented:stop the new feature and escalate;no silent replacement,notification or automatic money movement. G-BANK/G-COMMERCIAL and OD-17/20/24/25/27/28/29 remain globally OPEN/unqualified. Commercial price/tax/terms,real receipt privacy/retention,qualified bank evidence/reviewers and hardware/admission remain separate gates. Receipt review,credit,allocation,Booking and Access remain independent. No physical readiness or emergency-egress authority changes. [Technical contract](ARCHITECTURE.md#staging-bank-instructions),[evidence](PROGRESS.md#staging-bank-instructions).


<a id="receipt-privacy-technical-policy"></a>
## Owner-approved bounded receipt technical policies — CN-R1-PAYSLIP-BOUNDARY-001

Owner explicit approval recorded2026-10-26(Asia/Colombo),documentation only. GP-01:bank deposit/transfer receipts only;salary payslips,identity documents,passwords,PINs andOTPs are outside this receipt workflow. GP-02:initialPNG/JPEG,maximum5MiB(5242880bytes)per image,20MP(20000000pixels),two images/request. BroaderPDF obligations remain preserved/unresolved;this initial scope does not remove them. GP-08:existing fail-closed quarantine,integrity verification,ClamAV scanning and signature freshness(including unchanged24h requirement)are preserved. GP-10:real customer receipt admission remains DISABLED/DENY.

GP-03,GP-04production scope,GP-05,GP-06,GP-07appointments andGP-09 remain unresolved. This is no lawful-basis/privacy/legal signoff,retention duration,personnel appointment,production storage qualification or receiving-bank authority. No application implementation,migration,runtime grant,real receipt processing,real banking or deployment authorization. GlobalOD-05/OD-26 remainOPEN_DECISION;all historical approvals remain intact. G-PRIVACY/G-BANK/G-COMMERCIAL and launch gates remain blocked at their owning scope. All92requirements,74criteria,15checked and0/92formal acceptance remain unchanged.

Exact owner text/date/hash and bounded machine projection are in [existing decision registry](decisions/cinenest-open-decisions.json);[recording evidence](PROGRESS.md#receipt-privacy-technical-policy-recording). Existing synthetic/local software verification is separate from these limited policy approvals.


<a id="lock-registry-foundation"></a>
## Bounded inactive Smart Lock registry — owner-authorized foundation
The owner explicitly authorized the qualification-only device registry under CN-R1-LOCK-ADAPTER-001 on 2026-10-26. IoT owns stable registered identity, immutable metadata revisions, declaration provenance, command receipts and audit. Registration means REGISTERED/UNQUALIFIED, not compatible, installed, assigned, active or physically accepted. Device replacement and room assignment remain later separately authorized work.
Dedicated iot.lock.registry.register and iot.lock.registry.read capabilities are independently exact-venue scoped; definitions do not assign grants. Eligibility, current membership, current grant and POST CSRF remain mandatory; no administrator bypass or reuse of lighting grants. Operational assignments remain UNASSIGNED. Only fixed non-payable/network-free qualification references are admitted;no native provider credentials or real PINs. Global OD-02/G-HARDWARE/G-ADMISSION,commercial/privacy,readiness and emergency-egress boundaries remain unchanged. [Architecture](ARCHITECTURE.md#lock-registry-foundation);[verification](PROGRESS.md#lock-registry-foundation).


<a id="customer-website-reprioritization"></a>
## November14 customer website/authentication priority — planning authority only
Owner request2026-10-26 prioritizes inspectable customer/admin website,manual registration/login,own profile,Google SSO,Facebook Login and homepage banner management. It authorizes Release1 reprioritization,existing local preview and bounded change-set preparation;it explicitly does not authorize the later Identity/content implementations or bypass provider/security approvals. The original92requirements/74criteria,conditional21dayRelease1 and proposedWeeks4–12 remain;this is the current delivery-priority overlay,not a competing scope/roadmap or launch approval.
CN-C01/CN-C02/CN-C08/CN-A01/CN-A03/CN-A06/CN-A12/CN-NFR-01/02/03 remain in their original owners and acceptance records. Manual credentials/new-account admission need a separately approved bounded Identity policy and implementation authorization. Existing synthetic-only account association remains authoritative. Additive Facebook-provider and non-financial homepage-content proposals are discovery-only FF-0001/FF-0002;no new requirement IDs or denominator change. Banner proposals exclude loyalty,discounts,referrals,financial promotions and public use of receipt evidence storage;existing engagement execution deferrals are unchanged.
No matching-email account merge,no implicit staff grants,no provider secret in Git,no production privacy/real-bank/hardware admission or acceptance inferred. G-COMMERCIAL/G-BANK/G-PRIVACY/G-HARDWARE/G-ADMISSION and other launch gates remain. [Bounded execution/status](PROGRESS.md#customer-website-preview);[architecture admission](ARCHITECTURE.md#customer-website-readiness).


<a id="local-customer-auth"></a>
## Owner-authorized local synthetic customer authentication
CN-R1-CUSTOMER-AUTH-001 explicitly authorized2026-10-26:local synthetic-only self-registration,test-email ownership verification,email/password login,existing JDBC sessions/logout,Identity-owned additive persistence,frontend forms and security/real-browser verification. This bounded authorization succeeds the earlier planning-only B unit;that historical record remains unchanged. It does not close global Identity/privacy/admission decisions or grant production self-registration authority.
Only reserved example.test identities are admitted. Registration creates a new INELIGIBLE synthetic account without scopes,grants,external identity links or commercial/payment/access authority. A live single-use private test-email token can activate only that new pending account at its original revision;it cannot reactivate suspended accounts or merge matching-email OIDC identities. Test verification is not real email delivery,age/identity review or commercial admission. Existing associated synthetic OIDC accounts remain unchanged.
Approved password configuration:Spring Security PBKDF2-HMAC-SHA256,600000iterations,random salt,versioned hashes,15–128characters without silent truncation. Login throttling and bounded hashing protect the local qualification surface;numeric local resource defaults do not establish production policy. Password recovery,profile edits,Google/Facebook integrations,real customer/email admission,runtime grants,financial/booking/access activation and deployment remain excluded. All92requirements,74criteria,15checked and0formal requirement acceptance remain unchanged. [Technical owner](ARCHITECTURE.md#local-customer-auth),[evidence](PROGRESS.md#local-customer-auth).


<a id="google-sso-s1"></a>
## Google SSO S1 — explicit bounded owner authority
Owner reply2026-10-26 “Authorize this bounded S1 scope” authorizes disabled-by-default local synthetic Google OIDC integration,pre-associated issuer/subject accounts only,manual/JDBC coexistence,frontend/error handling and isolated real-stack/security tests. New-account admission,runtime linking/unlinking,migrations,grants and live-provider activation remain excluded. This bounded scope succeeds the historical D planning-only unit only for S1;no wider account/privacy/admission policy is closed.
Only an already associated ELIGIBLE synthetic account may sign in;email never creates,links,merges or activates an account. Missing/unverified email on a cryptographically validated,already-associated subject is not new admission or an email-ownership claim. Unknown subjects are denied even if email matches a manual account. Existing UUID,manual credentials and history remain unchanged;suspended/ineligible accounts remain denied. Production and real Google login remain BLOCKED_PROVIDER/BLOCKED_AUTHORIZATION until separately supplied owner-controlled configuration and qualification authority. Facebook remains unavailable. No runtime associations are created by the application;fixtures are isolated test setup only. [Architecture](ARCHITECTURE.md#google-sso-s1),[evidence](PROGRESS.md#google-sso-s1).


<a id="google-sso-s2a"></a>
## Google S2-A — bounded disabled live-provider adapter
Owner explicitly authorized S2-A implementation only:default-disabled live Google configuration,strict discovery/endpoint validation,private backend credential resolution,pre-associated synthetic issuer/subject admission,existing sessions/security/manual coexistence and isolated contract tests. This is not S2-B live execution authority. No Google credentials were created,no live Google account login occurred,no new accounts/links/grants/migrations or commercial/production admission were enabled. Existing S1 history and all global decisions remain unchanged. S2-B requires separately approved owner-controlled configuration,test identities/associations and live qualification;S2-C production/customer admission remains excluded. [Technical contract](ARCHITECTURE.md#google-sso-s2a),[evidence](PROGRESS.md#google-sso-s2a).


<a id="facebook-sso-s1"></a>
## Facebook Login S1 — bounded owner authority (2026-10-28)

CN-R1-FACEBOOK-SSO-001 is explicitly owner-authorized only for disabled-by-default,local synthetic-only Facebook Web Login and isolated tests. FF-0001 is the same additive provider request;the earlier CN-R1-FACEBOOK-LOGIN-001 preparation label is historical,not another implementation task. CN-C02/CN-NFR-02/CN-NFR-03 provide cross-cutting traceability,not newly accepted or renumbered requirements. Only existing pre-associated eligible synthetic accounts may enter;no email merging,new customer admission,runtime linking,grants or migrations. Manual credentials and Google associations remain unchanged. Live Facebook and production activation require separate authority and provider qualification.

Selected protocol:Meta manual Web Authorization Code flow;opaque access token and app-bound token inspection,not assumed Google ID tokens/OIDC claims. Minimum public_profile only. The explicit CineNest app-scoped association namespace is not a provider-issued issuer claim. Current official reference:[Meta manual Web Login](https://developers.facebook.com/docs/facebook-login/manually-build-a-login-flow/) (reviewed current v26.0 examples). All provider calls in S1 target an isolated loopback fixture;no actual Facebook login is claimed. [Technical contract](ARCHITECTURE.md#facebook-sso-s1),[evidence](PROGRESS.md#facebook-sso-s1).


<a id="facebook-sso-s2a"></a>
## Facebook S2-A bounded implementation authority (2026-10-28)

Owner explicitly authorized disabled-by-default Identity-owned Meta live-provider adapter preparation,isolated security/browser tests and existing manual/Google/JDBC coexistence only. No actual Meta authentication,customer creation,email merging,linking,grants,migration or production admission is authorized. S1 remains available unchanged. Callback-origin approval/provider acceptance is absent;live execution stays DENY. Environment gates are technical controls,not approval evidence. FF-0001 remains IN_PROGRESS for whole-provider scope. [Technical owner](ARCHITECTURE.md#facebook-sso-s2a),[actual evidence](PROGRESS.md#facebook-sso-s2a). Global policies,92requirements and formal acceptance remain unchanged.


<a id="local-https-ingress"></a>
## Owner-authorized local HTTPS authentication compatibility — 2026-10-28
Under CN-R1-FACEBOOK-SSO-001 S2-B the owner explicitly authorizes non-production local HTTPS ingress and the smallest development-origin compatibility corrections. No live Google/Facebook execution,provider-console changes,new accounts/associations,grants,migrations or production admission is authorized. The local candidate is https://localhost:4443;Meta acceptance/registration remains NOT_VERIFIED. The existing HTTP Google qualification configuration is preserved. Global commercial/privacy/hardware gates and formal acceptance remain unchanged. [Technical boundary](ARCHITECTURE.md#local-https-ingress),[evidence](PROGRESS.md#local-https-ingress).


<a id="local-customer-profile"></a>
## Bounded local customer profile — CN-R1-CUSTOMER-PROFILE-001

Owner authorization permits Identity-owned self-profile viewing/editing in an explicitly enabled local-synthetic environment only. Editable fields are full name and optional, unverified phone. Customer ID, existing verified manual email/status, current eligibility and linked provider **types** are read-only; no provider subject or credential disclosure. Profile edits do not grant commercial, payment, staff or access eligibility. Existing Booking-owned history remains a separate protected read. Production personal-data admission/retention and phone verification are not approved by this slice.

A separate explicit owner authorization permits additive V29 profile/audit persistence only after verifying V28 head. V1–V28, external identity associations, credentials, runtime grants and other module tables remain unchanged. Traceability is partial CN-C02/C08 and CN-NFR-02/03, not full requirement/formal acceptance. Technical boundary: [ARCHITECTURE](ARCHITECTURE.md#local-customer-profile); actual evidence: [PROGRESS](PROGRESS.md#local-customer-profile).


<a id="admin-advertising-priority-and-admission--2026-10-29"></a>

## Admin advertising priority and admission — 2026-10-29

Owner direction for `CN-R1-ADMIN-ADVERTISING-001` is APPROVED priority and documentation preparation only. Facebook S2-B is **HOLD_OWNER_INSTRUCTION**: no Meta qualification, identity capture or live-login testing without a new owner instruction. Existing capture uncertainty and provider restrictions remain historical evidence; HOLD does not resolve them.

This is the current execution name for existing `CN-R1-HOMEPAGE-CONTENT-001` unit F / FF-0002, not another backlog or requirement. Implementation authority remains **NOT_GRANTED**. The smallest proposed slice is disabled-by-default local synthetic-only, venue-scoped non-financial banners owned by existing Rooms. It selects existing original illustrative assets only; uploads, production media qualification, public storage ACLs and commercial offers are excluded. Concept-image disclosure remains mandatory; no claim of actual venue photography or unverified screening rights.

Separate owner approval is required for Rooms ownership, venue-only scope, additive V30 (head currently V29; exact DDL/clean/upgrade tests before execution), dedicated content permission definitions, local fixture authority and publisher policy. Proposed independent publisher must differ from the current content author; this is a proposed content policy, not an inferred banking approval. A disposable local test environment with two synthetic content operators and exact-venue, expiring test-only fixture grants requires explicit bounded approval; no ordinary runtime/production assignments are authorized. Technical contract: [Architecture](ARCHITECTURE.md#admin-advertising-admission-contract); UI: [Design](DESIGN.md#admin-advertising-proposed-workflow); evidence/handoff: [Progress](PROGRESS.md#admin-advertising-priority-admission).


<a id="admin-advertising-s1"></a>

## Local Admin Advertising S1 — owner-authorized scope

2026-10-29 explicit owner attachment `a0065c8f-08a9-44cb-a707-f4882e913892` authorizes disabled-by-default local synthetic-only Rooms-owned venue banners, additive V30 after head/DDL tests, dedicated content permission definitions, independent publishing, fixed existing illustrations and minimum isolated content-only fixtures. This supersedes the earlier admission-only NOT_GRANTED state only for this bounded S1. Existing unit F / FF-0002 remains the same feature; no additional requirement or roadmap is created.

Staff can create/edit drafts, select fixed illustrations, schedule/order, preview, publish/unpublish and inspect immutable content revisions. An author cannot publish their own content; a current exact-venue publisher with read authority is required. Anonymous homepage visibility is limited to complete enabled venues and published snapshots within the server-authoritative interval. Concept-image disclosure remains mandatory. No discounts, upload/cloud media, confidential evidence reuse, commercial package changes, production grants or deployment. Facebook S2-B remains HOLD; no provider capture or live login is authorized. Existing full acceptance and all commercial/privacy/physical gates remain unchanged. [Contract](ARCHITECTURE.md#admin-advertising-s1), [UI](DESIGN.md#admin-advertising-s1), [evidence](PROGRESS.md#admin-advertising-s1).


<a id="advertising-public-media-admission"></a>

## Advertising public media and production admission — PROPOSED ONLY

2026-10-29 owner attachment193e793f-4964-43f4-80a2-abebb7072dc8 authorizes contract preparation only under existing CN-R1-ADMIN-ADVERTISING-001 / unit F / FF-0002. S1 owner UAT remains LOCAL PASS; this is not production admission. No new requirement/task/decision acceptance is created. All choices below require explicit bounded approval, including any similarity to receipt policy. Existing approved Ubuntu/Docker development direction and AWS deferral remain; neither local receipt storage nor this proposal is a production-media qualification.

| Owner choice within this task | Bounded proposal | Unresolved approval/input |
|---|---|---|
| Image policy | Static PNG/JPEG input only;5MiB per image,20MP,each edge<=8192px,minimum960x540,one image per banner revision,16:9 aspect within1%;reject rather than silently crop. Exclude SVG/GIF/PDF/HTML/archives/animation. Canonical fresh RGB PNG,max1280px width,no enlargement,<=5MiB;strip metadata and flatten alpha onto white. Existing five WebP fixtures remain unchanged. | Explicit formats/limits/aspect/output approval; accessibility and artwork review. These are proposals,not approved GP-02 extensions. |
| Storage direction | First qualify a Rooms-owned,separate local SeaweedFS namespace/service/credentials/volume with no anonymous access. Production candidate only:private S3 Standard ap-south-1 plus restricted HTTPS delivery/CDN. | Local A authority; production account,provider/region,domain,cross-border review,budget and resource owner. AWS remains deferred. |
| Malware policy | Quarantine first;scan original and canonical bytes;fresh<=24h ClamAV signatures,record engine/version/time/digests;fail closed on all unknown/stale/timeout/unavailable outcomes. | Public-media policy adoption,scanner resources/timeouts/signature egress and independent security reviewer. Existing private-policy approval is not public-media execution authority. |
| Editorial authority | Current exact-venue read/edit/publish retained. Proposed separate media read/upload/approve definitions;no assignments. Media approver differs from uploader;publisher differs from banner author and media uploader. | Named editors,independent reviewers/publishers,scope,effective dates and separately authorized production assignments. |
| Rights/privacy | Publisher verifies image ownership/licence,permitted commercial use,attribution,identifiable-person permissions and AI illustration labels before approval. No sensitive documents,customer evidence,unapproved discounts or pricing claims. | Actual rights evidence/content owner;qualified privacy/legal review for identifiable people,logs,subprocessors and transfers where applicable. No legal compliance conclusion. |
| Cache/takedown | Banner catalogue remains no-store with existing<=15s connected-client refresh. Proposed image browser/edge TTL<=60s with no stale-on-error serving;versioned URLs. Emergency deny plus CDN invalidation. | Owner acceptance of bounded cached-image exposure and a measured takedown objective. Previously downloaded/offline copies cannot be revoked. |
| Retention/recovery | Separate schedules for originals,rejected/quarantined files,canonical derivatives,unreferenced versions,audit,backups and processing journals;legal hold and referenced-version guards. | Owner/legal schedules,RPO/RTO,backup regions,key custody,restore reviewer and deletion evidence. No periods or statutory duties selected. |
| Activation | Production stays DENY until A–F gates,external evidence and explicit owner activation. | Separate implementation,resource/grant,production UAT and activation authorizations;local UAT never substitutes. |

[Exact ports,proposed APIs/persistence,delivery and costs](ARCHITECTURE.md#advertising-public-media-admission). Existing92 requirements/74 criteria and formal acceptance remain unchanged;global privacy/banking/physical gates and Facebook HOLD remain.


<a id="advertising-media-unit-a"></a>

### Advertising public-media Unit A — bounded owner authority, 2026-10-29

The owner explicitly authorizes only the isolated local synthetic storage foundation and the subsequent monitored-budget/exact-owned-cleanup addendum under CN-R1-ADMIN-ADVERTISING-001. This supersedes the earlier A NOT_GRANTED proposal only for this bounded implementation; preserve that historical preparation and B–F NOT_GRANTED. No format/publication/production policy is approved by implication.

Per run: exactly one fresh cn-ads-a-32hex namespace/bucket/container/volume; at most10 cumulative object versions including retries/tamper/delete markers,2MiB each,20MiB cumulative submitted payload,128MiB monitored whole-test-data budget. The budget is not a kernel filesystem quota. Pre/post checks must fail closed when over budget or unmeasurable. Docker ceilings1CPU/1GiB/128PIDs; cached pinned image,loopback only;900s execution plus30s total cleanup. Exact manifest/labels/immutable run identity must positively establish ownership before removing versions,markers,bucket,container and fresh volume; verify absence on success/failure. Cleanup failure stops further execution and retains private sanitized unresolved-resource evidence. No adoption,prune,unowned/historical cleanup,cloud/paid resources,receipt data/keys/journal,uploads,public delivery,production media,grants,migrations or other-module changes. Facebook remains HOLD. Implementation/qualification outcomes belong in PROGRESS; authority is not qualification or acceptance.

<a id="qualification-room-lock-assignment"></a>
## Qualification-only Room → Lock Assignment — source authorization

CN-R1-IOT-ROOM-LOCK-ASSIGNMENT-001 owner authorization (2026-11-01) admits only IoT application/domain changes, required ports/adapters, protected create/list/detail, focused tests and an exact additive DDL proposal. It does not authorize migration creation/execution, runtime startup, fixture/grant writes, provider calls or customer access. Existing registry identity and Rooms public facts are reused; no hardware model or installation acceptance is inferred.

Only initial immutable assignment revision1 is in scope. One room and one registered device may participate in at most one current qualification binding; no reassignment, release, replacement or activation operation. New bindings remain UNQUALIFIED and customerAccessEnabled=false regardless of declared capabilities or room enabled state. Rooms still owns availability/readiness; creating a qualification binding does not make a disabled room bookable. Independently scoped assignment create/read permissions define authority but create no grants. No production, financial, admission, PIN, physical device or emergency-egress change. Exact DDL remains OWNER_APPROVAL_REQUIRED; [technical proposal](ARCHITECTURE.md#qualification-room-lock-assignment), [actual preparation evidence](PROGRESS.md#qualification-room-lock-assignment).

Subsequent Owner approval under the same task admits the exact documented V33 SQL and one independently bounded 10-minute PostgreSQL qualification window. This supersedes only the earlier persistence/runtime preparation restriction for those exact operations. It does not enable production or physical/customer access. Actual qualification and preserved history are recorded in [PROGRESS](PROGRESS.md#room-lock-assignment-v33).

<a id="plug-play-lock-p1"></a>
## Provider-independent Smart Lock P1 — bounded owner approval

CN-R1-IOT-PLUG-AND-PLAY-P1-001 authorizes inert IoT contracts,explicit descriptor catalogue and pure compatibility policy only. Exact hardware model/SKU/firmware selection is deferred by Owner to the final development phase;OD-02/G-HARDWARE/G-ADMISSION stay blocked. No manufacturer-name inference:SUPPORTED/UNSUPPORTED/UNKNOWN/REQUIRES_PHYSICAL_VERIFICATION are declarations;unknown or physically unverified requirements deny contract compatibility. Even compatible declarations never qualify hardware or enable customer access. Existing S1/V33,booking/payment eligibility,scoped authority,immutable persistence and independent emergency egress remain unchanged. Single-organization/venue scope remains;no new tenant model.

No runtime adapters,discovery/onboarding activation,HTTP endpoints,grants,provider connections,PINs,credentials,device commands or new persistence. Every provisioning/revocation policy request denies before touching the adapter. assignmentState=UNQUALIFIED/customerAccessEnabled=false permanently for this slice. [Technical contract](ARCHITECTURE.md#plug-play-lock-p1);[execution](PROGRESS.md#plug-play-lock-p1).


## Independent staging bank instruction publication — source preparation

CN-R1-BANK-INSTRUCTION-PUBLICATION-001: Owner-authorized backend-only PROPOSED → REVIEWED → PUBLISHED preparation for the existing closed non-payable fixture catalogue. Dedicated exact-venue proposer and publisher authority are independent; the proposer cannot review or publish their own revision. The reviewing independent publisher must publish that same immutable snapshot. No real receiving-account authority is established. STAGING_ONLY, realPaymentEnabled=false and realReceiptAdmission=DENY remain mandatory. Source is prepared/offline tested; persistence, runtime and protected successor admission remain separately gated. [Exact technical proposal](ARCHITECTURE.md#bank-instruction-publication-ddl); [verified outcomes](PROGRESS.md#bank-instruction-publication-preparation). Original requirements and formal acceptance remain unchanged.

Owner separately approved the exact additive persistence proposal; V34 migration source is prepared, not applied. No runtime, real-bank or production authority accompanies this schema approval. Technical and commercial acceptance remain unchanged.


<a id="day06-sole-owner-assurance-policy"></a>
## Day 06 limited sole-owner synthetic-preparation assurance — 2026-11-04

Decision CN-DAY06-SOLE-OWNER-ASSURANCE-EXCEPTION-001 is explicitly approved by Hasitha Wijerathna as accountable Owner and Technical Setup Operator,subject to canonical governance admission. Classification: OWNER_OPERATED_AUTOMATED_VERIFIED. This label identifies the approved assurance model;it does not claim that a future run has passed automated verification. Scope is temporary synthetic-only Day 06 Room Blocking UAT preparation in a separately authorized disposable environment. This decision is not independent human approval and does not replace independent release review or formal acceptance.

Owner explicitly accepts these residual risks:
- Combined Owner/Setup Operator responsibilities.
- Absence of independent human review during synthetic preparation.
- Owner-controlled evidence and signing-key risks.
- Limitations of automated security tests.
- Synthetic testing not establishing production or physical readiness.

Required controls remain exact approved execution manifests,automated security and negative-authorization tests,time-limited exact-venue permissions,cryptographically protected evidence,independently anchored receipts only where separately approved,complete before/after state verification,explicit risk acceptance,strict production separation,and shutdown/cleanup verification. No external anchoring,signing keys or immutable custody is established by this record. Exact signing/integrity mechanism,key custody,protected storage,access restrictions,retention deadline,and external anchoring approval/implementation remain unresolved.

Non-waivable controls:legitimate issuer authentication,exact-venue RBAC/ABAC,CSRF,credential epochs,V28 credential immutability,V35 append-only recovery history,attributable audit,preserved-database protection,independent release review,and commercial/privacy/physical-safety gates. Existing accountability and separation-of-duties requirements remain unchanged. G-ROOM-BLOCK independent release review remains NOT_SATISFIED;Day 06 acceptance PENDING. Stages A–E NOT_AUTHORIZED;production authorization NONE. No snapshot,clone,migration,account,grant,recovery,password,provider,physical-access or deployment authority is supplied. Each stage still requires separate bounded execution approval. Policy publication on a dedicated branch does not make it effective on main. [Admission evidence](PROGRESS.md#day06-assurance-governance-admission).

<a id="day05-commercial-owner-preferences"></a>
## Day05 initial venue commercial preferences — bounded planning

CN-R1-COMMERCIAL-QUOTE-001: Hasitha Wijerathna selected LKR base250000 minor units, included180minutes/four guests, maximum five guests, each additional60minutes100000minor, fifth guest80000minor and optional PS4 per-session100000minor subject to equipment availability and applicable usage rights. Online fee10000minor is subject to Finance review;cleaning buffer15minutes is subject to approved operating constraints. These are Owner preferences for the initial venue,not active commercial prices. Configuration DAY05_INITIAL_VENUE_COMMERCIAL_V1/version1 remains OWNER_PREFERENCES_APPROVED_SCOPE_PENDING. Actual venue/room IDs,maximum selectable duration,effective date,tax,cancellation/refund/legal terms,required Finance/Legal/operational approvals and PS4 equipment/rights remain unresolved. No synthetic UAT identity is promoted to the commercial venue. Existing bounded arithmetic/add-on policies remain;no historical global decision is closed. [Offline contract](ARCHITECTURE.md#day05-commercial-offline-contract),[evidence](PROGRESS.md#day05-commercial-offline-publication).

<a id="day05-commercial-policy-drafts"></a>
## Day05 commercial policy drafts — bounded synthetic implementation

Pricing-owned Commercial Policy Draft Management provides venue/package-scoped versioned policy proposals and revision-bound synthetic Finance/Legal/Operations review. Draft review status is not commercial activation or proof of professional approval. Tax, fees, cancellation/refund and effective-period proposals remain inactive; actual venue scope and genuine approvals remain required. commercialIssuanceEnabled=false, checkoutEnabled=false, customerAccessEnabled=false. Existing synthetic quotes, historical accepted quotations and purchases remain preserved. Day05 INCOMPLETE; official acceptance accounting unchanged.

[Technical evidence](PROGRESS.md#day05-commercial-policy-drafts).

<a id="commercial-preview-room-qa"></a>
## Synthetic commercial preview and Room Blocking QA — 2026-11-06

Synthetic commercial preview is an observation, classified SYNTHETIC_PREVIEW_NOT_OFFER. It shows exact held scope, selected package/add-ons, safe policy-candidate revision/hash and known monetary components; no payable total or commercial authority. Missing or ambiguous policy, tax/fee decisions, equipment/rights and genuine approvals remain explicit blockers. Reviewed V36 drafts are not active commercial policy. No quotation, hold, booking, payment or acceptance is created by preview.

Business readiness matrix: OWNER_SELECTED — existing LKR2500/180minutes/four included guests/max five, additional60minutes LKR1000 and fifth guest LKR800 preferences remain scope-pending. PENDING_OPERATIONAL_VERIFICATION — actual operational venue/room identities, capacities, hours, cleaning/staffing and PS4 availability/rights. PENDING_SPECIALIST_REVIEW — tax, payment fees, cancellation/refunds, privacy/identity duties, banking responsibilities and qualified Finance/Legal/Operations evidence. APPROVED_WITH_EVIDENCE — this exact synthetic-only software implementation authority, not business activation. DEFERRED — production/customer/physical operation until their separate gates. No new business rejection or approval is inferred. Independent release review and emergency egress obligations remain mandatory.

[Technical evidence](PROGRESS.md#commercial-preview-room-qa).

<a id="day05-v37-policy-binding"></a>

## Day 05 V37 commercial policy binding foundation

V37 adds a Pricing-owned, non-issuing binding foundation. It pins exact venue, room and package version to an immutable V36 revision and hash. Synthetic review records are qualification evidence. Operational approval intake, commercial issuance, checkout and customer access remain disabled. [Technical evidence](PROGRESS.md#day05-v37-policy-binding).


## V38 trusted commercial approval intake

V38 admits signed commercial-policy approval evidence in synthetic qualification only. Real specialist appointments, trust roots and commercial issuance require separate approval.


## V39 policy activation and V40 internal quotation fixtures

V39 and V40 add local fixture-only policy activation and quotation issuance foundations for CN-R1-COMMERCIAL-QUOTE-001. Issued fixtures are non-offers, isolated from V7 quotations and payment or booking operations. Actual Finance, Legal and Operations decisions, operating scope, trust roots and activation authority remain external gates. Commercial issuance, checkout and customer access stay disabled.


## V41 customer commercial quotation foundation

The V41 customer quotation foundation for CN-R1-COMMERCIAL-QUOTE-001 is default-disabled. An authenticated customer request with valid CSRF receives an unavailable response. Isolated tests may exercise synthetic qualification snapshots, which are non-offers. Commercial issuance requires genuine specialist authority, approved trust roots and separate activation. Checkout and customer access remain disabled.


## V42 operational commercial policy and quotation

V42 extends Day 05 with default-disabled operational policy activation and quotation issuance. Genuine specialist authority, approved trust roots and release authorization remain separate Day 05 gates.

<a id="synthetic-extension-funding-request-policy"></a>
## Bounded owner-only synthetic extension funding requests

The eligible owner may explicitly record one synthetic BANK funding request for effective reserved extension coverage. Bind the current venue, reservation and purchase revisions, package version, frozen commercial terms, exact positive LKR amount and existing exclusive database-time deadline. Use the existing frozen reservation references. Owner recovery uses the original command key and remains available after expiry, withdrawal or invalidation. Identical replay returns the same request. A changed command conflicts.

The approved OD-07/20/28 implementation scope keeps the request unfunded. Late, disputed, unmatched and excess credit require separate Finance handling. Staff advisory, allocation, refunds, purchased extension confirmation, automatic inventory revival and admission remain outside the scope. This scope gives no operational Finance, Legal or commercial-release approval. [Architecture](ARCHITECTURE.md#synthetic-extension-funding-request).

<a id="part1-continuous-hours-direction"></a>
## Owner direction for PART 1 commercial configuration

The Owner's current direction is a 24/7 configurable private cinema, manual bank deposit/transfer only and staffed check-in. The initial editable planning values are CineNest, CineNest Main Branch, Asia/Colombo, seven full operating days, one room, capacity five, 180-minute minimum, LKR 2,500 base with four guests, LKR 1,000 additional hour, LKR 800 fifth guest and 15-minute cleaning buffer. Optional LKR 1,000 PS4 service stays disabled pending equipment and rights verification. These planning values supersede earlier incompatible launch preferences. They supply no actual operating record, receiving account, qualified appointment or approval of tax, refunds or withdrawal terms.

OD-10 continues to govern genuine closing boundaries. Seven explicitly configured full local days represent continuous operation. Local midnight alone does not end a session or its cleaning interval in that configuration. Maintenance and inventory conflicts still deny availability. Scheduled availability does not establish staffed coverage, occupancy, cleaning completion or readiness.

Manual banking must verify actual receiving-bank credit independently of receipt upload, allocate only eligible verified funds and confirm only after reservation and payment guards pass. Staff manually check in and check out guests under approved identity and safety procedures. Timers do not establish vacancy, cleaning, or readiness. Emergency exit must remain independent of software and payment.

Gateway payments, smart locks, automatic PINs, device check-in, IoT automation, loyalty, referrals, advanced analytics and optional promotional integrations are deferred to PART 2. Preserve existing implementation and historical records. This product direction does not close any existing acceptance gate or change the current safety, specialist review or release evidence requirements. Reconcile hardware and admission evidence for the staffed operating model through formal governance before any live release.

<a id="synthetic-staff-admission-assessment"></a>
## Bounded synthetic staff admission assessment

OD-03 and OD-05 are approved for the read-only synthetic assessment only. Every attending guest must be at least 18 under this product policy. Eventual live admission requires accepted original physical documents. NIC and passport are proposed pending qualified review. Copies, screenshots, OCR, receipt upload and roster registration supply no original-document verification. Decisions bind a guest, current purchased booking revision, roster revision and policy version. Missing, unknown, stale, revoked and superseded outcomes do not authorize review. The read-only result grants no physical entry.

Ordinary staff views show the booking scope and time, confirmation state, counts and coarse status. Both the existing booking read grant and the dedicated same-venue synthetic admission-read grant are required, together with current membership. Protected evidence needs separate purpose and permission. Document images, full numbers, dates of birth and reviewer notes are outside the ordinary view. Keep attributable audit. Real identity processing, retention/deletion, live admission and qualified site-safety review remain open. The historical PIN dependency is retained for the deferred PART 2 route.

<a id="synthetic-session-lifecycle"></a>
## Bounded synthetic staff session lifecycle

Owner approval permits synthetic START after matching V44 check-in and current booking, roster, eligibility and venue authority. PostgreSQL time must be within the purchased [start,end) interval. CHECKOUT requires matching START, current booking and roster, and current venue authority. Late checkout records the actual database time without extending paid terms or allocating charges. The recorded timestamp is a staff assertion time. Physical occupancy remains UNKNOWN and readiness UNVERIFIED.

Dedicated synthetic session read, start and checkout permissions are venue scoped. Explicit cleaning handoff and recovery require current operations read, record and handoff retry authority. A checkout remains recorded when cleaning handoff fails. No new service identity or grant is provisioned. Real identity processing, admission, staffing and safety acceptance remain open.


<a id="day03-staff-managed-hardware-mapping"></a>
## Day 03 staffed hardware evidence mapping — Owner approved 2026-11-20

DAY03_STAFF_MANAGED_HARDWARE_MAPPING_V1 is explicitly approved by Hasitha Wijerathna in the Owner message “EXPLICIT OWNER APPROVAL — DAY 03 HARDWARE MAPPING”. Evidence is an attributable in-chat Owner decision; signature verification is not established. This model-level approval permits the exact seven documentation/governance paths and conditional governed delivery, not a site certification, staff appointment, specialist finding or live operation.

PART 1 uses configurable 24/7 schedules, manual bank deposit/transfer, staff-managed admission/check-in/check-out and cleaning with independent cleaning review. Smart-lock automation, automated PIN provisioning and IoT-controlled admission are DEFERRED_PART_2. The historical automated hardware evidence remains preserved in the execution registry.

G-HARDWARE remains mandatory and blocked: exact real venue/room, qualified inspection of applicable installed equipment, controlled staff/manual entry and safe exit, emergency access, power/network/software outage procedures and independent emergency egress require actual scoped evidence. G-ADMISSION remains unchanged and blocked, including named staff, applicable original-document/privacy requirements, capacity, cleaning, vacancy/readiness observation and independent review. Current operations software cannot certify physical occupancy or readiness. OD-02 remains OPEN_DECISION; its existing physical evidence and unresolved actual-site accountability are retained. No evidence owner, competence, signature or appointment is inferred from this product decision.

All other decisions and real commercial/financial/privacy/legal/safety/release requirements remain unchanged. Form A remains OWNER_REPORTED_DEFER; Day 03 BLOCKED, Days 05/06 formal acceptance pending, G-ROOM-BLOCK NOT_SATISFIED; official PART 1 remains 4/7 (57.14%), production authorization NONE. [Execution record](PROGRESS.md#day03-staff-managed-hardware-mapping).


### Traffic-based hosting source decision — 2026-12-01
Owner approves serverless-first source preparation under exact75paths, preferring minimal idle compute. Cost targets are not spending authority, guaranteed bills, business acceptance or altered financial/venue safety rules. Existing commercial, privacy, Finance, Day03/05/06 and G-ROOM-BLOCK gates remain open; officialPART1 stays4/7 and productionNONE/NO-GO.

Serverless implementation boundary — 2026-12-01: source preparation reuses the completed customer/Finance/Booking/Staff/Cinema features. Delayed work cannot extend eligibility or convert uploaded receipts into funds. Production email,bank-source,Finance,privacy/commercial and physical acceptance remain pending. Event-driven transport is an unaccepted infrastructure candidate;its offline checks do not complete a customer feature or change official4/7 acceptance. Public operations and production authorization remain NONE.
