package com.cinenest.booking.internal;

import java.time.*;
import java.util.*;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

@Repository
class JdbcStaffBookingReadStore implements StaffBookingReadStore {
 private final JdbcCinemaJourneyRepository cinema;
 private final com.cinenest.identity.ScopedAuthorization identity;
 private final JdbcClient jdbc;
 JdbcStaffBookingReadStore(JdbcClient jdbc){this(jdbc,null,null);}
 @org.springframework.beans.factory.annotation.Autowired JdbcStaffBookingReadStore(JdbcClient jdbc,JdbcCinemaJourneyRepository cinema,com.cinenest.identity.ScopedAuthorization identity){this.jdbc=jdbc;this.cinema=cinema;this.identity=identity;}
 private static final String SELECT="""
 SELECT b.booking_id,b.venue_id,b.state,r.revision,
 (r.snapshot->>'roomId')::uuid AS room_id,
 (r.snapshot->>'sessionStart')::timestamptz AS scheduled_start,
 (r.snapshot->>'sessionEnd')::timestamptz AS scheduled_end,
 r.snapshot->>'timezone' AS timezone,r.snapshot->'package'->>'name' AS package_name,
 (r.snapshot->>'guests')::integer AS guests
 FROM cinenest_booking.booking b
 JOIN LATERAL (SELECT revision,snapshot FROM cinenest_booking.booking_revision
   WHERE booking_id=b.booking_id ORDER BY revision DESC LIMIT 1) r ON TRUE
 WHERE b.venue_id=:venue
 """;
 private Item item(java.sql.ResultSet row,int n)throws java.sql.SQLException{
  String state=row.getString("state"),zone=row.getString("timezone"),name=row.getString("package_name");
  int guests=row.getInt("guests");long revision=row.getLong("revision");
  if(!Set.of("SIMULATED_CONFIRMED","SIMULATED_CANCELLED").contains(state)||guests<1||revision<1||name==null)throw new IllegalStateException("Invalid purchased context");
  ZoneId.of(zone);
  return new Item(row.getObject("booking_id",UUID.class),row.getObject("venue_id",UUID.class),row.getObject("room_id",UUID.class),revision,state,row.getTimestamp("scheduled_start").toInstant(),row.getTimestamp("scheduled_end").toInstant(),zone,name,guests,true,false);
 }
 private Item cinemaItem(JdbcCinemaJourneyRepository.Purchase p){var b=p.context();return new Item(b.booking(),b.venue(),b.room(),b.revision(),"CONFIRMED",b.start(),b.end(),b.timezone(),p.packageName(),p.guests(),p.qualificationOnly(),!p.qualificationOnly());}
 public List<Item> list(Query q){
  var authentication=org.springframework.security.core.context.SecurityContextHolder.getContext().getAuthentication();
  if(cinema!=null&&authentication!=null&&identity!=null&&identity.operationalPrincipal(UUID.fromString(authentication.getName()),false)){
   var ids=jdbc.sql("SELECT b.booking_id FROM cinenest_booking.trusted_bank_booking b JOIN cinenest_booking.reservation_hold h USING(hold_id) JOIN cinenest_booking.inventory_block i USING(block_id) WHERE b.venue_id=:v"+(q.reference()==null?"":" AND b.booking_id=:b")+(q.from()==null?"":" AND i.session_start>=:from AND i.session_start<:to")+" ORDER BY i.session_start DESC,b.booking_id DESC LIMIT :s OFFSET :p").param("v",q.venue()).param("s",q.size()+1).param("p",q.page()*q.size());
   if(q.reference()!=null)ids=ids.param("b",q.reference());if(q.from()!=null)ids=ids.param("from",q.from().atOffset(ZoneOffset.UTC)).param("to",q.to().atOffset(ZoneOffset.UTC));
   return ids.query(UUID.class).list().stream().map(id->cinemaItem(cinema.find(id,false).orElseThrow())).toList();
  }

  String sql=SELECT;
  if(q.reference()!=null)sql+=" AND b.booking_id=:reference";
  if(q.from()!=null)sql+=" AND (r.snapshot->>'sessionStart')::timestamptz>=:from AND (r.snapshot->>'sessionStart')::timestamptz<:to";
  sql+=" ORDER BY scheduled_start DESC,b.booking_id DESC LIMIT :limit OFFSET :offset";
  var request=jdbc.sql(sql).param("venue",q.venue()).param("limit",q.size()+1).param("offset",q.page()*q.size());
  if(q.reference()!=null)request=request.param("reference",q.reference());
  if(q.from()!=null)request=request.param("from",StaffBookingReadRules.databaseBoundary(q.from()).atOffset(ZoneOffset.UTC)).param("to",StaffBookingReadRules.databaseBoundary(q.to()).atOffset(ZoneOffset.UTC));
  return request.query(this::item).list();
 }
 public Optional<Item> detail(UUID venue,UUID booking){if(cinema!=null){var p=cinema.find(booking,false).filter(x->x.context().venue().equals(venue));if(p.isPresent())return p.map(this::cinemaItem);}return jdbc.sql(SELECT+" AND b.booking_id=:booking").param("venue",venue).param("booking",booking).query(this::item).optional();}
 public Instant now(){return jdbc.sql("SELECT clock_timestamp()").query((rs,n)->rs.getTimestamp(1).toInstant()).single();}
 public void audit(UUID actor,UUID venue,UUID booking,String action,String outcome,String reason,UUID correlation){
  jdbc.sql("INSERT INTO cinenest_booking.staff_booking_read_audit(event_id,actor_id,venue_id,requested_booking_id,action,outcome,reason_code,correlation_id) VALUES(:id,:actor,:venue,:booking,:action,:outcome,:reason,:correlation)")
   .param("id",UUID.randomUUID()).param("actor",actor,java.sql.Types.OTHER).param("venue",venue,java.sql.Types.OTHER).param("booking",booking,java.sql.Types.OTHER).param("action",action).param("outcome",outcome).param("reason",reason).param("correlation",correlation).update();
 }
}
