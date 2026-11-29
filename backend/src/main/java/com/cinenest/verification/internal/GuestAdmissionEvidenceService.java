package com.cinenest.verification.internal;
import com.cinenest.verification.GuestAdmissionEvidence;
import com.cinenest.identity.ScopedAuthorization;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.beans.factory.ObjectProvider;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import java.util.*;
import java.time.*;
import java.nio.charset.StandardCharsets;
@Service
@Transactional
class GuestAdmissionEvidenceService implements GuestAdmissionEvidence {
 final JdbcClient jdbc;final ScopedAuthorization auth;final ObjectProvider<Trust> trust;final boolean enabled;
 GuestAdmissionEvidenceService(JdbcClient j,ScopedAuthorization a,ObjectProvider<Trust> t,@Value("${cinenest.booking.journey.enabled:false}")boolean enabled){jdbc=j;auth=a;trust=t;this.enabled=enabled;}
 public Map<UUID,String> current(Scope scope){
  if(!enabled)return Map.of();var provider=trust.getIfUnique();if(provider==null)return Map.of();
  var rows=jdbc.sql("SELECT DISTINCT ON (guest_id) guest_id,outcome,valid_until,qualification_only,reviewer_id,grant_id,grant_revision,source_reference FROM cinenest_verification.cinema_guest_decision WHERE booking_id=:b AND venue_id=:v AND room_id=:room AND booking_revision=:r AND roster_revision=:rr AND policy_version=:policy ORDER BY guest_id,recorded_at DESC,decision_id DESC")
   .param("b",scope.booking()).param("v",scope.venue()).param("room",scope.room()).param("r",scope.bookingRevision()).param("rr",scope.rosterRevision()).param("policy",POLICY).query().listOfRows();
  Instant now=jdbc.sql("SELECT clock_timestamp()").query((rs,n)->rs.getTimestamp(1).toInstant()).single();var out=new HashMap<UUID,String>();
  for(var row:rows){var guest=(UUID)row.get("guest_id");String reference=row.get("source_reference").toString();var source=provider.verify(reference,scope,guest);if(source.filter(e->e.reference().equals(reference)&&e.qualificationOnly()==scope.qualificationOnly()&&e.validUntil().isAfter(now)).isPresent()&&auth.guestReviewGrant((UUID)row.get("reviewer_id"),scope.venue(),(UUID)row.get("grant_id"),((Number)row.get("grant_revision")).longValue(),true).isPresent()&&row.get("qualification_only").equals(scope.qualificationOnly())&&((java.sql.Timestamp)row.get("valid_until")).toInstant().isAfter(now))out.put(guest,row.get("outcome").toString());}
  return Map.copyOf(out);
 }
 public Object review(UUID actor,Scope scope,Map<String,Object> body){
  UUID venue=scope.venue(),booking=scope.booking();
  if(!enabled)throw new IllegalStateException("Guest review not configured");
  if(!body.keySet().equals(Set.of("commandKey","guestId","bookingRevision","rosterRevision","sourceReference","outcome")))throw new IllegalArgumentException("Invalid guest decision");
  var grant=auth.matchedOperationalGrant(actor,venue,"guest.eligibility.review",true).orElseThrow(()->new SecurityException("Review denied"));
  if(!(body.get("guestId") instanceof String)||!(body.get("commandKey") instanceof String)||!(body.get("sourceReference") instanceof String)||!(body.get("outcome") instanceof String))throw new IllegalArgumentException("Guest decision strings required");
  UUID guest=UUID.fromString(body.get("guestId").toString()),key=UUID.fromString(body.get("commandKey").toString());
  if(!(body.get("bookingRevision") instanceof Integer||body.get("bookingRevision") instanceof Long)||!(body.get("rosterRevision") instanceof Integer||body.get("rosterRevision") instanceof Long))throw new IllegalArgumentException("Integral revisions required");
  if(actor.equals(scope.owner())||!scope.guests().contains(guest)||!(body.get("bookingRevision") instanceof Number r)||r.longValue()!=scope.bookingRevision()||!(body.get("rosterRevision") instanceof Number rr)||rr.longValue()!=scope.rosterRevision())throw new SecurityException("Current guest scope required");
  String reference=body.get("sourceReference").toString(),outcome=body.get("outcome").toString();if(!Set.of("ELIGIBLE","DENIED","REVOKED").contains(outcome)||reference.length()>128)throw new IllegalArgumentException("Invalid guest outcome");
  var source=trust.getIfUnique();var proof=source==null?Optional.<Evidence>empty():source.verify(reference,scope,guest);var evidence=proof.filter(e->e.reference().equals(reference)&&e.qualificationOnly()==scope.qualificationOnly()).orElseThrow(()->new IllegalStateException("Qualified guest evidence unavailable"));
  Instant now=jdbc.sql("SELECT clock_timestamp()").query((rs,n)->rs.getTimestamp(1).toInstant()).single();if(!evidence.validUntil().isAfter(now))throw new IllegalStateException("Guest evidence expired");
  String hash;try{hash=HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest((booking+":"+guest+":"+r.longValue()+":"+rr.longValue()+":"+reference+":"+outcome).getBytes(StandardCharsets.UTF_8)));}catch(java.security.NoSuchAlgorithmException e){throw new IllegalStateException(e);}
  jdbc.sql("SELECT pg_advisory_xact_lock(hashtextextended(:k,49))").param("k",actor+":"+key).query((rs,n)->true).single();
  var prior=jdbc.sql("SELECT decision_id,payload_hash FROM cinenest_verification.cinema_guest_decision WHERE reviewer_id=:a AND command_key=:k").param("a",actor).param("k",key).query().listOfRows();
  if(!prior.isEmpty()){if(!hash.equals(prior.getFirst().get("payload_hash")))throw new IllegalArgumentException("Command conflicts");return Map.of("decisionId",prior.getFirst().get("decision_id"),"replayed",true);}
  UUID id=UUID.randomUUID();auth.matchedOperationalGrant(actor,venue,"guest.eligibility.review",true).filter(g->g.equals(grant)).orElseThrow(()->new SecurityException("Review changed"));
  jdbc.sql("INSERT INTO cinenest_verification.cinema_guest_decision VALUES(:id,:g,:b,:v,:room,:r,:rr,:a,:grant,:gr,:k,:hash,:policy,:source,:outcome,:test,:until,clock_timestamp())")
   .param("id",id).param("g",guest).param("b",booking).param("v",venue).param("room",scope.room()).param("r",r.longValue()).param("rr",rr.longValue()).param("a",actor).param("grant",grant.grantId()).param("gr",grant.grantRevision()).param("k",key).param("hash",hash).param("policy",POLICY).param("source",reference).param("outcome",outcome).param("test",scope.qualificationOnly()).param("until",evidence.validUntil().atOffset(ZoneOffset.UTC)).update();
  return Map.of("decisionId",id,"outcome",outcome,"physicalEntryAuthorized",false);
 }
}
