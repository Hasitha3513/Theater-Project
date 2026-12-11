package com.cinenest.identity.internal;

import com.cinenest.identity.ScopedAuthorization;
import java.util.Set;
import java.util.HashSet;
import java.util.UUID;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Component;
import org.springframework.transaction.annotation.Transactional;

@Component
class DatabaseScopedAuthorization implements ScopedAuthorization {
    private final JdbcClient jdbc;
    private final IdentityStore identityStore;
    DatabaseScopedAuthorization(JdbcClient jdbc) {
        this.jdbc = jdbc;
        this.identityStore = new IdentityStore(jdbc);
    }
    @org.springframework.beans.factory.annotation.Autowired
    DatabaseScopedAuthorization(JdbcClient jdbc, IdentityStore identityStore) {
        this.jdbc = jdbc;
        this.identityStore = identityStore;
    }
    public boolean member(UUID actor,UUID venue,boolean lock) {
        if(actor==null||venue==null)return false;
        return !jdbc.sql("SELECT account_id FROM cinenest_identity.account_scope WHERE account_id=:a AND venue_id=:v"+(lock?" FOR UPDATE":"")).param("a",actor).param("v",venue).query(UUID.class).list().isEmpty();
    }
    public boolean eligible(UUID actor) {
        return eligible(actor,false);
    }
    public boolean eligible(UUID actor,boolean lock) {
        if(actor==null)return false;
        var current=jdbc.sql("SELECT eligibility FROM cinenest_identity.account WHERE account_id=:actor AND synthetic=TRUE"+(lock?" FOR UPDATE":"")).param("actor",actor).query(String.class).list();
        return !current.isEmpty() && current.getFirst().equals("ELIGIBLE");
    }
    public boolean permitsSelf(UUID actor,String action,boolean lock){
        if(!Set.of("notification.read","notification.mark-read","access.synthetic.read","access.synthetic.issue","access.synthetic.reveal","access.synthetic.attempt").contains(action)||!eligible(actor,lock))return false;
        if(lock)jdbc.sql("SELECT grant_id FROM cinenest_identity.access_grant WHERE account_id=:a AND permission=:p AND scope_kind='SELF' ORDER BY grant_id FOR UPDATE").param("a",actor).param("p",action).query(UUID.class).list();
        return jdbc.sql("SELECT count(*) FROM cinenest_identity.access_grant WHERE account_id=:a AND permission=:p AND scope_kind='SELF' AND venue_id IS NULL AND state='ACTIVE' AND valid_from<=clock_timestamp() AND valid_until>clock_timestamp()").param("a",actor).param("p",action).query(Integer.class).single()>0;
    }
    private String writeEquivalent(String action) {
        return switch(action) { case "booking.session.synthetic.read", "booking.session.synthetic.start", "booking.session.synthetic.checkout", "operations.synthetic.handoff.retry", "commercial.policy.read", "commercial.policy.edit", "commercial.policy.review.finance", "commercial.policy.review.legal", "commercial.policy.review.operations" -> action; case "booking.synthetic.cancel", "report.booking.synthetic.read", "booking.synthetic.read", "guest.synthetic.read", "guest.admission.synthetic.read", "guest.check-in.synthetic.record", "report.bank.synthetic.read" -> action; case "operations.synthetic.read", "operations.synthetic.record", "operations.synthetic.assign", "operations.synthetic.review" -> action; case "iot.lock.registry.register", "iot.lock.registry.read" -> action; case "iot.synthetic.read", "iot.synthetic.command", "iot.synthetic.simulate", "iot.synthetic.reconcile" -> action; case "notification.admin.read", "notification.admin.retries", "notification.admin.reconciliations", "notification.admin.simulations" -> action; case "access.synthetic.review", "access.synthetic.revoke", "access.synthetic.simulate" -> action; case "room.read" -> "room.write"; case "venue.read" -> "venue.write";
            case "iot.lock.assignment.create", "iot.lock.assignment.read" -> action;
            case "content.banner.read", "content.banner.edit", "content.banner.publish" -> action; case "package.read" -> "package.edit"; case "bank.instructions.propose", "bank.instructions.publish", "bank.instructions.read", "account.read", "audit.account.read", "audit.verification.read", "identity.grant.read" -> action; case "refund.synthetic.read", "refund.synthetic.review", "refund.synthetic.destination.verify", "refund.synthetic.approve", "refund.synthetic.execute", "refund.synthetic.reconcile", "bank.synthetic.credit.verify", "bank.synthetic.credit.read", "bank.synthetic.allocate", "bank.synthetic.resolve", "bank.synthetic.correct.request", "bank.synthetic.correct.approve", "bank.claim.review", "bank.evidence.read", "bank.claim.escalate", "verification.review", "verification.evidence.read", "inventory.block.create", "inventory.read", "package.publish", "package.deactivate", "package.edit", "room.write", "venue.write" -> action; default -> throw new IllegalArgumentException("Unknown action"); };
    }
    @Transactional
    public boolean permits(UUID actor, UUID venue, String action, boolean lock) {
        if (actor == null || venue == null) return false;
        if(Set.of("inventory.read","inventory.block.create").contains(action)){
            var caller=org.springframework.security.core.context.SecurityContextHolder.getContext().getAuthentication();
            if(CredentialEpochSessions.operational(caller))return matchedOperationalGrant(actor,venue,action,lock).isPresent();
        }
        if(Set.of("operations.synthetic.read","operations.synthetic.record","operations.synthetic.assign","operations.synthetic.review","operations.synthetic.handoff.retry").contains(action)){
            var caller=org.springframework.security.core.context.SecurityContextHolder.getContext().getAuthentication();
            if(CredentialEpochSessions.operational(caller)){
                CredentialEpochSessions.operationalCredential(caller,identityStore,lock);
                var target=identityStore.operationalCredential(actor,lock);
                if(target.isEmpty()||!"STAFF".equals(target.get().accountClass())||!member(actor,venue,lock))return false;
                if(lock)jdbc.sql("SELECT grant_id FROM cinenest_identity.access_grant WHERE account_id=:a AND venue_id=:v AND permission=:p FOR UPDATE").param("a",actor).param("v",venue).param("p",action).query(UUID.class).list();
                return jdbc.sql("SELECT count(*) FROM cinenest_identity.access_grant WHERE account_id=:a AND venue_id=:v AND permission=:p AND scope_kind='VENUE' AND state='ACTIVE' AND valid_from<=clock_timestamp() AND valid_until>clock_timestamp()").param("a",actor).param("v",venue).param("p",action).query(Long.class).single()>0;
            }
        }
        String equivalent = writeEquivalent(action);
        var accounts = jdbc.sql("SELECT eligibility FROM cinenest_identity.account WHERE account_id=:actor AND synthetic=TRUE" + (lock ? " FOR UPDATE" : ""))
            .param("actor",actor).query(String.class).list();
        if (accounts.isEmpty() || !accounts.getFirst().equals("ELIGIBLE")) return false;
        // Lock first, then evaluate with a fresh statement snapshot/clock after any revocation wait.
        if (lock) jdbc.sql("SELECT grant_id FROM cinenest_identity.access_grant WHERE account_id=:actor AND venue_id=:venue ORDER BY grant_id FOR UPDATE")
            .param("actor",actor).param("venue",venue).query(UUID.class).list();
        return jdbc.sql("""
            SELECT count(*) FROM cinenest_identity.access_grant g
            WHERE g.account_id=:actor AND g.venue_id=:venue AND g.scope_kind='VENUE'
              AND g.permission IN (:permissions) AND g.state='ACTIVE'
              AND g.valid_from<=clock_timestamp() AND g.valid_until>clock_timestamp()
            """).param("actor",actor).param("venue",venue).param("permissions",action.equals("package.read")?java.util.List.of("package.read","package.edit","package.publish","package.deactivate"):java.util.List.of(action,equivalent))
            .query(Integer.class).single()>0;
    }
    @Transactional
    public Set<UUID> venues(UUID actor, String action) {
        if (actor == null) return Set.of();
        String equivalent = writeEquivalent(action);
        return new HashSet<>(jdbc.sql("""
            SELECT DISTINCT g.venue_id FROM cinenest_identity.access_grant g
            JOIN cinenest_identity.account a ON a.account_id=g.account_id
            WHERE a.account_id=:actor AND a.synthetic=TRUE AND a.eligibility='ELIGIBLE'
             AND g.scope_kind='VENUE' AND g.permission IN (:permissions) AND g.state='ACTIVE'
             AND g.valid_from<=clock_timestamp() AND g.valid_until>clock_timestamp()
            """).param("actor",actor).param("permissions",action.equals("package.read")?java.util.List.of("package.read","package.edit","package.publish","package.deactivate"):java.util.List.of(action,equivalent)).query(UUID.class).list());
    }
    @Transactional
    public java.util.Optional<MatchedGrant> matchedGrant(UUID actor, UUID venue, String permission, boolean lock) {
        if(actor==null || venue==null || !Set.of("booking.session.synthetic.read", "booking.session.synthetic.start", "booking.session.synthetic.checkout", "commercial.policy.read", "commercial.policy.edit",
            "commercial.policy.review.finance", "commercial.policy.review.legal", "commercial.policy.review.operations").contains(permission))return java.util.Optional.empty();
        if(lock && !org.springframework.transaction.support.TransactionSynchronizationManager.isActualTransactionActive())return java.util.Optional.empty();
        var authentication=org.springframework.security.core.context.SecurityContextHolder.getContext().getAuthentication();
        try {
        var binding=CredentialEpochSessions.binding(authentication);
        if(!binding.account().equals(actor))throw new CredentialEpochSessions.Denied();
        var store=new IdentityStore(jdbc);
        // Session commands acquire the account write lock before epoch checks take SHARE.
        // Concurrent exact retries must not both hold SHARE and then upgrade to UPDATE.
        if(lock && permission.startsWith("booking.session.synthetic.") && !eligible(actor,true))
            return java.util.Optional.empty();
        CredentialEpochSessions.check(authentication,store,lock);
        if(!eligible(actor,lock) || !member(actor,venue,lock))return java.util.Optional.empty();
        // Lock candidates before evaluating fresh state/clock after any revocation wait.
        if(lock)jdbc.sql("SELECT grant_id FROM cinenest_identity.access_grant WHERE account_id=:a AND venue_id=:v AND permission=:p ORDER BY grant_id FOR UPDATE")
            .param("a",actor).param("v",venue).param("p",permission).query(UUID.class).list();
        var rows=jdbc.sql("""
            SELECT a.revision AS account_revision,g.grant_id,g.revision AS grant_revision
            FROM cinenest_identity.account a JOIN cinenest_identity.access_grant g ON g.account_id=a.account_id
            WHERE a.account_id=:a AND a.synthetic=TRUE AND a.eligibility='ELIGIBLE'
             AND g.venue_id=:v AND g.scope_kind='VENUE' AND g.permission=:p AND g.state='ACTIVE'
             AND g.valid_from<=clock_timestamp() AND g.valid_until>clock_timestamp() ORDER BY g.grant_id LIMIT 1
            """).param("a",actor).param("v",venue).param("p",permission)
            .query((rs,n)->new MatchedGrant(actor,rs.getLong("account_revision"),binding.epoch(),venue,
                rs.getObject("grant_id",UUID.class),rs.getLong("grant_revision"),permission)).list();
        CredentialEpochSessions.check(authentication,store,lock);
        return rows.stream().findFirst();
        } catch(CredentialEpochSessions.Denied stale) {throw new org.springframework.security.authentication.CredentialsExpiredException("Session expired");}
    }

