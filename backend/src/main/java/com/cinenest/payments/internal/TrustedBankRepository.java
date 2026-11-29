package com.cinenest.payments.internal;
import java.time.Instant;import java.util.*;import java.util.function.Supplier;
/** Payments-owned persistence abstraction. SQL and foreign repositories never enter the service. */
interface TrustedBankRepository {
 <T>T transaction(Supplier<T> work);Instant now();void lockCommand(UUID key);void lockRate(UUID actor,UUID venue,int limit);
 Optional<Map<String,Object>> command(UUID key);void command(UUID actor,UUID venue,UUID key,String action,String digest,Map<String,Object> response);
 Map<String,Object> request(UUID id,boolean lock);List<Map<String,Object>> requests(UUID actor,UUID venue,boolean staff);Optional<UUID> requestForTerms(UUID actor,UUID terms);
 void createRequest(UUID id,UUID actor,com.cinenest.pricing.AcceptedCommercialBankTerms.Terms terms,TrustedBankEvidenceGateway.Scope scope,Instant expires);
 void revision(UUID request,long expected);void claim(UUID id,UUID request,UUID owner,long amount,Instant paid,UUID evidence,byte[] sealed,String key,String digest,String mime,Instant retain);
 List<Map<String,Object>> claims(UUID request);Map<String,Object> claim(UUID claim);Optional<Map<String,Object>> movement(TrustedBankEvidenceGateway.Movement movement);void credit(UUID id,UUID actor,TrustedBankEvidenceGateway.Movement movement,boolean test);
 Map<String,Object> credit(UUID id,boolean lock);List<Map<String,Object>> credits(UUID venue);Map<String,Object> review(UUID credit,UUID request);void review(UUID id,UUID credit,UUID request,UUID actor,com.cinenest.identity.ScopedAuthorization.MatchedGrant grant,String digest);
 long allocatedCredit(UUID credit);long allocatedRequest(UUID request);long reserved(UUID credit);boolean disputed(UUID credit);
 void allocate(UUID id,UUID credit,UUID request,UUID review,UUID actor,com.cinenest.identity.ScopedAuthorization.MatchedGrant grant,long amount,UUID key);
 void refund(UUID id,UUID credit,long amount,UUID actor,UUID policy,UUID key);Map<String,Object> refund(UUID id);void approveRefund(UUID id,UUID actor,UUID grant);
 void event(UUID venue,UUID request,UUID credit,UUID actor,String kind,UUID key);List<Map<String,Object>> events(UUID venue);
 void audit(UUID actor,UUID venue,UUID resource,String action,UUID key);
}
