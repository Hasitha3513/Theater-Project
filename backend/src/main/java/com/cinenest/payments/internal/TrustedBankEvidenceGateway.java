package com.cinenest.payments.internal;
import java.time.Instant;import java.util.*;
/** Protected bank-side source. Never implemented by a customer receipt or JSON claim adapter. */
public interface TrustedBankEvidenceGateway {
 record Scope(UUID venue,UUID account,UUID source,long accountRevision,long sourceRevision,UUID policy,UUID privacy,Instant validFrom,Instant validUntil,String currency,String instructions,int requestSeconds,int retentionSeconds,int commandLimit,boolean approved,boolean qualificationOnly){
  public Scope{Objects.requireNonNull(venue);Objects.requireNonNull(account);Objects.requireNonNull(source);Objects.requireNonNull(policy);Objects.requireNonNull(privacy);Objects.requireNonNull(validFrom);Objects.requireNonNull(validUntil);if(accountRevision<0||sourceRevision<0||!validFrom.isBefore(validUntil)||currency==null||!currency.matches("[A-Z]{3}")||instructions==null||instructions.isBlank()||instructions.length()>2000||requestSeconds<1||requestSeconds>604800||retentionSeconds<1||retentionSeconds>31536000||commandLimit<1||commandLimit>1000)throw new IllegalArgumentException("Explicit bounded bank policy required");}
  @Override public String toString(){return "TrustedBankScope[REDACTED]";}
 }
 record Movement(UUID id,UUID venue,UUID account,UUID source,long accountRevision,long sourceRevision,long amount,String currency,Instant creditedAt,UUID evidence,String digest){
  public Movement{Objects.requireNonNull(id);Objects.requireNonNull(venue);Objects.requireNonNull(account);Objects.requireNonNull(source);Objects.requireNonNull(creditedAt);Objects.requireNonNull(evidence);if(accountRevision<0||sourceRevision<0||amount<=0||currency==null||!currency.matches("[A-Z]{3}")||digest==null||!digest.matches("[0-9a-f]{64}"))throw new IllegalArgumentException("Invalid protected credit evidence");}
  @Override public String toString(){return "TrustedBankMovement[REDACTED]";}
 }
 boolean qualified();boolean qualificationOnly();
 Optional<Scope> current(UUID venue);
 /** Fetch by opaque source reference outside the database transaction;UNKNOWN is an empty result. */
 Optional<Movement> fetch(UUID venue,UUID movement);
}