    @Override
    public boolean operationalPrincipal(UUID actor, boolean lock) {
        if (actor == null || (lock && !org.springframework.transaction.support.TransactionSynchronizationManager.isActualTransactionActive())) {
            return false;
        }
        try {
            return currentOperationalCredential(lock).account().equals(actor);
        } catch (CredentialEpochSessions.Denied denied) {
            return false;
        }
    }

    @Override
    public java.util.Optional<MatchedGrant> matchedOperationalGrant(
        UUID actor, UUID venue, String permission, boolean lock) {
        if (actor == null || venue == null || permission == null
            || (lock && !org.springframework.transaction.support.TransactionSynchronizationManager.isActualTransactionActive())) {
            return java.util.Optional.empty();
        }
        String accountClass = switch (permission) {
            case "commercial.policy.activate", "commercial.policy.approval.intake",
                 "bank.trusted.read", "bank.trusted.ingest", "bank.trusted.verify", "bank.trusted.allocate",
                 "bank.trusted.reconcile", "bank.trusted.evidence.read", "bank.trusted.refund.reserve", "bank.trusted.refund.review",
                 "booking.cinema.read", "inventory.read", "inventory.block.create", "guest.cinema.read", "guest.eligibility.review", "guest.cinema.admission.read", "guest.cinema.check-in", "booking.cinema.session.read", "booking.cinema.session.start", "booking.cinema.session.checkout",
                 "operations.synthetic.read", "operations.synthetic.record", "operations.synthetic.assign", "operations.synthetic.review", "operations.synthetic.handoff.retry" -> "STAFF";
            case "commercial.hold.create", "commercial.quote.issue" -> "CUSTOMER";
            default -> null;
        };
        if (accountClass == null) return java.util.Optional.empty();
        try {
            var credential = currentOperationalCredential(lock);
            if (!actor.equals(credential.account()) || !accountClass.equals(credential.accountClass())
                || !member(actor, venue, lock)) return java.util.Optional.empty();
            if (lock) {
                jdbc.sql("""
                    SELECT grant_id FROM cinenest_identity.access_grant
                    WHERE account_id = :actor AND venue_id = :venue AND permission = :permission
                    ORDER BY grant_id FOR UPDATE
                    """).param("actor", actor).param("venue", venue).param("permission", permission)
                    .query(UUID.class).list();
            }
            var grant = jdbc.sql("""
                SELECT grant_id, revision FROM cinenest_identity.access_grant
                WHERE account_id = :actor AND venue_id = :venue AND permission = :permission
                  AND scope_kind = 'VENUE' AND state = 'ACTIVE'
                  AND valid_from <= clock_timestamp() AND valid_until > clock_timestamp()
                ORDER BY grant_id LIMIT 1
                """).param("actor", actor).param("venue", venue).param("permission", permission)
                .query((row, n) -> new MatchedGrant(actor, credential.revision(), credential.epoch(), venue,
                    row.getObject("grant_id", UUID.class), row.getLong("revision"), permission)).optional();
            currentOperationalCredential(lock);
            return grant;
        } catch (CredentialEpochSessions.Denied denied) {
            return java.util.Optional.empty();
        }
    }

