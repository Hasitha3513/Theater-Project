package com.cinenest.payments.internal;
import java.time.Instant;import java.util.*;
/** No scheduler or automatic retry of unknown bank-side outcomes. No receipt fallback. */
final class TrustedBankEvidenceDispatcher {
 private final TrustedBankEvidenceGateway gateway;TrustedBankEvidenceDispatcher(TrustedBankEvidenceGateway g){gateway=g;}
 boolean qualificationOnly(){return gateway.qualificationOnly();}
 TrustedBankEvidenceGateway.Scope scope(UUID venue,Instant now){var s=gateway.current(venue).orElseThrow(()->new BankFailure(503,"Approved bank configuration unavailable"));if(!gateway.qualified()||!s.approved()||!s.venue().equals(venue)||s.qualificationOnly()!=gateway.qualificationOnly()||now.isBefore(s.validFrom())||!now.isBefore(s.validUntil()))throw new BankFailure(503,"Approved bank configuration unavailable");return s;}
 TrustedBankEvidenceGateway.Movement fetch(UUID venue,UUID id){return gateway.fetch(venue,id).orElseThrow(()->new BankFailure(409,"Bank evidence unavailable;reconcile before retrying"));}
}
