package com.cinenest.foundation.internal;

import com.cinenest.foundation.DeferredWakeups;
import java.net.http.HttpClient;
import java.time.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import org.springframework.security.oauth2.jwt.Jwt;
import static org.assertj.core.api.Assertions.*;
import static org.mockito.Mockito.*;

class DeferredWorkSecurityTest {
 static final String ORIGIN="https://cinenest-123.us-east1.run.app",EMAIL="queue-worker@project-cinenest.iam.gserviceaccount.com";
 static Jwt jwt(String issuer,List<String> audience,String email,boolean verified){return Jwt.withTokenValue("not-a-credential").header("alg","RS256").issuer(issuer).subject("123456").audience(audience).claim("email",email).claim("email_verified",verified).issuedAt(Instant.now().minusSeconds(1)).expiresAt(Instant.now().plusSeconds(60)).build();}
 @Test void exactServiceClaims(){assertThat(DeferredWorkSecurity.claims(jwt("https://accounts.google.com",List.of(ORIGIN),EMAIL,true),ORIGIN,EMAIL)).isTrue();}
 @Test void wrongAudience(){assertThat(DeferredWorkSecurity.claims(jwt("https://accounts.google.com",List.of("https://other.example"),EMAIL,true),ORIGIN,EMAIL)).isFalse();}
 @Test void extraAudience(){assertThat(DeferredWorkSecurity.claims(jwt("https://accounts.google.com",List.of(ORIGIN,"https://other.example"),EMAIL,true),ORIGIN,EMAIL)).isFalse();}
 @Test void wrongIssuer(){assertThat(DeferredWorkSecurity.claims(jwt("https://attacker.example",List.of(ORIGIN),EMAIL,true),ORIGIN,EMAIL)).isFalse();}
 @Test void wrongIdentity(){assertThat(DeferredWorkSecurity.claims(jwt("https://accounts.google.com",List.of(ORIGIN),"attacker@example.org",true),ORIGIN,EMAIL)).isFalse();}
 @Test void unverifiedIdentity(){assertThat(DeferredWorkSecurity.claims(jwt("https://accounts.google.com",List.of(ORIGIN),EMAIL,false),ORIGIN,EMAIL)).isFalse();}
 @Test void duplicateOwner(){var h=mock(DeferredWakeups.Handler.class);when(h.owner()).thenReturn(DeferredWakeups.Owner.BOOKING);assertThatThrownBy(()->new DeferredWorkSecurity.Endpoint(List.of(h,h))).isInstanceOf(IllegalStateException.class);}
 @Test void missingOwner(){assertThat(new DeferredWorkSecurity.Endpoint(List.of()).execute("booking",UUID.randomUUID()).getStatusCode().value()).isEqualTo(503);}
 @Test void retryNotAcknowledged(){var h=mock(DeferredWakeups.Handler.class);when(h.owner()).thenReturn(DeferredWakeups.Owner.BOOKING);when(h.execute(any())).thenReturn(DeferredWakeups.Outcome.RETRY);assertThat(new DeferredWorkSecurity.Endpoint(List.of(h)).execute("booking",UUID.randomUUID()).getStatusCode().value()).isEqualTo(503);}
 @Test void quarantineStopsAutomaticDelivery(){var h=mock(DeferredWakeups.Handler.class);when(h.owner()).thenReturn(DeferredWakeups.Owner.IDENTITY);when(h.execute(any())).thenReturn(DeferredWakeups.Outcome.QUARANTINED);assertThat(new DeferredWorkSecurity.Endpoint(List.of(h)).execute("identity",UUID.randomUUID()).getStatusCode().value()).isEqualTo(204);}
 @Test void onlyLiveFenceCanFinish(){Instant t=Instant.now();var l=new DeferredWakeups.Lease(UUID.randomUUID(),1,1,t.plusSeconds(1),t.plusSeconds(60));assertThat(l.permits(1,t)).isTrue();assertThat(l.permits(2,t)).isFalse();assertThat(l.permits(1,t.plusSeconds(1))).isFalse();}
 @Test void reclaimIncrementsFence(){Instant t=Instant.now();var l=new DeferredWakeups.Lease(UUID.randomUUID(),1,1,t,t.plusSeconds(60)).reclaim(t,Duration.ofSeconds(10));assertThat(l.fence()).isEqualTo(2);assertThat(l.attempts()).isEqualTo(2);}
 @Test void noLiveLeaseSteal(){Instant t=Instant.now();var l=new DeferredWakeups.Lease(UUID.randomUUID(),1,1,t.plusSeconds(1),t.plusSeconds(60));assertThatThrownBy(()->l.reclaim(t,Duration.ofSeconds(10))).isInstanceOf(IllegalStateException.class);}
 @Test void boundedAttempts(){Instant t=Instant.now();var l=new DeferredWakeups.Lease(UUID.randomUUID(),1,5,t,t.plusSeconds(60));assertThatThrownBy(()->l.reclaim(t,Duration.ofSeconds(10))).isInstanceOf(IllegalStateException.class);}
 @Test void deadlineNotExtended(){Instant t=Instant.now();var l=new DeferredWakeups.Lease(UUID.randomUUID(),1,1,t,t.plusSeconds(5)).reclaim(t,Duration.ofSeconds(10));assertThat(l.until()).isEqualTo(t.plusSeconds(5));}
 @Test void wrongRegionDeniedBeforeNetwork(){var client=mock(HttpClient.class);assertThatThrownBy(()->new GoogleTaskWakeupGateway(client,Clock.systemUTC(),"projects/project-cinenest/locations/europe-west1/queues/work",ORIGIN,EMAIL)).isInstanceOf(IllegalStateException.class);verifyNoInteractions(client);}
 @Test void wrongOriginDeniedBeforeNetwork(){var client=mock(HttpClient.class);assertThatThrownBy(()->new GoogleTaskWakeupGateway(client,Clock.systemUTC(),"projects/project-cinenest/locations/us-east1/queues/work","http://localhost",EMAIL)).isInstanceOf(IllegalStateException.class);verifyNoInteractions(client);}
 @Test void prematureTaskDeniedBeforeCredentialAccess(){var client=mock(HttpClient.class);Instant t=Instant.now();var a=new GoogleTaskWakeupGateway(client,Clock.fixed(t,ZoneOffset.UTC),"projects/project-cinenest/locations/us-east1/queues/work",ORIGIN,EMAIL);assertThatThrownBy(()->a.reserve(new DeferredWakeups.Intent(DeferredWakeups.Owner.IDENTITY,UUID.randomUUID(),t))).isInstanceOf(IllegalStateException.class);verifyNoInteractions(client);}
 @Test void missingExpiryDenied(){var token=Jwt.withTokenValue("not-a-credential").header("alg","RS256").issuer("https://accounts.google.com").subject("123").audience(List.of(ORIGIN)).claim("email",EMAIL).claim("email_verified",true).issuedAt(Instant.now()).build();assertThat(DeferredWorkSecurity.claims(token,ORIGIN,EMAIL)).isFalse();}
 @Test void expiredTokenDenied(){var token=Jwt.withTokenValue("not-a-credential").header("alg","RS256").issuer("https://accounts.google.com").subject("123").audience(List.of(ORIGIN)).claim("email",EMAIL).claim("email_verified",true).issuedAt(Instant.now().minusSeconds(300)).expiresAt(Instant.now().minusSeconds(1)).build();assertThat(DeferredWorkSecurity.claims(token,ORIGIN,EMAIL)).isFalse();}
 @Test void missingReconcilerCannotAcknowledgeWork(){var h=mock(DeferredWakeups.Handler.class);when(h.owner()).thenReturn(DeferredWakeups.Owner.IDENTITY);assertThat(new DeferredWorkSecurity.Endpoint(List.of(h)).reconcile("identity").getStatusCode().value()).isEqualTo(503);}

}