    private IdentityStore.OperationalCredential currentOperationalCredential(boolean lock) {
        var authentication = org.springframework.security.core.context.SecurityContextHolder.getContext().getAuthentication();
        return CredentialEpochSessions.operationalCredential(authentication, identityStore, lock);
    }
    @org.springframework.beans.factory.annotation.Value("${cinenest.identity.customer.policy-revision:}") private String bankCustomerPolicy;
    @org.springframework.beans.factory.annotation.Value("${cinenest.identity.customer.privacy-revision:}") private String bankCustomerPrivacy;
    @org.springframework.beans.factory.annotation.Value("${cinenest.identity.customer.delivery-revision:}") private String bankCustomerDelivery;
    @Override public boolean bankCustomerPrincipal(UUID actor,boolean lock){
        if(actor==null||(lock&&!org.springframework.transaction.support.TransactionSynchronizationManager.isActualTransactionActive()))return false;
        try{var authentication=org.springframework.security.core.context.SecurityContextHolder.getContext().getAuthentication();var current=CredentialEpochSessions.customerCredential(authentication,identityStore,lock);return current.account().equals(actor)&&bankCustomerCurrent(actor,lock);}catch(CredentialEpochSessions.Denied denied){return false;}
    }
    @Override public boolean bankCustomerCurrent(UUID actor,boolean lock){
        if(actor==null||bankCustomerPolicy.isBlank()||bankCustomerPrivacy.isBlank()||bankCustomerDelivery.isBlank()||(lock&&!org.springframework.transaction.support.TransactionSynchronizationManager.isActualTransactionActive()))return false;
        // Lock account before credential consistently with customer mutations and session persistence.
        if(lock)jdbc.sql("SELECT account_id FROM cinenest_identity.account WHERE account_id=:a FOR UPDATE").param("a",actor).query(UUID.class).list();
        return !jdbc.sql("SELECT c.account_id FROM cinenest_identity.customer_credential c JOIN cinenest_identity.account a USING(account_id) WHERE c.account_id=:a AND NOT a.synthetic AND a.eligibility='ELIGIBLE' AND c.state='VERIFIED' AND c.abandoned_at IS NULL AND c.policy_revision=:policy AND c.privacy_revision=:privacy AND c.delivery_revision=:delivery"+(lock?" FOR SHARE OF c":""))
            .param("a",actor).param("policy",bankCustomerPolicy).param("privacy",bankCustomerPrivacy).param("delivery",bankCustomerDelivery).query(UUID.class).list().isEmpty();
    }
    @Override public java.util.Optional<MatchedGrant> bankReviewGrant(UUID actor,UUID venue,UUID grant,long revision,boolean lock){
        if(actor==null||venue==null||grant==null||revision<0||(lock&&!org.springframework.transaction.support.TransactionSynchronizationManager.isActualTransactionActive()))return java.util.Optional.empty();
        var current=identityStore.operationalCredential(actor,lock);
        if(current.isEmpty()||!"STAFF".equals(current.get().accountClass())||!member(actor,venue,lock))return java.util.Optional.empty();
        if(lock)jdbc.sql("SELECT grant_id FROM cinenest_identity.access_grant WHERE grant_id=:g FOR UPDATE").param("g",grant).query(UUID.class).list();
        return jdbc.sql("SELECT grant_id FROM cinenest_identity.access_grant WHERE grant_id=:g AND account_id=:a AND venue_id=:v AND permission='bank.trusted.verify' AND revision=:rev AND scope_kind='VENUE' AND state='ACTIVE' AND valid_from<=clock_timestamp() AND valid_until>clock_timestamp()")
            .param("g",grant).param("a",actor).param("v",venue).param("rev",revision).query((rs,n)->new MatchedGrant(actor,current.get().revision(),current.get().epoch(),venue,grant,revision,"bank.trusted.verify")).optional();
    }

