# CineNest User Guide — පරිශීලක මාර්ගෝපදේශය

Version: source `24b73caf16eebda1490d0f3552c268d15e024229`, 2026-10-22. [CI 39807842759 SUCCESS](https://github.com/Hasitha3513/Theater-Project/actions/runs/39807842759). [Feature catalogue](../product/FEATURE_CATALOG.md). මෙම guide එක software instructions පමණි; production හෝ formal acceptance නොවේ.

## භාවිතයට පෙර

මෙය **SYNTHETIC DEMONSTRATION ONLY** පරිසරය සඳහාය. Operator සකසා දුන් isolated test පරිසරයක්, test account/session හා අවශ්‍ය venue-scoped grants තිබිය යුතුය. සැබෑ NIC/passport, bank receipt, මුදල්, credentials හෝ device commands භාවිත නොකරන්න. Role headings රැකියා වගකීම් අනුව navigation පහසු කිරීමට පමණි; Administrator යන නමෙන් bypass නොලැබේ. මේ ලේඛනයෙන් account, grant, appointment හෝ bootstrap සාදන්නේ නැත.

## පොදු errors සහ ආරක්ෂාව

401 / Session expired: protected තොරතුරු තවදුරටත් විශ්වාස නොකර operator අනුමත login මගින් session නැවත තහවුරු කරන්න. 403: නිවැරදි venue සහ වෙනම permission අවශ්‍යයි; නැවත නැවත submit නොකරන්න. 404: reference සහ ownership තහවුරු කරන්න; වෙනත් customer reference සොයන්න එපා. 409 / Stale: context/revision නැවත load කර වෙනස්කම් කියවා explicit consent/action නැවත දෙන්න. 429/503/network error: success හෝ zero අනුමාන නොකරන්න; UI ලබාදෙන explicit retry පමණක් භාවිත කරන්න. Mutation outcome unknown නම් අලුත් command එකක් නොසාදා පවතින command recovery අනුගමනය කරන්න.

Keyboard සඳහා Tab / Shift+Tab, Enter සහ checkbox සඳහා Space භාවිත කරන්න. Focus සලකුණ බලන්න. Disabled controls permissions/eligibility ඉක්මවා භාවිත නොකරන්න. Screenshot සඳහා private evidence, PIN, token හෝ sensitive payment details ගන්න එපා. Calendar/quote/payment request එකක් physical entry හෝ booking confirmation නොවේ.

## Customer

### UG-001 — Check session

- **Purpose / අරමුණ:** Check session; [DOC-F001](../product/FEATURE_CATALOG.md#doc-f001) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Customer; permissions: `authenticated eligible account`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/account`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** `/account` විවෘත කරන්න. → `Check session` තෝරන්න. → ඉවත් වීමට `Log out of current session` තෝරන්න.
- **Expected result / ප්‍රතිඵලය:** සේවාදායකයෙන් ලැබුණු session තත්ත්වය පෙන්වයි.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** මෙම පිටුවෙන් production account එකක් හෝ staff අවසරයක් සාදන්නේ නැත.
- **Screenshot:** NOT_CAPTURED — මෙම workflow සඳහා portable screenshot නැත; design mockup එක implementation evidence නොවේ.
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/session-panel.tsx), [IdentityIntegrationTest](../../backend/src/test/java/com/cinenest/IdentityIntegrationTest.java). Documentation review is not a fresh browser execution.

### UG-002 — Explore rooms

- **Purpose / අරමුණ:** Explore rooms; [DOC-F002](../product/FEATURE_CATALOG.md#doc-f002) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Customer; permissions: `eligible customer; server discovery policy`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/rooms`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** `/rooms` විවෘත කරන්න. → `Venue`, `Name or code`, `Minimum capacity`, `Facility` පෙරහන් අවශ්‍ය නම් භාවිත කරන්න. → `Room details` තෝරන්න.
- **Expected result / ප්‍රතිඵලය:** තෝරාගත් කාමරයේ තොරතුරු පෙන්වයි.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** රූප illustrative විය හැක; කාමරය හිස් හෝ ආරක්ෂිත බව මෙයින් තහවුරු නොවේ.
- **Screenshot:** [Synthetic browser-test capture](../product/screenshots/catalog.png)
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/rooms.tsx), [RoomsIntegrationTest](../../backend/src/test/java/com/cinenest/RoomsIntegrationTest.java). Documentation review is not a fresh browser execution.

### UG-003 — Calendar selection

- **Purpose / අරමුණ:** Calendar selection; [DOC-F004](../product/FEATURE_CATALOG.md#doc-f004) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Customer; permissions: `eligible customer; room visibility`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/rooms/[roomId]`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** කාමර විස්තර පිටුවේ calendar පෝරමයේ දිනය, කාලය සහ අමුත්තන් ගණන පුරවන්න. → calendar කියවීම පැහැදිලිව ඉල්ලන්න. → ලබාගත හැකි ආරම්භයක් තෝරන්න.
- **Expected result / ප්‍රතිඵලය:** අදාළ venue timezone අනුව candidate වේලාව තෝරාගැනීමට ලැබේ.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** Calendar එක බැලීම හෝ වේලාවක් තේරීම hold එකක් සාදන්නේ නැත. UNKNOWN සහ PENDING_RECONCILIATION ලබාගත හැකි බවක් නොවේ.
- **Screenshot:** NOT_CAPTURED — මෙම workflow සඳහා portable screenshot නැත; design mockup එක implementation evidence නොවේ.
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/customer-calendar.tsx), [InventoryIntegrationTest](../../backend/src/test/java/com/cinenest/InventoryIntegrationTest.java). Documentation review is not a fresh browser execution.

### UG-004 — Create temporary hold

- **Purpose / අරමුණ:** Create temporary hold; [DOC-F005](../product/FEATURE_CATALOG.md#doc-f005) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Customer; permissions: `eligible customer; owned hold`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/rooms/[roomId]`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** `Customer start in venue local time`, `Customer duration (minutes)`, `Guests` පුරවන්න. → `Check inventory (no hold)` තෝරන්න. → අවසර ලැබුණොත් `Create temporary inventory hold` තෝරන්න. → `Refresh hold state` මගින් යාවත්කාලීන කරන්න.
- **Expected result / ප්‍රතිඵලය:** සේවාදායකයෙන් hold reference, state සහ expiry ලැබේ.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** කල් ඉකුත් වූ hold භාවිත නොකරන්න. Outcome unresolved නම් `Retry original command` භාවිත කරන්න; අලුත් command එකක් නොසාදන්න.
- **Screenshot:** NOT_CAPTURED — මෙම workflow සඳහා portable screenshot නැත; design mockup එක implementation evidence නොවේ.
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/inventory.tsx), [InventoryIntegrationTest](../../backend/src/test/java/com/cinenest/InventoryIntegrationTest.java). Documentation review is not a fresh browser execution.

### UG-005 — Review and accept quotation

- **Purpose / අරමුණ:** Review and accept quotation; [DOC-F006](../product/FEATURE_CATALOG.md#doc-f006) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Customer; permissions: `eligible customer; owned quote and hold`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/rooms/[roomId]`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** එම කාමරයේ supported package තෝරන්න. → quotation පෝරමය හා itemized ගණනය කියවන්න. → `Accept this revision` කොටසේ disclosures තුන කියවන්න. → `I reviewed this exact synthetic revision and all three disclosures` පැහැදිලිව තෝරා එම revision එක පිළිගන්න.
- **Expected result / ප්‍රතිඵලය:** එම revision සඳහා authoritative acceptance තත්ත්වය ලැබේ.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** මිල හෝ revision වෙනස් නම් නැවත කියවන්න; quote acceptance ගෙවීමක් හෝ booking confirmation එකක් නොවේ.
- **Screenshot:** NOT_CAPTURED — මෙම workflow සඳහා portable screenshot නැත; design mockup එක implementation evidence නොවේ.
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/quotes.tsx), [QuoteIntegrationTest](../../backend/src/test/java/com/cinenest/QuoteIntegrationTest.java). Documentation review is not a fresh browser execution.

### UG-006 — Synthetic verification

- **Purpose / අරමුණ:** Synthetic verification; [DOC-F007](../product/FEATURE_CATALOG.md#doc-f007) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Customer; permissions: `ownership; staff verification.review; separate verification.evidence.read`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/verification`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** Eligible quote එකෙන් `Continue to Verification` භාවිත කරන්න. → ආරක්ෂිත quotation summary කියවන්න. → operator ලබාදුන් `Operator-provided synthetic policy version` පමණක් ඇතුළත් කරන්න. → unchecked consent තෝරන්න. → `Start synthetic request` තෝරන්න. → UI ඉඩදෙන test evidence පමණක් පැහැදිලි ක්‍රියාවකින් යවන්න.
- **Expected result / ප්‍රතිඵලය:** PENDING හෝ reviewer ලබාදුන් authoritative තත්ත්වය පෙන්වයි.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** සැබෑ NIC/passport භාවිත නොකරන්න. Quote/policy වෙනස් වුවහොත් නැවත consent අවශ්‍යයි; rejected තත්ත්වය approval නොවේ.
- **Screenshot:** NOT_CAPTURED — මෙම workflow සඳහා portable screenshot නැත; design mockup එක implementation evidence නොවේ.
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/verification.tsx), [VerificationIntegrationTest](../../backend/src/test/java/com/cinenest/VerificationIntegrationTest.java). Documentation review is not a fresh browser execution.

### UG-007 — Bank request and receipt

- **Purpose / අරමුණ:** Bank request and receipt; [DOC-F008](../product/FEATURE_CATALOG.md#doc-f008) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Customer; permissions: `authenticated owner; protected readiness`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/bank`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** Verification හි server-approved continuation භාවිත කරන්න. → `/bank` හි loaded quotation/readiness කියවන්න. → අවසර ඇති විට පමණක් request creation පැහැදිලිව ඉල්ලන්න. → තම request context තුළ claim සහ synthetic receipt පෝරමයේ අනිවාර්ය fields පුරවා වෙන වෙනම submit කරන්න.
- **Expected result / ප්‍රතිඵලය:** තම request, claim generation සහ evidence state reload කර පෙන්වයි.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** සැබෑ මුදල් හෝ receipts නොයවන්න. Upload uncertain නම් READY ලෙස නොසලකන්න; UI දෙන recovery එකෙන් පමණක් ඉදිරියට යන්න.
- **Screenshot:** NOT_CAPTURED — මෙම workflow සඳහා portable screenshot නැත; design mockup එක implementation evidence නොවේ.
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/bank.tsx), [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java). Documentation review is not a fresh browser execution.

**Verified pending/recovery clarification—CN-R1-BOOKING-JOURNEY-E2E-001:** Create response timeout වුවහොත් payment/booking සාර්ථක බව හෝ අසාර්ථක බව අනුමාන නොකරන්න. UI පෙන්වන **Retry original bank request** ක්‍රියාව explicit ලෙස භාවිත කරන්න;existing implementation එක same command/payload යළි භාවිත කරයි. තම request reload කිරීමේදී OPEN/PENDING සහ UNFUNDED/NOT_CONFIRMED යනු verified funds හෝ confirmed booking නොවේ. අලුත් payment/hold එකක් ස්වයංක්‍රීයව නොයවන්න. Real-stack37PASS evidence සහ private local375/768/1280screenshots [PROGRESS](../PROGRESS.md#release1-booking-journey) හි සඳහන්ය;ඉහත historical source-inspection receipt සහ portable screenshot limitation retained. සැබෑ මුදල්/IDs/door operations සඳහා අවසරයක් නැත.

**Recovery—CN-R1-CUSTOMER-BOOKING-RECOVERY-001:** Refresh/revisit පසු **My bookings → Refresh booking history → View Bank Request** භාවිත කරන්න. Pending request එක purchased booking එකක් නොවේ. Unknown result සඳහා existing original-command retry හෝ owned history පරීක්ෂා කරන්න;අලුත් payment/hold එකක් නොයවන්න. Session unavailable නම් නැවත sign in කර history explicit ලෙස refresh කරන්න. [Real-stack evidence](../PROGRESS.md#release1-customer-recovery).

### UG-008 — Booking history and details

- **Purpose / අරමුණ:** Booking history and details; [DOC-F009](../product/FEATURE_CATALOG.md#doc-f009) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Customer; permissions: `authenticated owner`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/bookings`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** `/bookings` විවෘත කරන්න. → server ලැයිස්තුවෙන් නිවැරදි booking තෝරන්න. → detail reload කළ පසු purchased room/package/session සහ status කියවන්න.
- **Expected result / ප්‍රතිඵලය:** තම booking එකේ authoritative purchased summary පෙන්වයි.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** SIMULATED_CONFIRMED පමණක් synthetic confirmation; claim, partial allocation හෝ unknown outcome confirmation නොවේ.
- **Screenshot:** NOT_CAPTURED — මෙම workflow සඳහා portable screenshot නැත; design mockup එක implementation evidence නොවේ.
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/customer-bookings.tsx), [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java). Documentation review is not a fresh browser execution.

### UG-009 — Guest roster

- **Purpose / අරමුණ:** Guest roster; [DOC-F010](../product/FEATURE_CATALOG.md#doc-f010) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Customer; permissions: `ownership; staff guest.synthetic.read independently`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/bookings/[id]`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** තම `/bookings/[id]` විවෘත කරන්න. → roster හි purchased limit කියවන්න. → enabled synthetic guest form හි වලංගු test entry එකක් පුරවන්න. → එක් කිරීම පැහැදිලිව submit කර reload කරන්න.
- **Expected result / ප්‍රතිඵලය:** Capacity සහ duplicate checks අනුව server roster එක යාවත්කාලීන වේ.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** අමුත්තෙකුගේ නම ඇතුළත් කිරීම වයස හෝ admission තහවුරු නොකරයි; automatic guest addition නැත.
- **Screenshot:** NOT_CAPTURED — මෙම workflow සඳහා portable screenshot නැත; design mockup එක implementation evidence නොවේ.
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/guest-roster.tsx), [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java). Documentation review is not a fresh browser execution.

Current synthetic roster input: use only `SYNTHETIC-1` through `SYNTHETIC-999999` companion labels; never real guest names or identity documents. Use the existing explicit roster initialization/add actions; self-declaration is not age or admission evidence.

### UG-010 — Amendment review — PARTIAL

- **Purpose / අරමුණ:** Amendment review — PARTIAL; [DOC-F011](../product/FEATURE_CATALOG.md#doc-f011) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Customer; permissions: `owned booking; current server eligibility`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/bookings/[id]`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** තම booking detail හි server ලබාදුන් amendment actions පමණක් භාවිත කරන්න. → proposal සහ purchased terms අතර වෙනස කියවන්න. → server ඉඩ දෙන explicit acceptance තෝරා reload කරන්න.
- **Expected result / ප්‍රතිඵලය:** සාර්ථක නම් නව committed purchased revision පෙන්වයි.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** සියලු cancellation/extension ක්‍රියා මෙහි ඇතැයි නොසලකන්න; action නොපෙන්වයි නම් URL වෙනස් කර බලය ලබාගත නොහැක.
- **Screenshot:** NOT_CAPTURED — මෙම workflow සඳහා portable screenshot නැත; design mockup එක implementation evidence නොවේ.
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/booking-amendment.tsx), [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java). Documentation review is not a fresh browser execution.

### UG-011 — Notification inbox

- **Purpose / අරමුණ:** Notification inbox; [DOC-F024](../product/FEATURE_CATALOG.md#doc-f024) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Customer; permissions: `own notification.read; notification.admin.read and separate queue-command grants`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/notifications`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** `/notifications` විවෘත කරන්න. → තම පණිවිඩය තෝරා කියවන්න. → තිබෙන mark-read ක්‍රියාව පැහැදිලිව තෝරන්න.
- **Expected result / ප්‍රතිඵලය:** Inbox record හි read state පෙන්වයි.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** මෙය live SMS/email ලැබුණු බවට සාක්ෂියක් නොවේ.
- **Screenshot:** NOT_CAPTURED — මෙම workflow සඳහා portable screenshot නැත; design mockup එක implementation evidence නොවේ.
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/notifications.tsx), [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java). Documentation review is not a fresh browser execution.

## Reception / Front Desk Staff

### UG-012 — Staff booking lookup

- **Purpose / අරමුණ:** Staff booking lookup; [DOC-F014](../product/FEATURE_CATALOG.md#doc-f014) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Reception / Front Desk Staff; permissions: `booking.synthetic.read at exact venue`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/admin/bookings`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** `/admin/bookings` විවෘත කරන්න. → තම grant එකට අදාළ venue හා filters පුරවා කියවීම ඉල්ලන්න. → ලැයිස්තුවෙන් exact booking detail තෝරන්න.
- **Expected result / ප්‍රතිඵලය:** එම venue හි අවසර ලත් booking summary පෙන්වයි.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** Front Desk යන රැකියා නාමයෙන් permission නොලැබේ; booking.synthetic.read අවශ්‍යයි.
- **Screenshot:** NOT_CAPTURED — මෙම workflow සඳහා portable screenshot නැත; design mockup එක implementation evidence නොවේ.
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/staff-bookings.tsx), [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java). Documentation review is not a fresh browser execution.

### UG-013 — Staff guest inspection

- **Purpose / අරමුණ:** Staff guest inspection; [DOC-F010](../product/FEATURE_CATALOG.md#doc-f010) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Reception / Front Desk Staff; permissions: `booking.synthetic.read for staff detail; independent same-venue guest.synthetic.read for roster`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/admin/bookings/venues/[venueId]/[booking]`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** Staff booking detail තුළ guest roster section භාවිත කරන්න. → exact booking/venue තහවුරු කරන්න. → read action පැහැදිලිව ඉල්ලන්න.
- **Expected result / ප්‍රතිඵලය:** guest.synthetic.read තිබේ නම් synthetic roster පෙන්වයි.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** Booking-read පමණක් guest-read නොවේ; physical admission නොදෙන්න.
- **Screenshot:** NOT_CAPTURED — මෙම workflow සඳහා portable screenshot නැත; design mockup එක implementation evidence නොවේ.
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/staff-guest-roster.tsx), [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java). Documentation review is not a fresh browser execution.

Current route/permission/source guidance rechecked at `ebef814649893926f49023e51e27d7efbbc9af15` (CI39929478983 SUCCESS); this is source inspection, not a fresh browser test.

## Finance Staff

### UG-014 — Synthetic bank review — PARTIAL

- **Purpose / අරමුණ:** Synthetic bank review — PARTIAL; [DOC-F016](../product/FEATURE_CATALOG.md#doc-f016) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Finance Staff; permissions: `bank.claim.review; separate evidence/credit/allocate grants`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/admin/bank`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** `/admin/bank` හි තම venue queue load කරන්න. → exact request තෝරන්න. → claim/evidence review බලය තිබේ නම් පමණක් කියවන්න. → තමන්ට server ලබාදුන් explicit review action පමණක් භාවිත කරන්න.
- **Expected result / ප්‍රතිඵලය:** Review state සහ history reload වේ.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** Evidence review, independent credit verification සහ allocation වෙනම බලතලයි; මෙම මාර්ගෝපදේශය real banking ක්‍රියා සඳහා අවසරයක් නොවේ.
- **Screenshot:** NOT_CAPTURED — මෙම workflow සඳහා portable screenshot නැත; design mockup එක implementation evidence නොවේ.
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/bank.tsx), [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java). Documentation review is not a fresh browser execution.

### UG-015 — Refund review — PARTIAL

- **Purpose / අරමුණ:** Refund review — PARTIAL; [DOC-F017](../product/FEATURE_CATALOG.md#doc-f017) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Finance Staff; permissions: `refund.synthetic.read/review/approve/destination.verify/execute/reconcile separately`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/admin/refunds`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** `/admin/refunds` වෙත යන්න හෝ staff booking හි protected refund context විවෘත කරන්න. → exact obligation හා attempt state කියවන්න. → දැනට අවසර ඇති explicit action පමණක් තෝරන්න.
- **Expected result / ප්‍රතිඵලය:** Authoritative refund obligation/attempt තත්ත්වය පෙන්වයි.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** Approval සහ repayment වෙනස්ය; sensitive destination details නොබෙදාහරින්න. සැබෑ refund නොකරන්න.
- **Screenshot:** NOT_CAPTURED — මෙම workflow සඳහා portable screenshot නැත; design mockup එක implementation evidence නොවේ.
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/refunds.tsx), [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java). Documentation review is not a fresh browser execution.

### UG-016 — Read synthetic bank report

- **Purpose / අරමුණ:** Read synthetic bank report; [DOC-F018](../product/FEATURE_CATALOG.md#doc-f018) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Finance Staff; permissions: `report.bank.synthetic.read`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/admin/reports/bank`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** `/admin` හි `Synthetic Bank Summary` පෝරමයට venue, currency සහ venue-local date range ඇතුළත් කරන්න. → `Load Bank Summary` තෝරන්න. → Use `Reload Bank Summary` to retry. The browser focuses the first invalid field and waits for corrected filters before sending a request. → අවශ්‍ය නම් detailed report link භාවිත කරන්න.
- **Expected result / ප්‍රතිඵලය:** Server විසින් ලැබුණු synthetic credit/allocation/refund summary පෙන්වයි.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** report.bank.synthetic.read ස්වාධීනව අවශ්‍යයි; නොලැබුණු data සඳහා zero නොඅනුමාන කරන්න.
- **Screenshot:** [Synthetic browser-test capture](../product/screenshots/analytics.png)
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/bank-report.tsx), [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java). Documentation review is not a fresh browser execution.

## Venue Manager

### UG-017 — Booking statistics

- **Purpose / අරමුණ:** Booking statistics; [DOC-F019](../product/FEATURE_CATALOG.md#doc-f019) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Venue Manager; permissions: `report.booking.synthetic.read`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/admin`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** `/admin` හි `Synthetic Booking Confirmations` වෙත යන්න. → `Statistics venue reference`, optional room, `From date (inclusive)`, `To date (exclusive)` පුරවන්න. → `Load statistics` තෝරන්න.
- **Expected result / ප්‍රතිඵලය:** Total, daily confirmations, room distribution, timezone සහ observed time පෙන්වයි.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** දින 31 සීමාවයි; confirmed_at cohort එකයි. Popular session starts, revenue හෝ cancellation rate නොවේ.
- **Screenshot:** [Synthetic browser-test capture](../product/screenshots/analytics.png)
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/booking-confirmations.tsx), [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java). Documentation review is not a fresh browser execution.

### UG-018 — Package publication — PARTIAL

- **Purpose / අරමුණ:** Package publication — PARTIAL; [DOC-F026](../product/FEATURE_CATALOG.md#doc-f026) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Venue Manager; permissions: `package.read/edit/publish/deactivate separately`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/admin/settings/packages`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** `/admin/settings/packages` විවෘත කරන්න. → authorized venue/package තෝරන්න. → current revision සහ structured comparison කියවන්න. → backend දක්වන edit/preview/publication controls පමණක් පැහැදිලිව භාවිත කරන්න.
- **Expected result / ප්‍රතිඵලය:** සාර්ථක ක්‍රියාවෙන් නව draft/publication state සහ history පෙන්වයි.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** Editor වීම publisher වීම නොවේ; purchased terms නැවත ලියන්නේ නැත. UI confirmation සහ independent rules සුරකින්න.
- **Screenshot:** NOT_CAPTURED — මෙම workflow සඳහා portable screenshot නැත; design mockup එක implementation evidence නොවේ.
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/publications.tsx), [PublicationIntegrationTest](../../backend/src/test/java/com/cinenest/PublicationIntegrationTest.java). Documentation review is not a fresh browser execution.

## System Administrator

### UG-019 — Managed grant inspection

- **Purpose / අරමුණ:** Managed grant inspection; [DOC-F023](../product/FEATURE_CATALOG.md#doc-f023) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** System Administrator; permissions: `identity.grant.read at exact venue`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/admin/accounts`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** `/admin/accounts` හි `Managed Grant Inspection` වෙත යන්න. → `Venue reference`, `Account reference`, `Rows per page` පුරවන්න. → `Load managed grants` තෝරන්න. → server ඉඩ දෙන `Next page` පමණක් භාවිත කරන්න.
- **Expected result / ප්‍රතිඵලය:** booking/guest managed subset එක හා observation metadata පෙන්වයි.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** identity.grant.read අවශ්‍යයි. Actual assignments UNASSIGNED; bootstrap/delegation DISABLED. Grant assign/approve/revoke නැත.
- **Screenshot:** [Synthetic browser-test capture](../product/screenshots/grants.png)
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/managed-grant-inspection.tsx), [ManagedGrantReadIntegrationTest](../../backend/src/test/java/com/cinenest/ManagedGrantReadIntegrationTest.java). Documentation review is not a fresh browser execution.

## Operations / Maintenance Staff

### UG-020 — Turnover queue — PARTIAL

- **Purpose / අරමුණ:** Turnover queue — PARTIAL; [DOC-F020](../product/FEATURE_CATALOG.md#doc-f020) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Operations / Maintenance Staff; permissions: `operations.synthetic.read; assign/record/review independently`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/admin/operations`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** `/admin/operations` හි `Venue ID` පුරවා `Load queue` තෝරන්න. → current page filter හා `Previous` / `Next` භාවිත කරන්න. → case තෝරා server ඉඩ දෙන explicit synthetic record/review ක්‍රියා පමණක් භාවිත කරන්න.
- **Expected result / ප්‍රතිඵලය:** Recorded lifecycle, assignment හා exceptions පෙන්වයි.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** Case resolved වූවත් occupancy UNKNOWN, readiness UNVERIFIED; cleaning හෝ physical safety තහවුරු නොවේ.
- **Screenshot:** [Synthetic browser-test capture](../product/screenshots/operations.png)
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/operations.tsx), [BankIntegrationTest](../../backend/src/test/java/com/cinenest/BankIntegrationTest.java). Documentation review is not a fresh browser execution.

### UG-021 — Maintenance Impact Preview

- **Purpose / අරමුණ:** Maintenance Impact Preview; [DOC-F021](../product/FEATURE_CATALOG.md#doc-f021) යටතේ විස්තර කළ bounded software භාවිතය.
- **Who / කවුද:** Operations / Maintenance Staff; permissions: `inventory.read independently`. Exact server authorization අවශ්‍යයි.
- **Prerequisites / පෙර අවශ්‍යතා:** සුදුසු test session, නිවැරදි venue/owned context, operator-approved synthetic fixtures; ඉහත පොදු ආරක්ෂක සීමා අදාළයි.
- **Navigation:** `/admin/operations`. `[id]` ආදී placeholders වෙනුවට UI ලබාදෙන exact opaque reference භාවිත කරන්න.
- **Steps / පියවර:** `/admin/operations` හි `Maintenance Impact Preview` පෝරමය තෝරන්න. → `Venue reference`, `Room reference`, venue-local start/end පුරවන්න. → `Load Preview` තෝරන්න. → අසාර්ථක නම් context තහවුරු කර `Retry` තෝරන්න.
- **Expected result / ප්‍රතිඵලය:** Interval, server observation හා authoritative conflict/completeness පෙන්වයි.
- **Errors / දෝෂ:** ඉහත පොදු error ක්‍රමය අනුගමනය කරන්න; backend response නැතිනම් සාර්ථකයි කියා නොසලකන්න.
- **Security and limitations / සීමා:** inventory.read ස්වාධීනව අවශ්‍යයි. Empty conflicts closure/reopening/admission සඳහා අවසරයක් නොවේ.
- **Screenshot:** [Synthetic browser-test capture](../product/screenshots/operations.png)
- **Verification:** PARTIAL full workflow/operational qualification; source-inspected `24b73caf16eebda1490d0f3552c268d15e024229`; CI above. [Source](../../frontend/components/maintenance-impact.tsx), [InventoryIntegrationTest](../../backend/src/test/java/com/cinenest/InventoryIntegrationTest.java). Documentation review is not a fresh browser execution.

## අනෙකුත් සීමා සහ maintenance

Access සහ Lighting simulator තිර `/access`, `/admin/access`, `/admin/iot` වල තිබේ. ඒවා physical lock/light ක්‍රියාකරන බවට සාක්ෂි නොවේ; මෙහි live-operation steps සපයා නැත. Customer `/refunds` සහ staff venue/room configuration capabilities catalogue තුළ සටහන් වේ; සියලු command variants සඳහා සම්පූර්ණ training coverage මෙහි නොමැත. UI examples යනු training/product workflow නොවේ.

Loyalty/referral/promotion ක්‍රියා DEFERRED; PayHere DEFERRED/BLOCKED. Popular Time Slots හි fixed-hour synthetic report ඇත;configured business bands තවම outstanding. Production recovery, physical admission සහ real banking qualified නැත. D0–D6 NOT_HELD / NOT_ACCEPTED. මෙම guide එකෙන් roadmap හෝ requirement acceptance වෙනස් නොවේ.

UI workflow වෙනස් කරන අනාගත authorized task එකේ අදාළ UG section සහ catalogue evidence එකම commit තුළ යාවත්කාලීන කරන්න. Screenshot provenance [catalogue](../product/FEATURE_CATALOG.md#screenshot-provenance-and-coverage) තුළ ඇත; mockups සහ browser fixtures වෙන්කර හඳුන්වන්න. අලුත් feature අදහස් [FUTURE_FEATURES](../backlog/FUTURE_FEATURES.md) තුළ පමණක් සටහන් කරන්න; ක්‍රියාත්මක කිරීම සඳහා වෙනම අවසර අවශ්‍යයි.

<a id="ug-022"></a>
## Venue reporting staff

### UG-022 — Popular Reserved Session Start Times

- **Purpose / අරමුණ:** Synthetic reserved session ආරම්භක පැය බෙදාහැරීම කියවීම;[DOC-F027](../product/FEATURE_CATALOG.md#doc-f027).
- **Who / කවුද:** Current eligible venue member සහ එම venue සඳහා report.booking.synthetic.read අවසරය ඇති staff පමණි. Administrator නම හෝ bank/booking read අවසරය ප්‍රමාණවත් නොවේ.
- **Prerequisites / පෙර අවශ්‍යතා:** Operator-approved synthetic test environment සහ session;නිවැරදි venue reference;දින31ට නොවැඩි venue-local interval. මේ guide එක grant හෝ bootstrap නොසාදයි.
- **Navigation:** /admin → Popular Reserved Session Start Times.
- **Steps / පියවර:** 1. Popular slots venue reference ඇතුළත් කරන්න. 2. අවශ්‍ය නම් එම venue හි Popular slots room reference (optional) ඇතුළත් කරන්න. 3. Popular slots from date (inclusive) සහ Popular slots to date (exclusive) පුරවන්න;අවසන් දිනය ඇතුළත් නොවේ. 4. Load Report තෝරන්න. 5. Venue timezone,Observed at,Reporting interval සහ Total synthetic reservations තහවුරු කරන්න. 6. එක් පැයක bar එකේ දිග/පෙන්වන count කියවන්න;පහළ Equivalent hourly counts table හි එම නිවැරදි ගණනම ඇත. 7. Table එකේ **Synthetic reservations** තෝරා ගණන අනුව කුඩා අගයේ සිට විශාල අගයට sort කරන්න. නැවත තේරීමෙන් පිළිවෙළ මාරු වේ. සමාන ගණන් සහ chart එක local-hour පිළිවෙළේ පවතී. 8. අවශ්‍ය නම් Retry මගින් අලුතින් කියවන්න;Clear මගින් protected result ඉවත් කරන්න. අලුතින් load කරන table එක local-hour පිළිවෙළෙන් ආරම්භ වේ.
- **Expected result / ප්‍රතිඵලය:** Server එකෙන් ලැබුණු සම්පූර්ණ24 hourly buckets;complete empty interval නම් සියලු counts zero සහ empty message. Date/room වෙනස් කිරීමෙන් old result ඉවත් වෙයි;නැවත explicit Load Report අවශ්‍යයි.
- **Errors / දෝෂ:** Session expired නම් අනුමත login නැවත තහවුරු කරන්න. Access denied නම් exact venue permission සොයාබලන්න;වෙනත් venue grant එකක් එකතුකර බලය ලබාගත නොහැක. Dates/reference වැරදි නම් නිවැරදි කර Retry තෝරන්න. Retry focuses the first missing required field and waits for valid input before sending a request. Backend/audit unavailable නම් values නොපෙන්වයි;zero අනුමාන නොකරන්න.
- **Security and limitations / සීමා:** Synthetic reserved session starts only. Not actual attendance,occupancy,revenue or physical readiness. confirmed_at භාවිත නොකර latest purchased sessionStart ගනී. Venue timezone සහ committed amendments වෙනස් වුවහොත් පෙර දැකපු counts වෙනස් විය හැක. Fixed hourly bands පමණි;configured business bands/full requirement acceptance outstanding. No booking/financial/device mutation.
- **Screenshot:** [375px](../product/screenshots/popular-375.png),[768px](../product/screenshots/popular-768.png),[1280px](../product/screenshots/popular-1280.png) — actual intercepted synthetic browser captures;real-backend E2E හෝ production qualification නොවේ.
- **Verification:** PARTIAL full requirement;locally tested feature checkpoint based on338db745371a64c10845eee334d2d6a7104b1e6a. Publication commit=this record's Git history;new exact-source CI PENDING. [Source](../../frontend/components/popular-slots.tsx),[tests](../../frontend/tests/popular-slots.test.mjs),[actual evidence](../PROGRESS.md#popular-session-starts).

<a id="ug-023"></a>
## Customer and independently authorized staff

### UG-023 — Synthetic pre-start cancellation

- **Purpose / අරමුණ:** [DOC-F028](../product/FEATURE_CATALOG.md#doc-f028) හි bounded synthetic cancellation භාවිත කිරීම. මෙය සැබෑ commercial cancellation හෝ refund repayment එකක් නොවේ.
- **Who / කවුද:** Eligible booking owner හෝ එම venue හි current eligible staff member සහ independent booking.synthetic.cancel අවසරය. Staff detail කියවීමේ අවසරය cancellation බලය ලබා නොදෙයි. Grants/bootstrap UNASSIGNED/DISABLED ලෙසම පවතී.
- **Prerequisites / පෙර අවශ්‍යතා:** Session ආරම්භයට පෙර;කිසිදු credential එකක් පෙර issue නොවී තිබීම;pending amendment නොමැතිවීම;financial funding reconciled වීම. Revoked/expired credential එකක් තිබුණත් මෙම cancellation path ප්‍රතික්ෂේප වේ.
- **Navigation:** Customer /bookings → exact booking detail → Booking cancellation. Staff /admin/bookings → exact venue booking detail → Staff booking cancellation.
- **Steps / පියවර:** 1. Check Cancellation Eligibility තෝරන්න. 2. Server දක්වන reason සහ purchased context කියවන්න;permission/session error නම් ඉදිරියට නොයන්න. 3. Eligible නම් consequences කියවන්න:current inventory release සහ100% eligible principal එක financial review සඳහා reserve වීම. 4. Cancellation reason පුරවන්න;identity/bank/access secrets ඇතුළත් නොකරන්න. 5. මුලින් unchecked acknowledgement එක තෝරන්න. 6. Confirm synthetic cancellation පැහැදිලිව තෝරන්න. Command එක auto-submit නොවේ. 7. Backend committed SIMULATED_CANCELLED සහ separate refund-obligation summary තහවුරු කරන්න.
- **Expected result / ප්‍රතිඵලය:** RESERVED_REVIEW_REQUIRED යනු refund approval,ගෙවීම හෝsettlement නොවේ. Purchased history සහ original allocation රඳාපවතී. Physical readiness UNVERIFIED ය. Technical references පහළ Cancellation status references තුළ ඇත;private evidence/actor identities නොපෙන්වයි.
- **Errors / දෝෂ:** Session/permission/missing/conflict/service errors මත protected result ඉවත් වේ. Check Cancellation Eligibility මගින් authoritative status නැවත කියවන්න. Outcome uncertain නම් success හෝfailure අනුමාන නොකරන්න. Backend තවම eligible කියයි නම් Retry same cancellation command පමණක් explicit acknowledgement පසු භාවිත කළ හැක;original reason/key/versions වෙනස් නොවේ. Automatic duplicate submission නොවේ. Booking/venue/session/navigation වෙනස් වූ විට protected state clear වේ.
- **Security and limitations / සීමා:** Started,ever-issued,pending amendment හෝuncertain funding මෙම UI එකෙන් bypass කළ නොහැක. No real money,credential revocation,physical safety,emergency bypass හෝproduction authority. Existing full MVP obligations/acceptance unchanged.
- **Screenshot:** [Customer375](../product/screenshots/cancellation-after-customer-375.png),[768](../product/screenshots/cancellation-after-customer-768.png),[1280](../product/screenshots/cancellation-after-customer-1280.png);[Staff375](../product/screenshots/cancellation-after-staff-375.png),[768](../product/screenshots/cancellation-after-staff-768.png),[1280](../product/screenshots/cancellation-after-staff-1280.png) — intercepted synthetic presentation fixtures,not real-backend E2E evidence.
- **Verification:** [Source/tests/results](../PROGRESS.md#synthetic-cancellation-frontend);[real-backend journey disposition](../PROGRESS.md#cancellation-real-backend-journey);frontend local checkpoint based on4b3ac401f510e97b4a21821530938e48fa8f0a20;new exact-source CI PENDING. Full requirements NOT_ACCEPTED.

<a id="ug-024"></a>
Current cancellation guard clarification (CN-KNOWLEDGE-SYNC-001): an unresolved persisted ACTIVE extension reservation blocks cancellation. Resolve it only through the existing authorized lifecycle; elapsed time alone is not proof of committed release. Backend eligibility remains authoritative. No cancellation/refund action is automatic.

### UG-024 — Extension preview / අමතර කාලය සඳහා මිල පෙරදසුන

Open your existing customer booking detail and find **Explore extra cinema time** below the purchased snapshot. Review booking/package/session context, then explicitly select **Check Extension Options**. The server determines ownership, current eligibility and purchased duration increments. Enter a permitted **Additional duration (minutes)** and choose **Preview Additional Price**. No request is sent merely by opening the panel or changing duration.

The preview separates purchased price from additional LKR price. Proposed end is a labelled calculated display in the purchased timezone,not a backend-confirmed change. No total price or preview expiry is supplied. Competing blocking inventory is not checked by this preview;no extra time is guaranteed. **This is a price and availability preview only. Your booking has not been extended, and no payment has been requested.** පවතින booking එක වෙනස් නොවේ;ගෙවීමක් හෝ අමතර කාල වෙන්කිරීමක් සිදු නොවේ.

Only current eligible owners with pre-start,never-issued,revision1/lifecycle0 SIMULATED_CONFIRMED context may preview. Pending amendment/extension,changed room,started/cancelled/unsupported/unauthorized context is rejected. On a conflict reload the booking;on a service failure use Check Extension Options explicitly to retry;on expired session sign in and reload. Protected results clear on context/session/navigation changes. The preview itself reserves nothing;the separate temporary-reservation stage is described in UG-025. There is no funding,commit or PIN control. [Feature](../product/FEATURE_CATALOG.md#doc-f029),[evidence](../PROGRESS.md#extension-preview-frontend).

### UG-025 — Temporary extension reservation / තාවකාලික අමතර කාල වෙන්කිරීම

The customer workflow is available in existing booking details below **Explore extra cinema time**. After **Check Extension Options** and **Preview Additional Price**,choose **Review Extension Reservation**. This reads current room configuration,not a reservation guarantee. Review additional minutes/price/proposed end and the maximum ten-minute deadline clipped to original start. Explicitly tick the unchecked acknowledgement,then choose **Reserve Extension Time**. The server rechecks eligibility,price,configuration and additional inventory. The original purchased booking remains unchanged;ගෙවීමක් හෝ purchased extension එකක් නොවේ.

Use **Reload Extension Reservation** for authoritative state,expiry,revision and observation. Times are shown in the purchased venue timezone. To withdraw,tick the separate unchecked withdrawal acknowledgement and choose **Withdraw Extension Reservation**. Current status is reloaded;request transmission alone is not success. There are no staff reservation controls.

A created reservation protects additional blocking coverage for600 seconds at most,clipped to original start. Five new/rejected creation attempts per rolling60 seconds per eligible owner across all bookings/venues;verified identical committed command replay is free and never renews expiry. Reads and explicit withdrawal do not consume creation budget. Use a fresh status read for current validity:replayed command results describe their original observation time. EXPIRED/INVALIDATED/WITHDRAWN is not an extended booking;PENDING_RECONCILIATION remains unavailable until cleanup commits. Original purchase persists on withdrawal/expiry. Pending reservations temporarily prevent conflicting cancellation/rescheduling/credential issuance;use only the explicit recovery controls below. [Feature](../product/FEATURE_CATALOG.md#doc-f030),[actual evidence](../PROGRESS.md#extension-reservation).

Current status guidance: use the existing protected status read for an authoritative observation. ACTIVE may still be ineffective/PENDING_RECONCILIATION after expiry or configuration change. Customer reservation/reload/withdrawal controls now exist;there is no funding button or automatic mutation. This is not payment or purchased-extension approval.


UG-025 backend recovery clarification (CN-EXTENSION-RESERVATION-RECOVERY-READ-001): if a CREATE response was lost,the current eligible booking owner can resolve a previously committed CREATE command through the protected command-key recovery GET,then load the returned reservationId through the existing status GET. At that historical backend-only checkpoint,no customer recovery/reservation UI or proxy was implemented. Command keys do not grant authority;other accounts/bookings and WITHDRAW receipts are unavailable. Missing receipt means original outcome remains unknown;do not automatically create a replacement or infer failure. Recovered reference is not a paid/purchased extension. [Evidence](../PROGRESS.md#extension-reservation-recovery).


UG-025 current recovery (CN-EXTENSION-RESERVATION-FE-001):refresh or revisit in the same browser session restores only opaque account/booking-scoped references,then uses protected recovery/status reads. No price,evidence,token or consent is stored. An unknown/missing receipt stays unresolved;never create a replacement to resolve uncertainty. Reload explicitly. A lost withdrawal result reloads status and retains the original withdrawal command;retry requires a new explicit acknowledgement and uses that same command. Session/owner changes clear protected presentation. A different browser session without a saved reference cannot discover an existing active reservation by an unsupported list endpoint;server conflict is shown without inventing a reference. On403/404/409/429/503 follow the sanitized message and explicit reload;do not treat elapsed expiry or empty results as committed release,financial approval or physical readiness. [Evidence](../PROGRESS.md#extension-reservation-frontend).

UG-025 verified behavior (CN-E2E-EXTENSION-RESERVATION-001):the real synthetic application now verifies explicit preview,unchecked acknowledgement,temporary reservation,status refresh,recovery and withdrawal. After an uncertain creation response,use Reload Extension Reservation and keep the original browser-session reference. A missing receipt remains unknown;no replacement is sent automatically. Server expiry may require reconciliation before inventory is released;neither expiry nor temporary ACTIVE coverage changes your purchased session or PIN. Synthetic banking,physical readiness and funding restrictions remain. [Evidence](../PROGRESS.md#extension-reservation-e2e).

### UG-026 — Staging bank instruction inspection / ගෙවිය නොහැකි පෙරදසුන

Compatibility note: operator-controlled synthetic configuration may now combine local manual authentication with the approved staging instruction boundary. Existing login,venue permissions and explicit inspection steps remain required; this guide grants no configuration,role or runtime authority. A full manual banking/credit/confirmation journey is not qualified by this offline change. [Evidence](../PROGRESS.md#payments-profile-compatibility).

Existing Admin Bank workspace එකේ Staging Bank Instructions panel භාවිත කරන්න.1.Exact venue reference දෙන්න.2.Instruction revision හෝ bank request lookup තෝරන්න.3.Exact target UUID දෙන්න.4.Load Instructions explicitව තෝරන්න. Version,effective interval,observation time සහ staging approval metadata පමණක් පෙන්වයි. NO REAL RECEIVING ACCOUNT / DO NOT TRANSFER MONEY යනු සැබෑ ගෙවීම් උපදෙස් නොවේ. Fixture approval actual bank ownership verification නොවේ.

403 නම් exact-venue bank.instructions.read සහ current membership අවශ්‍යයි;request lookup සඳහා existing bank review/evidence permissions සහ no-own-review restriction ද පවතී.401නම් sign in කර නැවත load කරන්න.409නම් legacy request එකට binding නැහැ;නව version එකක් අනුමාන නොකරන්න.503නම් private data නොපෙන්වයි;Retry Instructions explicitව භාවිත කරන්න. Context/session/navigation වෙනස්වීමෙන් protected result clear වෙයි;stale response restore නොවේ. Clear Instructions data ඉවත් කරයි. No automatic writes,no grants/account activation,real payment,receipt upload,allocation,booking/PIN confirmation. Default-disabled staging feature එකට permissions මෙම guide එකෙන් ලබා නොදෙයි. [Evidence](../PROGRESS.md#staging-bank-instructions).

UG-026 verification update: explicit instruction load/reload,refresh/revisit,venue/session clearing and synthetic warnings tested through actual Next/Boot/PostgreSQL. This changes evidence only,not user actions or production availability. [Evidence](../PROGRESS.md#bank-instructions-real-stack-e2e).


## Local receipt qualification (developers only)
Customer/staff banking workflows are unchanged;do not upload real receipts. Authorized developers may run `DOCKER_HOST=unix:///var/run/docker.sock JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64 python3 -B scripts/verify-local-receipts.py --execute` after reviewing the pinned Compose file and cached images. The opt-in run creates a unique project,downloads official signatures through a separate updater,executes actual container tests,and deletes its owned volumes/containers/networks. It never calls AWS. Evidence and failed logs remain in ignored `.cache/local-receipts/`;success is recorded only after cleanup verification. [Scope and restrictions](../PROGRESS.md#local-receipt-qualification).


## Local integrated receipt verification (developers only)
Run `DOCKER_HOST=unix:///var/run/docker.sock JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64 python3 -B scripts/verify-local-receipts.py --integration --execute` only for isolated synthetic tests. The launcher supplies temporary secrets,an outside-repository journal and private socket,uses actual authenticated APIs,and repeats protected reads in a fresh application JVM before cleanup. Application code never receives Docker access. Financial/access/device features are disabled in the fixture. Existing default customer/staff workflows and synthetic warnings are unchanged;never upload real receipts. [Scope,rollback and evidence](../PROGRESS.md#local-receipt-integration). Disable new local submissions before changing mode;retain journal,key and matching objects for controlled reconciliation. Never silently fall back to another store for a missing/corrupt binding.


## Receipt admission qualification — developer boundary
Customer/staff upload steps do not change. Never upload real receipts. New validation utilities have no customer wiring and the admission policy always denies. The existing local integration command additionally selects candidate image/storage/scanner tests;it verifies actual signature age before running and never bypasses stale metadata. Final controlled qualification with official28165 signatures passes;this does not qualify production receipt processing. [Actual status](../PROGRESS.md#receipt-admission-qualification).


<a id="local-customer-admin-preview"></a>
## Local Customer Website and Admin inspection
Current owner-requested local preview is http://127.0.0.1:3000 for Customer and http://127.0.0.1:3000/admin for Admin;it uses the existing Run.sh all launcher and a separate owned local database. The launcher still requires explicitly supplied local database/toolchain configuration;no credentials are stored in Git. This preview session is not a production service or a deployment promise.
Use Explore Cinema Rooms to open /rooms. The fresh preview has no configured rooms:No matching rooms is an authoritative empty catalog,not a room-ready statement. The three homepage booking/package links intentionally begin at room selection. A full booking cannot be demonstrated from an empty catalog without separately admitted fixtures/configuration and an eligible account.
/account is Current account session,not a sign-up or editable profile. There is no qualified manual/Google/Facebook customer-login flow in this preview. Opening /admin exposes the shell/navigation only;Room configuration and Package drafts still require current server-side venue permissions. Do not interpret visible links,form fields or HTTP200HTML as permission or a successful data mutation. No account/grant was provisioned for this inspection.
Current requested follow-ups:bounded customer authentication,own-profile management,provider qualification and non-financial homepage content. They remain separately gated;email-based auto-linking,financial promotions and real receipt asset reuse are not permitted by this guide. Screenshots/evidence and exact limits:[current preview](../PROGRESS.md#customer-website-preview).


<a id="local-customer-auth"></a>
## Local synthetic account registration/login — CN-R1-CUSTOMER-AUTH-001
මෙය local Ubuntu test workflow එකක් පමණයි. Real customers,real email,Google/Facebook,password recovery සහ production admission unavailable.
1. Existing isolated PostgreSQL සහ qualified Java25/Node24 toolchains භාවිත කරන්න. Operator:SPRING_PROFILES_ACTIVE=local-synthetic,CINENEST_LOCAL_CUSTOMER_AUTH=true,CINENEST_LOCAL_SESSION_SECONDS=1800 වැනි explicit positive local value සහ CINENEST_LOCAL_TEST_OUTBOX absolute private directory configure කර qualified packaged backend JAR එක --spring.profiles.active=local-synthetic සමඟ run කරන්න. Frontend සඳහා existing Run-frontend.sh සහ exact loopback CINENEST_AUTH_ORIGIN භාවිත කරන්න. Existing launcher SPRING_* override restrictions නොවෙනස්ය;SPRING_PROFILES_ACTIVE launcher වෙත export නොකරන්න. Outbox0700/files0600;shared/public directory භාවිත නොකරන්න. Default profile manual auth enable නොකරයි.
2. /register වෙත ගොස් unique example.test email සහ15–128character password ලබාදී Create test account තෝරන්න. Pending message එක account existence හෙළි නොකරයි;real email යවන්නේ නැහැ. Duplicate registration existing password/account replace හෝ expired token renew නොකරයි.
3. Authorized local test operator පමණක් private outbox message එකෙන් token ලබාදෙයි. Verification field එකට paste කර Verify test email තෝරන්න. Tokens URLs,logs,Git,screenshots හෝ public channels වෙත යවන්න එපා. Used/expired token denied;recovery/resend මෙම slice එකේ නැහැ. Test verification commercial/identity/age approval නොවේ.
4. /login වෙත ගොස් same credentials භාවිත කරන්න. Successful server response පසු /account → Check session. Refresh/revisit පසු නැවත authoritative server check කරන්න. Log out of current session මඟින් එම JDBC session එක revoke කරයි;other sessions ගැන claim නොකරයි.
5. Invalid credentials/unverified/ineligible account සඳහා generic denial ලැබේ.429දී configured local test window අවසන් වනතුරු රැඳී සිටින්න.503/unknown resultදී success assume නොකර Account check කරන්න. Registration retry duplicate account නොසාදයි. Password/token form values navigationදී clear වන අතර browser storage භාවිත නොකරයි.
Google/Facebook buttons unavailable ලෙස disabled. No real mail/financial/hardware acceptance. [Evidence](../PROGRESS.md#local-customer-auth),[technical configuration](../ARCHITECTURE.md#local-customer-auth).


<a id="google-sso-s1"></a>
## Google SSO S1 qualification — real Google login නොවේ
Default /login සහ /register pages manual authentication preserve කරන අතර Google unavailable ලෙස දිස්වේ. Isolated authorized contract test එකේ Google warning එක simulated provider බව පැහැදිලිව පෙන්වයි. Continue with Google — synthetic qualification native button එක keyboard/mouse මඟින් local fixture authorize/code/callback flow ආරම්භ කරයි. Successful trusted subject එක same CineNest UUID සමඟ /account වෙත පැමිණේ;Check session authoritative server state පෙන්වයි. Cancelled/rejected/unavailable callback එක fixed error notice එකක් පමණක් පෙන්වයි;private provider errors හෝ tokens නොපෙන්වයි. Existing logout/CSRF ක්‍රියාත්මකයි.
Real Google credentials,account linking හෝ customer admission මෙයින් ලැබෙන්නේ නැහැ. Unknown subject එක signed/verified email තිබුණත් deny වේ. Manual password සහ existing history වෙනස් නොවේ. Missing/unverified email කියන්නේ already-associated subject එකකට email-based admission ලබාදීමක් නොවේ. Facebook සහ runtime linking/unlinking unavailable.
Reproduce only with existing qualified toolchains:frontend production build පසු JAVA_HOME=qualifiedJava25,DOCKER_HOST=unix:///var/run/docker.sock,CINENEST_GOOGLE_E2E=true,CINENEST_MANUAL_E2E=true,PLAYWRIGHT_MODULE_PATH=qualifiedPlaywright සහ python3 scripts/verify-foundation.py. Harness owns isolated PostgreSQL and simulated issuer;never supply real customer data/secrets. Do not configure live mode from this S1 authority. [Technical limits](../ARCHITECTURE.md#google-sso-s1),[actual evidence](../PROGRESS.md#google-sso-s1).


<a id="google-sso-s2a"></a>
### Google S2-A — configured but disabled
Google adapter configured;live execution remains disabled යන notice එක provider qualification PASS බව නොකියයි. Google button disabled තබන අතර manual test email/password login තවම භාවිත කළ හැක. Facebook තවම unavailable. S2-A තුළ real Google credentials ලබාගෙන හෝ account login එකක් කර නැහැ;Google button බලෙන් enable කිරීම හෝ flags වෙනස් කිරීම owner approval නොවේ.
Operator requirements:[exact backend/private-secret/frontend configuration](../ARCHITECTURE.md#google-sso-s2a). Fixed local callback http://127.0.0.1:42137/api/auth/google/callback offline-registration real-stack harness එකෙන් පරීක්ෂා කළා;test server පසුව නවත්වන නිසා running preview එකක් හෝ Cloud Console registration එකක් ලෙස නොසලකන්න. Real Web client/secret private backend file එකක තබා separate S2-B authorization ලැබෙන තුරු execution gates false තබන්න. Secret,ID/access token හෝ ClientRegistration object logs/screenshots/Git වලට ඇතුළත් නොකරන්න. [Evidence and limits](../PROGRESS.md#google-sso-s2a).


<a id="facebook-sso-s1"></a>
### Facebook S1 local fixture qualification

Default /login හි Facebook Login unavailable disabled වේ. Authorized isolated fixture configured නම් පමණක් Continue with Facebook — synthetic qualification දිස්වේ. මෙය real Facebook Login නොවේ. Existing eligible pre-associated test identity එක පමණක් /account වෙත යයි;unknown/suspended identity deny වේ. Account linking,new registration හෝ email matching සිදු නොවේ. Keyboard මඟින් button activate කළ හැක;failure එක sanitized alert එකක දැක්වේ. Existing Check session සහ Log out controls භාවිත කරන්න;manual/Google flows තවම පවතී. Real Meta credentials හෝ customer identifiers මේ fixture එකට දෙන්න එපා. [Exact configuration](../ARCHITECTURE.md#facebook-sso-s1),[verification](../PROGRESS.md#facebook-sso-s1).


<a id="facebook-sso-s2a"></a>
### Facebook S2-A configured boundary

Facebook adapter configured; live execution remains disabled notice එක actual Facebook Login PASS බවක් නොවේ. Disabled button බලෙන් enable කිරීම owner authority නොවේ. Manual සහ separately configured Google login තවම පවතී. Callback origin independently qualified වී නැති බැවින් real Meta login නොකරන්න. [Exact private configuration](../ARCHITECTURE.md#facebook-sso-s2a);secrets,tokens,provider identifiers හෝ cookies chat/screenshots/Git වෙත නොදෙන්න. S1 synthetic mode භාවිත කළ විට එහි synthetic-only label රැකේ.


### Local HTTPS qualification operator workflow
This is a local synthetic/test operator workflow,not customer onboarding. Prepare a browser-trusted localhost certificate with approved Ubuntu mkcert/NSS tooling outside Git. Keep the private directory0700/key0600;never send keys,secrets or tokens to chat. Start the existing isolated PostgreSQL/Spring environment and the production Next build bound127.0.0.1:42137 using existing authentication configuration. Then run `CINENEST_LOCAL_HTTPS=true bash Run-https.sh` with qualified Node on PATH. The default certificate paths are `$XDG_CONFIG_HOME/cinenest/local-https/localhost.pem` and `localhost-key.pem` (fallback `~/.config`);explicit CINENEST_LOCAL_HTTPS_CERT/KEY may select approved private files. Open https://localhost:4443 only after trust verification;never click through a certificate warning.
Keep Google/Facebook backend and frontend live-execution flagsfalse. Use synthetic provider fixtures for compatibility tests;do not alter Google/Meta Console configuration. The candidate Facebook callback is https://localhost:4443/api/auth/facebook/callback,NOT provider-qualified or registered by this task. Stop ingress to roll back;existing HTTP qualification remains independent. [Security/configuration](../ARCHITECTURE.md#local-https-ingress),[verification status](../PROGRESS.md#local-https-ingress).


### Local synthetic profile viewing and editing

With the isolated profile feature enabled, sign in using the existing test authentication workflow and open `/account`. My profile loads your own details. Choose Edit profile, enter a full name and optional phone, then Save profile or Cancel profile edit. Phone is unverified. Verified email, customer ID, account eligibility and linked login methods cannot be edited here.

If another session changed the profile, use Reload profile before editing again. If a save result is uncertain, reload first; do not assume it failed. Logout clears protected profile/history. Existing booking history remains subject to its own authorization and backend availability. Production processing is not enabled. [Current evidence and limitations](../PROGRESS.md#local-customer-profile).


<a id="admin-advertising-s1"></a>

### Local synthetic venue advertising

This is an authorized local qualification workflow, not production content administration. The backend requires `local-synthetic` and explicit `cinenest.advertising.enabled=true`; the property defaults false and startup rejects enabling it outside that profile. Keep normal Google/Facebook live-execution gates false. Use only disposable content-only fixtures with exact-venue read/edit/publish authority; no production assignments. Build frontend using the existing qualified Node/npm commands. The existing foundation runner can reproduce the isolated journey with `CINENEST_ADVERTISING_E2E=true`, the already installed qualified `PLAYWRIGHT_MODULE_PATH`, Java25 and Docker; it owns/cleans its database, and the browser harness owns/stops Next/Chromium. It does not download browsers or contact providers.

Open Admin → Venue advertising (`/admin/advertising`) in the approved local stack. Choose a venue and Load banners. New draft opens the form. Enter title/description/image description, select an approved concept illustration, give explicit-offset ISO start/end instants and order, then Save draft. Venue timezone is shown; start is inclusive/end exclusive. Saving an edit leaves the live snapshot unchanged. Preview saved revision shows the exact saved content; publish with a different, currently authorized publisher. Author self-publication is denied. Unpublish removes current homepage visibility and retains immutable history. Revision history shows prior content. Reload and compare after a conflict; do not assume an uncertain command failed or create a new command blindly. Existing stable command replay protects retries; lost protected authority clears the view.

Homepage shows only published snapshots admitted by server time and complete enabled-venue state. Allow up to the documented15-second connected-client refresh interval for removal; disconnected instant removal is not promised. AI-generated concepts are not venue photographs. No arbitrary uploads/external links, discounts, price changes or customer notifications are available. Disabled/unconfigured or unauthorized operations are unavailable; menu visibility grants no permission. [Policy/rollback](../ARCHITECTURE.md#admin-advertising-s1), [actual results](../PROGRESS.md#admin-advertising-s1).


Owner walkthrough confirmed this sequence on2026-10-29 using separate author read/edit and publisher read/publish accounts. Log out between roles; after publishing compare the homepage, then unpublish, allow the bounded refresh interval, inspect Revision history and log out. Temporary UAT services are now stopped; the disposable synthetic database/evidence are retained privately. Published-state screenshots are automated read-only captures of owner-created state, separate from owner confirmation. Restart requires an approved isolated environment, not production grants. [Owner UAT evidence](../PROGRESS.md#admin-advertising-s1).


### Local synthetic room-unavailability block

In the separately configured isolated test environment, sign in through existing manual login and open /admin/room-blocking. Select Find venues by name and choose the intended venue. Select Find rooms and choose the intended room. If approved selector data is unavailable, use the exact venue and room reference fallback. Select Load room blocks to load current room context; read and create authority are independent. Choose a start date/time and an increasing end date/time in the displayed venue timezone. Review the local-time preview before selecting Create room block; only server confirmation means saved. Reload the list and select Inspect block to review local dates, block ID, revision and expandable exact original timestamps. Review current availability separately; it reserves nothing. Resolve field errors before submitting. Sign in again on session expiry; access denial requires authorized scope, stale configuration requires a fresh context, and a conflict does not cancel another booking. Pagination is explicit.

A conflicting hold/confirmed session/maintenance interval is rejected; the tool does not cancel or move it. A stale configuration needs a fresh context load. An unknown response retains the exact original command for explicit retry; do not create a substitute command blindly. Disabled/unavailable/denied states do not imply success. Customer calendar marks overlapping maintenance coverage unavailable; a calendar observation still reserves nothing. No unblock/reopen action or physical-safety certification exists. Log out after inspection. [Current software evidence](../PROGRESS.md#room-blocking-local-implementation); no production use or genuine owner UAT is claimed here.

### Room-to-lock assignment availability

The qualification-only room-to-lock assignment backend passed isolated PostgreSQL integration checks. It remains disabled by default. Hardware Management M1 adds a separately authorized synthetic qualification interface at /admin/hardware; published backend availability does not enable it or provision permissions automatically. Registration/assignment does not certify installation or enable customer access; do not treat either as physical lock readiness. [Current scope and status](../PROGRESS.md#room-lock-assignment-v33).

<a id="plug-play-lock-p1"></a>
### Smart Lock Plug & Play P1 availability

P1 supplies offline software contracts only. The separate M1 Admin screen consumes existing registry/assignment APIs, not runtime P1 adapters; no device-discovery/onboarding action or usable provider connection is enabled. Do not treat registered metadata,room assignment or a compatible declaration as qualified physical access. PIN provisioning/revocation remain disabled and customer access stays false. Actual model selection/vendor integration and installed-door safety qualification are deferred gates. [Execution and limits](../PROGRESS.md#plug-play-lock-p1).


## Independent staging bank instruction publication — source preparation

Backend-only preparation CN-R1-BANK-INSTRUCTION-PUBLICATION-001 is not an available production/operator workflow. No new UI or running URL is supplied. After separately approved persistence, runtime and grants, an eligible exact-venue proposer would submit the fixed non-payable snapshot; a different authorized publisher would review and publish that exact revision. Self-review/publication and stale revisions are denied. No bank details or customer receipts may be submitted. Current feature remains disabled and schema-blocked; [verified limits](../PROGRESS.md#bank-instruction-publication-preparation).

V34 migration source has separate Owner schema approval and is prepared only. It has not been applied; do not attempt this workflow as a running feature. Runtime qualification and publication remain gated.

Isolated V34 PostgreSQL qualification has passed. This does not make the backend feature publicly available: no operator runtime, UI, production grants or real-account workflow was activated. Publication/reconciliation remains gated; existing safety instructions unchanged.


## Local credential recovery — තවම භාවිත කළ නොහැක

CN-C02 recovery source එක offline contract/tests පමණයි. Password reset button,endpoint,token issuance හෝ executable recovery workflow එකක් නැහැ. Existing password එක වෙනස් වී නැහැ;නව grants ලබාදී නැහැ. Private credential file එක නැති නම් direct hash rewrite,trigger disabling හෝ account recreation නොකරන්න. Separate DDL,persistence සහ session-epoch integration approval/qualification අවශ්‍යයි. මේ contract එක Day6 Owner UAT acceptance හෝ production recovery approval නොවේ. [සත්‍ය evidence සහ limits](../PROGRESS.md#local-credential-recovery-contract).


## CN-C02 synthetic recovery and session restrictions

No recovery activation is supplied by this publication. Operators must not attempt recovery against preserved or production accounts without separate environment, account, actor, venue and runtime authority. The backend recovery command is default-disabled; no public password-reset workflow is introduced. Where separately authorized, capability issuance/consumption uses the existing Identity contract, one-time expiry and expected revisions with mandatory audit. Never place passwords, capability secrets or session tokens in tickets or logs.

After an authorized credential change, older manual/OIDC sessions are invalid and the account must authenticate again. Latest committed credential versions take precedence; an old password cannot be used as fallback. A401 means authentication/session renewal is required; a valid-session403 requires reviewing scoped permissions/venue rather than repeated login. Epoch-less sessions created before integration also require reauthentication. No production receipt/banking/physical-access policy is changed. [Technical restrictions](../ARCHITECTURE.md#cn-c02-qualified-identity-integration--publication-boundary).


<a id="hardware-management-m1"></a>
### Hardware Management M1 — synthetic-only workflow

Use only a separately authorized isolated synthetic runtime and legitimate session. Open Administration → Hardware Management (/admin/hardware); the existing Lighting Simulator remains /admin/iot. Choose Smart Door Locks and enter the exact venue reference supplied by authorized administration. Other categories are explicitly unsupported. Select Load device registry; inspect a device, Load revision history and View revision to see declared metadata and immutable history. Firmware may remain UNKNOWN; a declaration never proves support.

Synthetic Smart Lock Registration accepts only the existing approved versioned synthetic reference ID/version plus declared manufacturer/model, optional SKU/hardware/firmware and allowed declarations. Do not enter real provider credentials or secrets. Register synthetic device requires independent registration permission and CSRF. Server confirmation or an explicitly labelled original replay is the only saved result; there is no activation. For an uncertain outcome inspect authoritative state, then retry unchanged commands only; Start new registration command is an explicit reset, never an automatic retry.

For a room binding, inspect the current device, enter the exact room reference and Load room assignments. The returned room configuration and device metadata revision bind the new qualification assignment. Select Create qualification assignment only with separately authorized exact-venue permissions; stale/conflict/denial responses require fresh authoritative context. Reload/inspect the assignment; a registry device alone does not prove room binding or absence of an assignment elsewhere. Existing assignments cannot be replaced or released by M1.

All assignments remain UNQUALIFIED and customer access disabled. Connection tests, compatibility verification and activation controls are disabled. No provider discovery, monitoring, PIN generation, lock command or physical safety qualification exists. Log out when finished; scope/session changes clear protected state. [Technical evidence and limits](../PROGRESS.md#hardware-management-m1-publication).

<a id="day05-commercial-policy-drafts"></a>
## Day05 commercial policy drafts — bounded synthetic implementation

In an explicitly authorized synthetic environment, log in legitimately, open Administration → Settings → Commercial Policies, select an authorized venue, then Load policy drafts. Choose New draft, enter supported structured fields and an attributable reason; unresolved values are not approvals. Save draft; reload to inspect the server revision and immutable history. Submit a complete revision for review, then an independently authorized synthetic domain reviewer may record a revision/hash-bound outcome with evidence reference. Authors cannot approve their own policy. A reference string alone grants no authority. On conflict reload and compare; after session expiry log in again. For an uncertain write inspect saved history before another command. Reviewed draft remains inactive; no Publish/Activate action exists. Synthetic reviewer outcomes are test evidence, not genuine Finance/Legal/Operations approval.

[Technical evidence](../PROGRESS.md#day05-commercial-policy-drafts).

<a id="commercial-preview-room-qa"></a>
## Synthetic commercial preview and Room Blocking QA — 2026-11-06

In a separately authorized synthetic environment, log in legitimately, choose an authorized room and explicitly create an inventory hold using the existing workflow. Load applicable synthetic package choices, select the published package, intended method and approved compatible add-ons, then choose Preview commercial policy readiness (read-only). Review known components, exact policy revision/hash and unresolved blockers. This action creates no hold/quotation/booking/payment and displays no payable total. Changing any selection clears the old preview; request a fresh observation. Existing synthetic quotation controls remain distinct, and their disclosures do not authorize commercial use. A missing/ambiguous/stale policy is not approval. Keyboard users can Tab and Shift+Tab through package, method, add-on and preview controls. Error/denied/expired states require the stated corrective action; uncertain writes are never automatically retried. Day06 Owner acceptance and independent human review remain pending.

[Technical evidence](../PROGRESS.md#commercial-preview-room-qa).

<a id="day06-room-blocking-ux-recovery"></a>

## Day 06 Room Blocking room identification

For synthetic Room Blocking, enter the approved venue and room references and load room blocks. The room selector shows the confirmed reference when no current catalogue name is available. Inspect a saved block to see its room name or confirmed reference, interval and revision. [Qualification](../PROGRESS.md#day06-room-blocking-ux-recovery).


## V38 trusted commercial approval intake

For authorized synthetic qualification, open the commercial policy workspace and submit an envelope signed for the selected policy. A receipt records evidence intake. Commercial issuance, checkout and customer access remain disabled.


## V41 customer commercial quotation foundation

Open the existing commercial policy preview to inspect its non-offer information. The preview displays the issuance-unavailable notice. There is no customer commercial issuance, checkout or payment action in this flow.


## V42 operational commercial policy and quotation

V42 activation is available only when the server reports a current venue-scoped permission. The command checks authority again. In the default configuration, operational issuance is unavailable. A qualification quotation cannot be used for checkout or admission.

### Recover a synthetic extension funding request

Open an owned extension reservation. For effective coverage, review the frozen amount and acknowledge the synthetic tracking request before selecting **Create Synthetic Funding Request**. The label **UNFUNDED** remains visible on a verified result. If the result is uncertain, use **Reload Funding Request** in the same browser session. The original opaque request key is preserved, including after expiry. Never interpret an unavailable response as successful creation or payment. [Policy](../PROJECT.md#synthetic-extension-funding-request-policy).

[Real-backend funding journey evidence](../PROGRESS.md#funding-recovery-real-backend-journey).

[Real-backend reschedule and synthetic refund journey disposition](../PROGRESS.md#reschedule-refund-browser-journeys).

For a synthetic package lifecycle rehearsal, use separate accounts for editing and publication. Inspect the eligible catalog and the original quote before releasing an active hold to start another quote. After withdrawal, other eligible offers remain visible, while the withdrawn version drops out of the quote selector. The customer and staff booking views keep the purchased package names and historical terms. [Qualification status](../PROGRESS.md#package-booking-browser-journey).

### Booking across midnight at a continuously open venue

For an approved continuously open venue, configure all seven operating days as full local-day windows in the existing venue settings. In the room calendar, select the date on which the session **starts**. A late-evening result can end the following morning. Review the returned session end and inventory blocked-until separately before creating a hold. For example, an 11 PM start with a three-hour session and a 15-minute reset ends at 2 AM and blocks the room until 2:15 AM the next day. Maintenance and competing inventory can make the interval unavailable. A calendar result does not certify staffing or room readiness. [Verified behavior](../PROGRESS.md#part-1-continuous-hours-inventory)

### Read synthetic guest admission status

On a scoped staff booking detail page, open **Guest admission assessment**. Check the venue, room, scheduled session and purchased guest count in the booking detail. Read the assessment and the count of eligible synthetic guest checks. Use **Load admission assessment** to refresh. Pending means current decisions are missing or unresolved. A stale response is cleared. The section supplies no identity documents, check-in action or permission to physically enter. [Bounded policy](../PROJECT.md#synthetic-staff-admission-assessment)

### Record a synthetic staff check-in decision

On the scoped staff booking detail, review **Guest admission assessment** and **Synthetic staff check-in**. When **Record synthetic check-in** is available, it records the current synthetic decision. If the response is uncertain, retry from the same panel or reload check-in status to recover the recorded result. The panel shows staff attribution and the recorded time. This decision grants no physical entry. [Scope](../PROGRESS.md#synthetic-staff-check-in-v44)

### Review synthetic cleaning completion

In **Room operations**, have the assigned staff member acknowledge the case, record each required checklist item and assert completion. Resolve recorded exceptions through the existing exception controls. A different authorized staff member can then use **Review and resolve synthetic case**. The case records that review while physical readiness remains unverified. [Scope](../PROGRESS.md#independent-synthetic-turnover-review)

### Record synthetic session events

In the staff booking detail, load **Synthetic session operations**. Record START when the current server assessment permits it. Record CHECKOUT after START, including a late departure assertion. The panel shows event time and actor. If a response is uncertain, reload session history and retry using the retained command. After checkout, use **Create or recover cleaning handoff** and review its status. Complete the linked case through the existing Room operations assignment, checklist and independent review. Physical readiness remains unverified. [Scope](../PROJECT.md#synthetic-session-lifecycle)

<a id="customer-turnover-real-backend-e2e"></a>
### Qualification workflow: customer to independent turnover review

Use the existing opt-in synthetic runner with scenario customer-turnover only in its separately authorized disposable runtime. The journey signs in existing synthetic accounts; it does not test production registration. Customer quote acceptance and receipt evidence precede separate synthetic credit verification and allocation. Staff check-in and START require current booking/roster scope and synthetic eligibility. CHECKOUT links to one cleaning case; a different authorized reviewer resolves the cleaner's completed checklist. Resolution leaves occupancy UNKNOWN, physical readiness UNVERIFIED and inventory unchanged. Never enter actual bank or identity evidence. [Recorded outcome](../PROGRESS.md#customer-turnover-real-backend-e2e).


## Eight-principal synthetic qualification

In an explicitly authorized disposable environment, use the existing runner with `--scenario customer-turnover --demo-fixture /absolute/path/to/fixture.json`. Without `--execute` it performs preflight only. The fixture must be SYNTHETIC_TEST_ONLY and satisfy the fixed planning values and eight-role separation; it is copied into private task-owned runtime storage. Add `--execute` only under an unused bounded runtime authorization. No production target or genuine bank/identity record is permitted.

The generated runtime manifest records actual subject/account bindings for the eight roles; private input declaration identifiers are not staff appointments. Existing customer and staff components show the synthetic booking/session; no new dashboard or live feature is enabled. Customer/staff screenshots are evidence only when capture succeeds. Cleanup removes owned backend/frontend/Chromium, PostgreSQL and private fixtures and preserves unrelated resources. Original non-demo journeys remain selected by omitting the fixture. [Evidence and limits](../PROGRESS.md#eight-principal-demo-qualification).

## Local Cloud Run packaging qualification

This is a technical qualification workflow, not customer admission. Inspect the existing approved change-set and unused runtime receipt before using `python3 scripts/verify-cloud-run.py --execute --evidence /absolute/private/task/evidence`. Without --execute it starts nothing. The runner requires its capped supervisor, one owned local PostgreSQL session and complete cleanup. Never supply real bank/identity data, production database credentials or an existing database to this runner. The deployment template contains unresolved approvals and must not be applied. A health UP result is not commercial or physical readiness. [Scope and actual results](../PROGRESS.md#cloud-run-packaging).

Current runtime receipt is consumed. Do not re-execute the runner on that approval. The corrected frontend Dockerfile and offline tests remain local; image/startup/database tests require a separately authorized fresh bounded session. No production deployment or image publication has occurred.

Cloud Run packaging qualification update: backend/frontend production image builds and runtime-content inspection passed with bounded build workers. End-to-end container startup and database validation remain unqualified after PostgreSQL TLS readiness failure; no deployment or production use authorized.

Packaging evidence update: authenticated disposable PostgreSQL18.6 verify-full TLS passed. Schema and application startup remain unqualified because isolated Docker networking returned no published host ports; the bounded loopback test-relay correction is unit-qualified only. Do not use this as deployment or commercial authorization.

The Cloud Run template remains offline and contains mandatory approval placeholders. Local packaging qualification now passes14/14 runtime groups,including standalone frontend/backend health and security checks. The test harness uses task-owned loopback relays into an internal Docker network; it never disables TLS verification. Do not deploy this template or treat successful local tests as admission,financial,privacy or site-safety approval.


<a id="offline-cloud-connectivity-contract"></a>
## Offline Cloud Run connectivity validation

Use `python3 scripts/verify-cloud-run.py --validate-deployment /absolute/configuration.json --evidence /absolute/new-evidence-directory` for offline validation only. Do not combine this with --execute. Input/evidence paths must be absolute,evidence must be outside the source checkout,and existing result files are never overwritten. The default script invocation and separately gated local-container mode retain their previous behavior;this successor grants no runtime session.

The input is JSON,not a shell command,environment file or secret payload. Top-level fields are schemaVersion1,mode OFFLINE_ONLY,evidenceKind CONTROL_PLANE_SNAPSHOT or SYNTHETIC_TEST_ONLY,deployment,inventory,capacity,rollback,approvalReferences,sharedIdentityAcknowledged,migrationContract and applicationSigning. Provide the Cloud Run v1 Service as a JSON object using approved values;the checked-in YAML remains an unresolved offline template and is not applied or automatically rendered. No extra feature flags,commands,application credentials or privilege settings are accepted.

Inventory contains project,sql,psc,dns,dnsZone,subnets,serviceAccounts,deployerIdentity,repositories,images,secrets,databaseRoles and declaredIamBindings. Preserve observed project/region/resource identifiers and private DNS/VPC relationships. Secret metadata contains only full secret resource names and versions with version/state;do not provide payloads. Images use full regional Artifact Registry digest URIs and matching supplied availability metadata. IAM declarations are member/role/resource triples with exact minimal scopes. Database-role facts identify the separate migration role and runtime role/schema45 with explicit boolean privilege/ownership/DDL and login/history-read facts. Metadata is supplied evidence,not verified provenance or live permission proof.

Capacity supplies maxInstances,concurrency,poolMax,maxOverlappingInstances,databaseMaxConnections,reservedConnections,maximumCpu and maximumMemoryBytes. Provide finite values with approved references;do not guess database capacity or free addresses. At least old+new revision overlap is reserved,and other consumers/rollout overshoot may require more. Rollback supplies immutable backendImage/frontendImage,schemaVersion45 and migrationAction NONE;no rollback executes. Approval references for configuration,capacity,sharedIdentity,databaseRoles and rollback are required,but strings alone never establish authentic approval.

migrationContract supplies role,databaseName,passwordSecretRef(name/version),mountedInService false,executionAuthorization NONE and custodyReference. The migration password reference is distinct,pinned and outside runtime mounts/grants. applicationSigning must contain mode PENDING_SEPARATE_IDENTITY_APPROVAL and empty secretReferences;there is no approved production signing-key delivery or customer-auth activation in this slice. Do not invent JWT,session,email or bank credentials.

Exit0 means OFFLINE_CONTRACT_VALID for the supplied configuration only;exit2 means BLOCKED by missing prerequisites;exit1 means invalid/unsafe input. The saved deployment-contract.json reports live Cloud Run,TLS,IAM,SQL and rollback as NOT_RUN and production authorization NONE. The current unresolved template/real inventory is expected to be BLOCKED. Synthetic tests use hypothetical identities/grants/images/secret metadata and make no cloud requests. Never treat a health endpoint or positive offline fixture as commercial,privacy,financial or site-safety approval. Reverify actual cloud state and obtain a separately scoped resource/credential/SQL/runtime authorization before any cloud qualification. [Contract and limitations](../ARCHITECTURE.md#cloud-run-connectivity-contract).


### Internal qualification operator boundary

`scripts/verify-cloud-connectivity.py` defaults to an offline historical-migration fingerprint report. Its explicit `--prepare-context` mode requires new absolute output and approved SQL/dependency roots;it builds no image,reads no secret payload and deploys nothing. Generated artifact contexts must stay outside Git. MIGRATE uses its separate identity/secret;PROBE and the app must never receive migration credentials. Do not run either cloud mode without exact approval,READY admission,local/hosted qualification and resource/cleanup checks. This is not a customer login,commercial launch or physical-admission procedure. [Current evidence](../PROGRESS.md#cloud-runtime-activation-harness).


For internal Cloud SQL qualification,use the complete approved certificate hostname ddc7a2d85eb1.18o4rx1o80d5g.us-east1.sql.goog. in JDBC configuration. Keep sslmode=verify-full and the pinned CA. Removing the terminal dot can fail JDBC certificate matching. Never substitute require,verify-ca or an arbitrary hostname. Run only after current source/CI,time,cost,credentials and cleanup gates pass;an offline result is not a live connection result.


### Internal SQL authority confirmation
Use only the separately authorized private qualification session. Missing User.databaseRoles is UNKNOWN,not an empty assignment or permission to proceed. Capture sanitized scoped catalog facts after the completed mutation with a fresh nonce;then require private verify-full,effective managed role,per-role authority and unchanged probe00 before installing credentials. Record stored ADMIN/INHERIT/SET separately. Do not bypass a pending/denied result,repeat a grant,reset a password or infer administrator rights from IAM ownership. Failed entry must revoke and verify removal as well as the independent watchdog. The previous cloud session is consumed;17local model groups and148offline tests do not authorize a fresh cloud session,production migrations or customer access.


## Internal qualification recovery:SQL staging and credentials
Use the source-owned ordered seven-file manifest,including01-protected-credentials-and-migrator-login.psql.proposed. Run the generated public-input staging preflight before acquiring credentials or granting temporary authority. A missing,extra,duplicate,reordered or changed input stops execution;do not fix it with a broader glob or altered SQL. Staging removes partial task outputs without overwriting existing files.
The protected CLI adapter requires current principal and explicit expiry. Require one explicitly SQL-scoped token/expiry pair from the protected SDK response;stop if that pair or identity cannot be verified. Do not compare separately refreshed tokens. Do not paste tokens into commands,logs or evidence. Expiration is rechecked immediately before local authentication and on the private client before psql. A401 or uncertain mutation result must not trigger automatic replay;use the independent fresh-credential revoker and verify actual state.
The prior session is consumed. Generated recovery artifacts do not authorize a new session. Require exact-source CI,one fresh runtime approval,a prospective preparation window and reconciliation of the existingUS$5ceiling before cloud mutations. Reservations are not finalized billing. Keep seven SQL files,44migrations,role separation,verify-full,resource limits and cleanup unchanged. No public customer or production activation. [Actual results](../PROGRESS.md#cloud-sql-staging-token-safety).


<a id="private-google-access-recovery"></a>
### Internal qualification subnet recovery
Source preparation does not run a cloud session. Before a separately authorized attempt,verify the exact default/us-east1 subnet,the runtime package and policy pins for the retained registry/runtime/deployer identities. The internal probe's all-traffic VPC path needs Private Google Access;the PSC database path alone does not. An already-enabled subnet is left unchanged. A required disabled subnet uses only the dedicated setPrivateIpGoogleAccess method after state checks.
Do not retry uncertain network writes blindly,delete retained resources,normalize role limits by SQL,or treat cleanup as physical/commercial acceptance. An observed drift or unknown operation blocks further changes until attributable reconciliation. Cleanup restores only a verified task-owned change when its after-state remains unchanged. No extra runtime authority,production account,customer traffic or financial operation is provided. [Evidence](../PROGRESS.md#private-google-access-recovery).


## Internal SSH qualification retry boundary
After CN-GCP-SSH-TRUST-PATH-001 source integration,use only the generated task-private quoted known-host path and unchanged strict host checks. Never clear shared known-host files,disable verification or accept a new key merely because parser tests pass. A redacted SSH_READY failure stops copy/administration;review protected evidence and actual host identity before any separately authorized retry. The prior293.33second cloud session is consumed;this source approval adds no replacement session. No staff/customer workflow changes;LOGIN,migrations and internal Run health require separate valid execution gates. Production and physical admission remain unauthorized. See [evidence](../PROGRESS.md#ssh-trust-path-qualification).


## Qualified SQL00 retry boundary
For CN-GCP-SQL00-RETAINED-STATE-001,use only the admitted07d9SQL00revision with six unchanged siblings in a separate verified input directory. Never overwrite historical archives,reset live limits/validity to satisfy a probe,skip SQL00,or substitute stale authority evidence. Both roles must be NOLOGIN with approved complete paired limits;future/infinite validity or unexpected privileges deny. Every future LOGIN installs fresh PostgreSQL expiry through unchanged activation scripts. The prior cloud session is consumed. Source/SQL approval adds no fresh cloud session or production authority;complete source CI and obtain the separate bounded runtime authorization first. Staff/customer screens are unchanged. See [actual qualification](../PROGRESS.md#sql00-retained-state).


## Phase-aware internal SQL00 qualification
Use only admitted4bdfSQL00 with six byte-identical siblings in a new authenticated input directory. Preserve prior cd2a/07d9 files,failed evidence and consumed session markers. Confirm the custodian is restricted before a separately authorized temporary burst and again after independent revocation. Only bounded CREATEDB/CREATEROLE attributes are permitted during that exact managed delegation;SUPERUSER/REPLICATION/BYPASSRLS and unsafe application-role flags always deny. Missing/stale actor facts,wrong scope or an unsuccessful probe stop before credentials. Diagnostic actor flags are not credentials or permanent administrator approval. Never weaken TLS,reset live role settings,skip SQL00 or retry a consumed session. Source/local qualification is not cloud execution or production authority. See [evidence](../PROGRESS.md#sql00-delegated-actor).


## Internal job monitoring and cleanup qualification
For a separately approved future internal session,use only an admitted controller and exact pinned deployer identity. Verify effective job/execution/task permissions and separate cleanup authority before launching a migration. Permission tests prove resource permissions,not a completed execution read. Capture the returned execution identity once;never retry an uncertain migration creation. Retry only bounded read observations,and retain UNKNOWN when monitoring cannot be trusted. Job creation or image import is not Flyway success.
Preserve all original cleanup errors and operation references. Verify original job UID and etag before deleting;verify exact VM/disk IDs and wait for safe asynchronous absence. Never delete attached/replacement/unrelated resources or treat a403 as an absent resource. Independently reconcile final inventories and SQL revocation. Existing seven SQL files,44migrations,TLS/secret controls,cost limits and independent administrative revoker remain unchanged. Source qualification adds no cloud session;await exact fresh runtime authority and cost reconciliation. No public access,real financial/identity processing or production activation is permitted. See [actual status](../PROGRESS.md#execution-monitoring-cleanup).


## Internal probe failure and cleanup interpretation
Use only a separately approved future runtime with exact pinned source/images. Named stage and generated correlation ID identify observed boundaries; expected and actual HTTP statuses do not prove a customer session. Never copy tokens,cookies,credentials,response bodies or raw exception messages into evidence. No mutating request retry is introduced. A timeout after a mutation is uncertain; stop and reconcile rather than replaying booking/payment operations.
For service cleanup,record original resource UID and deletion acknowledgement;verify exact parent absence independently.403,unrelated404,replacement resources and missing ownership remain errors. Preserve original failures even if later absence resolves cleanup. Successful migrations/startup do not turn a failed authenticated probe into PASS. The prior cloud session is consumed;this source correction grants no fresh session,image build,SQL or production access. See [current evidence and next action](../PROGRESS.md#probe-diagnostics-service-cleanup).


## Fresh versus retained internal qualification
Use explicit expected state. For the existing cloud qualification database,use RETAINED_CANDIDATE and verify all44 historical migrations throughV45 against approved artifacts and schema expectations. A previous successful job,count alone or healthy process is insufficient. RETAINED_HISTORY_VERIFIED means complete validation with zero new migrations;it is not production or customer acceptance. An empty,partial,failed,unexpected or changed target stops the run. Never erase history,repair,baseline,clean or recreate the database to satisfy a counter.
Run local qualification only under its exact unused bounded authorization. Verify actual CPU/RAM/PID limits,pinned inputs,loopback/TLS and before/after inventories. Test fixtures/certificates/credentials remain outside runtime images and Git. Preserve original failures and distinguish mocked contracts,real local PostgreSQL,actual image execution and NOT_RUN cloud E2E. Image publication and a fresh cloud session require separate authorization and budget reconciliation. [Current evidence](../PROGRESS.md#retained-flyway-history).


## Customer lifecycle preparation boundary
The provider-neutral credential core adds no customer or staff action. Existing synthetic registration/login/recovery instructions remain applicable;no real email or production account is enabled. Future production onboarding requires approved delivery,privacy,retention and separate qualified persistence/HTTP adapters.


## Bank provenance preparation boundary
No new customer or staff banking action is available. Receipt upload remains evidence for investigation;it cannot confirm actual credited funds or a paid booking. The new internal contract only prepares review classifications. Real receiving instructions,credit evidence,Finance authority,privacy controls and qualified adapters remain required before any real banking workflow.


### Customer account work in progress
The complete credential journey is under implementation, not available for real customers. Existing local synthetic instructions remain valid only in their test mode. Registration/email ownership/recovery cannot be inferred from a core test or PR merge. No real email or production account activation is authorized.

Candidate customer flow:register with configured privacy acknowledgment,enter the private verification token and chosen registration password,login,request recovery,then reset and login again. Verification re-request navigation returns to registration without sending automatically. Generic accepted requests do not prove email delivery. This candidate flow passed7real-backend browser groups with a private test mailbox;all35PostgreSQL/HTTP tests now also pass after correcting the harness. Use no real customer details until production/privacy/provider authorization. Passwords/tokens stay out of URLs and browser storage.

Final security hardening is offline-qualified;new database-backed regressions are pending authorized local execution. The candidate remains unavailable for real customers,and prior browser qualification does not authorize real delivery or deployment.

The hardened candidate flow now passes41PostgreSQL/HTTP tests and7Chromium groups in the protected local test environment. This remains private-test-mail qualification;do not use real customer data or infer production availability.

### Trusted-bank candidate qualification workflow
This is an undeployed,unqualified application candidate. Existing default bank pages remain synthetic. In a separately admitted local qualification only,`/bank?trusted=1` reviews the issued quotation before explicit acceptance and request creation;claim submission accepts a bounded private PNG/JPEG and never proves incoming funds. `/admin/bank?trusted=1&venue=<approved-venue-reference>` requires independently authenticated and scoped staff. Retrieve only a protected bank movement,review independently,then use a distinct authorized allocator. Refresh after revisions/conflicts;retain uncertain command keys and reconcile history before another financial action. Refund reservation/review do not send or certify a payout. Qualification-only outputs remain labeled and physical readiness is always UNVERIFIED. No genuine bank details or identity documents are required or authorized in testing. Source/SQL/runtime admission is still pending for this candidate;do not use it for real customers or transfers.

Qualification update2026-11-28:the trusted bank customer/staff screens were exercised against disposable PostgreSQL and real HTTPS backends in11passing Chromium groups. All accounts,accepted commercial terms,bank evidence and delivery are test fixtures. Customer and staff authentication realms remain separate;after deliberately invalidating a session,sign in again through the normal UI. Booking confirmation does not certify physical readiness,bank settlement or production authorization. Real use remains unavailable pending the recorded Finance,privacy,delivery and release approvals.


### Booking-to-cinema candidate workflow — not a production instruction

In an explicitly qualified local environment, register and verify through the private test mailbox, log in, select the published package and available time, obtain an owned hold/quotation, and follow the existing trusted-bank request flow. A separately authorized verifier reviews protected credit evidence; a different allocator allocates once and confirms the same booking. Its customer detail manages the purchased guest roster. Venue-scoped staff use the booking detail for independent guest decisions, check-in, START, CHECKOUT and cleaning handoff. A cleaner cannot approve their own work. Room review records a staff assertion only; physical readiness remains UNVERIFIED. These candidate instructions are not evidence that the complete journey passed and do not authorize real customers, banking, identity processing or physical admission. See PROGRESS.


The current qualification guest roster accepts only numeric pseudolabels `SYNTHETIC-1` through `SYNTHETIC-999999`;do not enter personal names or identity documents. This existing privacy restriction remains active. A successful pseudolabel test does not qualify real guest identity collection or replace privacy/retention approval.


The candidate workflow above has now passed all16local real-backend browser groups. This verifies the application connections using identified qualification fixtures,not real bank settlement,real identity certification or site readiness. Publication and production release remain separate gates;see PROGRESS. The existing numeric guest pseudolabel restriction remains active.


Release readiness: the existing customer and staff journeys remain separately authenticated. A deployment configuration or healthy server does not mean production booking is open. Real verification/recovery mail requires the approved sender/provider and privacy policy;real bank confirmation requires trusted credited-funds evidence and independent Finance authority. Staff admission/cleaning review still requires actual appointments and physical readiness findings. No new live operating procedure is activated by productionDeploymentSuccessor.

Staff sign-in is available at `/admin/login` only when the staff realm is explicitly configured. Continue to the approved staff provider, return to the fixed admin site, and use Check session/current-session logout. Unconfigured access remains unavailable; sign-in never grants venue or Finance permissions. Real provider onboarding and staff appointment require separate approval. Qualification is not production activation.

Serverless candidate restriction — 2026-12-01: customer and staff workflows retain their existing screens and authorization rules. No public site or staff endpoint was activated by this source work. Operators must not apply V49,enable deferred processing,install provider secrets,change DNS or treat deployment templates as executable release authority before the exact SQL/runtime/provider and release gates pass. Unknown delivery and exhausted work require independent investigation;never retry uncertain financial or message effects merely to clear a queue.


### Proposed Staff page security candidate

Candidate behavior after approved integration: open /admin/login and use the existing Staff OIDC flow. Protected Staff pages redirect anonymous sessions to that fixed login entry. Expired or revoked sessions require sign-in again; venue and Finance permissions remain separately enforced. Provider qualification and production activation remain pending. Source admitted and offline-qualified; hosted CI/merge and provider qualification remain required. This is not production availability.


## Isolated staging access — not yet deployed
No customer-accessible staging URL or account handoff is available yet. After separate hosting/database/financial approval and real HTTPS qualification,the Owner privately onboards named example.test aliases using the isolated Identity console;passwords and enrollment artifacts must never enter chat,Git,logs or screenshots. Use the approved HTTPS login and existing Customer room/package/availability/hold controls. Public registration,recovery and Staff administration are blocked. Exact CSRF/session/logout checks remain mandatory.

Any pending bank observation supplied through a separately qualified seed is visibly synthetic,unfunded and unconfirmed;it is not a customer-created request,real transfer or purchased booking. Do not send money,upload real documents or treat the demonstration as admission. Unsupported purchase-management and Staff workflows remain NOT_TESTED. Access expires at the separately approved time;the Owner must perform authorized cleanup and retain sanitized evidence under the approved retention decision. [Architecture](../ARCHITECTURE.md#customer-staging-source);[current results](../PROGRESS.md#customer-staging-source).


## Information-only public website
The Coming Soon website,when separately deployed and verified,provides confirmed release information only. Reservations and payments are unavailable;do not send money or submit identity documents. The hero is an illustrative concept,not an operating venue. No login or Staff workflow is offered. The bounded release expires and may close early;no current publicURL oravailability is asserted here. [Release status](../PROGRESS.md#public-information-release).
