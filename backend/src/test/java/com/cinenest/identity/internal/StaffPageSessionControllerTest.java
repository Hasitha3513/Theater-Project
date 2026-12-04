package com.cinenest.identity.internal;

import java.util.Optional;
import java.util.UUID;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.springframework.core.env.Environment;
import org.springframework.mock.env.MockEnvironment;
import org.springframework.security.core.Authentication;
import static org.assertj.core.api.Assertions.*;
import static org.mockito.Mockito.*;

class StaffPageSessionControllerTest {
    final IdentityStore store = mock(IdentityStore.class);
    final UUID id = UUID.fromString("00000000-0000-4000-8000-000000000001");
    final Environment env = new StaffOidcContractTest().configured();
    final StaffPageSessionController controller = new StaffPageSessionController(store, env);
    IdentityStore.OperationalCredential credential(String type, long epoch) {
        return new IdentityStore.OperationalCredential(id, "https://issuer.example.invalid", "synthetic-subject", epoch, 1, type);
    }
    Authentication staff() { return CredentialEpochSessions.operationalAuthentication(credential("STAFF", 1)); }
    @AfterEach void noUnexpectedIdentityWrite() { verifyNoMoreInteractions(store); }
    @Test void validStaffGetsNoIdentityOrTokenBody() {
        when(store.operationalCredential(id, false)).thenReturn(Optional.of(credential("STAFF", 1)));
        var response = controller.verify(staff());
        assertThat(response.getStatusCode().value()).isEqualTo(204);
        assertThat(response.getBody()).isNull();
        assertThat(response.getHeaders().getCacheControl()).isEqualTo("private, no-store");
        verify(store).operationalCredential(id, false);
    }
    @Test void anonymousDeniedWithoutQuery() { assertThat(controller.verify(null).getStatusCode().value()).isEqualTo(403); }
    @Test void customerDeniedWithoutQuery() { assertThat(controller.verify(CredentialEpochSessions.customerAuthentication(id, 1)).getStatusCode().value()).isEqualTo(403); }
    @Test void syntheticBindingDeniedWithoutQuery() { assertThat(controller.verify(CredentialEpochSessions.authentication(id, 1)).getStatusCode().value()).isEqualTo(403); }
    @Test void nonStaffOperationalClassDenied() {
        when(store.operationalCredential(id, false)).thenReturn(Optional.of(credential("CUSTOMER", 1)));
        assertThat(controller.verify(staff()).getStatusCode().value()).isEqualTo(403);verify(store).operationalCredential(id, false);
    }
    @Test void revokedExpiredOrMissingLiveCredentialDenied() {
        when(store.operationalCredential(id, false)).thenReturn(Optional.empty());
        assertThat(controller.verify(staff()).getStatusCode().value()).isEqualTo(403);verify(store).operationalCredential(id, false);
    }
    @Test void rotatedCredentialRejectsOldSessionEpoch() {
        when(store.operationalCredential(id, false)).thenReturn(Optional.of(credential("STAFF", 2)));
        assertThat(controller.verify(staff()).getStatusCode().value()).isEqualTo(403);verify(store).operationalCredential(id, false);
    }
    @Test void changedIssuerBindingRejected() {
        var value = new IdentityStore.OperationalCredential(id, "https://other.invalid", "synthetic-subject", 1, 1, "STAFF");
        when(store.operationalCredential(id, false)).thenReturn(Optional.of(value));
        assertThat(controller.verify(staff()).getStatusCode().value()).isEqualTo(403);verify(store).operationalCredential(id, false);
    }
    @Test void databaseFailureIsSanitizedAndFailClosed() {
        when(store.operationalCredential(id, false)).thenThrow(new IllegalStateException("SYNTHETIC_PRIVATE_DIAGNOSTIC"));
        var response = controller.verify(staff());assertThat(response.getStatusCode().value()).isEqualTo(503);assertThat(response.getBody()).isNull();verify(store).operationalCredential(id, false);
    }
    @Test void disabledOrUnconfiguredStaffRealmFailsClosed() {
        assertThat(new StaffPageSessionController(store, new MockEnvironment()).verify(staff()).getStatusCode().value()).isEqualTo(503);
    }
    @Test void customerRouteCannotUseStaffAttestation() {
        assertThat(CredentialEpochSessions.customerRoute("GET", "/api/session/staff", CredentialEpochSessions.customerAuthentication(id,1))).isFalse();
        assertThat(CredentialEpochSessions.operationalRoute("GET", "/api/session/staff")).isTrue();
        assertThat(CredentialEpochSessions.operationalRoute("POST", "/api/session/staff")).isFalse();
    }
    @Test void validStaffDoesNotRequireUnrelatedVenueGrant() {
        when(store.operationalCredential(id, false)).thenReturn(Optional.of(credential("STAFF", 1)));
        assertThat(controller.verify(staff()).getStatusCode().value()).isEqualTo(204);verify(store).operationalCredential(id, false);
        // Presentation eligibility grants no venue permissions; existing per-operation policies remain authoritative.
    }
}