    @Override public java.util.Optional<CustomerProof> customerProof(UUID actor,boolean lock){
        if(!bankCustomerPrincipal(actor,lock))return java.util.Optional.empty();
        var credential=CredentialEpochSessions.customerCredential(org.springframework.security.core.context.SecurityContextHolder.getContext().getAuthentication(),identityStore,lock);
        return java.util.Optional.of(new CustomerProof(credential.account(),credential.epoch(),credential.revision()));
    }
    @Override public java.util.Optional<MatchedGrant> guestReviewGrant(UUID actor,UUID venue,UUID grant,long revision,boolean lock){
        if(actor==null||venue==null||grant==null||revision<0||(lock&&!org.springframework.transaction.support.TransactionSynchronizationManager.isActualTransactionActive()))return java.util.Optional.empty();
        var current=identityStore.operationalCredential(actor,lock);
        if(current.isEmpty()||!"STAFF".equals(current.get().accountClass())||!member(actor,venue,lock))return java.util.Optional.empty();
        if(lock)jdbc.sql("SELECT grant_id FROM cinenest_identity.access_grant WHERE grant_id=:g FOR UPDATE").param("g",grant).query(UUID.class).list();
        return jdbc.sql("SELECT grant_id FROM cinenest_identity.access_grant WHERE grant_id=:g AND account_id=:a AND venue_id=:v AND permission='guest.eligibility.review' AND revision=:r AND scope_kind='VENUE' AND state='ACTIVE' AND valid_from<=clock_timestamp() AND valid_until>clock_timestamp()")
          .param("g",grant).param("a",actor).param("v",venue).param("r",revision).query((rs,n)->new MatchedGrant(actor,current.get().revision(),current.get().epoch(),venue,grant,revision,"guest.eligibility.review")).optional();
    }
}
