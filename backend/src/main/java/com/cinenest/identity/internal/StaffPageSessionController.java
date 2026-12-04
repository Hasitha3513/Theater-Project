package com.cinenest.identity.internal;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.core.env.Environment;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

/** Minimal server-verified Staff presentation eligibility; not venue permission or an identity DTO. */
@RestController
@ConditionalOnProperty(name = "cinenest.identity.enabled", havingValue = "true")
class StaffPageSessionController {
    private final IdentityStore store;
    private final Environment environment;
    StaffPageSessionController(IdentityStore store, Environment environment) {
        this.store = store;
        this.environment = environment;
    }
    @GetMapping("/api/session/staff")
    ResponseEntity<Void> verify(Authentication authentication) {
        try {
            StaffOidcContract.redirect(environment);
            if (!CredentialEpochSessions.operational(authentication)) return result(403);
            var credential = CredentialEpochSessions.operationalCredential(authentication, store, false);
            return result("STAFF".equals(credential.accountClass()) ? 204 : 403);
        } catch (CredentialEpochSessions.Denied rejected) {
            return result(403);
        } catch (RuntimeException unavailable) {
            return result(503);
        }
    }
    private static ResponseEntity<Void> result(int status) {
        return ResponseEntity.status(status).header("Cache-Control", "private, no-store").build();
    }
}
