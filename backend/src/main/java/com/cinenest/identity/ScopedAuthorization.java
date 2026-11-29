package com.cinenest.identity;

import java.util.Set;
import java.util.UUID;

/** Identity-owned trusted grant boundary. Locking checks participate in the caller's transaction. */
public interface ScopedAuthorization {
    /** Trusted Identity evidence; callers cannot substitute approval-reference strings. */
    record MatchedGrant(UUID account, long accountRevision, long credentialEpoch,
                        UUID venue, UUID grantId, long grantRevision, String permission) {}
    /** Default-denied, epoch-bound exact grant evidence. Locking requires a caller transaction. */
    default java.util.Optional<MatchedGrant> matchedGrant(UUID actor, UUID venue, String permission, boolean lock) {
        return java.util.Optional.empty();
    }
    default boolean operationalPrincipal(UUID actor, boolean lock) { return false; }

    default java.util.Optional<MatchedGrant> matchedOperationalGrant(
        UUID actor, UUID venue, String permission, boolean lock) {
        return java.util.Optional.empty();
    }

    default boolean permitsSelf(UUID actor,String action,boolean lock){return false;}
    /** Current venue membership; default denies for adapters without this read contract. */
    default boolean member(UUID actor,UUID venue,boolean lock){return false;}
    /** Current customer session for bank-owned commands;default denial never promotes customer to staff. */
    default boolean bankCustomerPrincipal(UUID actor,boolean lock){return false;}
    /** Current policy-bound counterparty observation by trusted financial coordinators. */
    default boolean bankCustomerCurrent(UUID actor,boolean lock){return false;}
    /** Exact previously recorded independent reviewer grant,observed afresh without borrowing the caller session. */
    default java.util.Optional<MatchedGrant> bankReviewGrant(UUID actor,UUID venue,UUID grant,long revision,boolean lock){return java.util.Optional.empty();}
    default java.util.Optional<MatchedGrant> guestReviewGrant(UUID actor,UUID venue,UUID grant,long revision,boolean lock){return java.util.Optional.empty();}
    record CustomerProof(UUID account,long epoch,long accountRevision) {}
    default java.util.Optional<CustomerProof> customerProof(UUID actor,boolean lock){return java.util.Optional.empty();}
    boolean eligible(UUID actor);
    boolean eligible(UUID actor, boolean lock);
    boolean permits(UUID actor, UUID venue, String action, boolean lock);
    Set<UUID> venues(UUID actor, String action);
    /** Identity admission evidence boundary;Verification supplies current decisions without a Booking dependency. */
    interface GuestEvidence {
        String POLICY="CINEMA-GUEST-ADMISSION-V1";
        record Scope(UUID booking,UUID owner,UUID venue,UUID room,long bookingRevision,long rosterRevision,Set<UUID> guests,boolean qualificationOnly){public Scope{guests=Set.copyOf(guests);}}
        record Evidence(String reference,boolean qualificationOnly,java.time.Instant validUntil){}
        interface Trust {java.util.Optional<Evidence> verify(String reference,Scope scope,UUID guest);}
        java.util.Map<UUID,String> current(Scope scope);
        Object review(UUID actor,Scope scope,java.util.Map<String,Object> body);
    }
}
