package com.cinenest.booking;
import java.time.Instant;import java.util.*;
/** Booking-owned trusted in-process funding coordinator. Caller transaction is mandatory. */
public interface BankFundingConfirmation {
 interface TermsVerifier {boolean current(Terms terms);}
 record Terms(UUID id,UUID owner,UUID venue,UUID quote,UUID hold,long quoteRevision,long holdRevision,String hash,long amount,String currency,Map<String,Object> snapshot,UUID policy,UUID privacy,Instant expires,boolean qualificationOnly){public Terms{snapshot=Map.copyOf(snapshot);}}
 record Funding(UUID request,UUID allocator,UUID command,Terms terms){}
 boolean entitled(Terms terms);
 UUID confirm(Funding funding);
 Optional<UUID> forRequest(UUID request);
}
