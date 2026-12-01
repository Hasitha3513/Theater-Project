package com.cinenest.foundation;

import java.time.Duration;
import java.time.Instant;
import java.util.Objects;
import java.util.UUID;

/** At-least-once transport port. Business state and transaction ownership stay with the caller. */
public interface DeferredWakeups {
    enum Owner { IDENTITY, BOOKING, PRICING, VERIFICATION, NOTIFICATIONS }
    record Intent(Owner owner, UUID id, Instant due) {
        public Intent { Objects.requireNonNull(owner);Objects.requireNonNull(id);Objects.requireNonNull(due); }
        public String path() { return "/internal/tasks/"+owner.name().toLowerCase(java.util.Locale.ROOT)+"/"+id; }
    }
    /** Reserve before committing the owning database transaction; uncertainty must abort that transaction.
     * A retry of an aborted command must use a fresh intent ID (provider tombstones are not proof of delivery).
     */
    void reserve(Intent intent);
    interface Handler {
        Owner owner();
        /** Missing/uncommitted intents must retry; completed intents must be harmless on redelivery. */
        Outcome execute(UUID intent);
        /** Bounded independent repair, never a continuously polling loop. */
        Outcome reconcile();
    }
    enum Outcome { COMPLETE, RETRY, QUARANTINED }
    /** Immutable fencing contract, also used by adapters' regression tests. Database time is authoritative. */
    record Lease(UUID id, long fence, int attempts, Instant until, Instant deadline) {
        public Lease {
            Objects.requireNonNull(id);Objects.requireNonNull(until);Objects.requireNonNull(deadline);
            if(fence<1||attempts<1||attempts>5||until.isAfter(deadline))throw new IllegalArgumentException("Invalid work lease");
        }
        public boolean permits(long expected,Instant now) {return fence==expected&&now.isBefore(until)&&now.isBefore(deadline);}
        public Lease reclaim(Instant now,Duration duration) {
            if(now.isBefore(until)||!now.isBefore(deadline)||attempts>=5||duration.isNegative()||duration.isZero())throw new IllegalStateException("Work not reclaimable");
            Instant end=now.plus(duration);if(end.isAfter(deadline))end=deadline;
            return new Lease(id,Math.addExact(fence,1),attempts+1,end,deadline);
        }
    }
}
