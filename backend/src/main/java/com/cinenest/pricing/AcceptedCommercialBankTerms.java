package com.cinenest.pricing;
import java.time.Instant;import java.util.*;
/** Pricing-owned accepted commercial terms; no customer JSON can confer commercial approval. */
public interface AcceptedCommercialBankTerms {
 final class Unavailable extends RuntimeException {public Unavailable(){super("Current commercial terms unavailable");}}
 record Terms(UUID id,UUID owner,UUID venue,UUID quote,UUID hold,long quoteRevision,long holdRevision,String hash,long amount,String currency,Map<String,Object> snapshot,UUID policy,UUID privacy,Instant expires,boolean qualificationOnly){}
 Optional<Terms> offer(UUID actor,UUID quote,UUID bankPolicy,UUID privacy,boolean qualificationOnly);
 Terms accept(UUID actor,UUID quote,UUID bankPolicy,UUID privacy,boolean qualificationOnly);
 Optional<Terms> current(UUID actor,UUID terms,boolean qualificationOnly);
}
