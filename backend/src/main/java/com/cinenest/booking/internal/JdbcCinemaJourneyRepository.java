package com.cinenest.booking.internal;

import java.time.*;
import java.util.*;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;
import com.cinenest.booking.BookingAccess;

/** Booking-owned read model over the actual funded aggregate. Never creates a legacy booking. */
@Repository
class JdbcCinemaJourneyRepository {
 final JdbcClient jdbc;
 JdbcCinemaJourneyRepository(JdbcClient jdbc){this.jdbc=jdbc;}
 public JdbcClient client(){return jdbc;}
 record Purchase(BookingAccess.Context context,int guests,String packageName,Map<String,Object> snapshot,boolean qualificationOnly){}
 static final String PURCHASE="SELECT b.*,h.guests,h.timezone,i.room_id,i.session_start,i.session_end FROM cinenest_booking.trusted_bank_booking b JOIN cinenest_booking.reservation_hold h USING(hold_id) JOIN cinenest_booking.inventory_block i USING(block_id)";
 Optional<Purchase> find(UUID booking,boolean lock){
  return jdbc.sql(PURCHASE+" WHERE b.booking_id=:b"+(lock?" FOR UPDATE OF b":"")).param("b",booking).query((rs,n)->{
   try{
    var snapshot=com.nimbusds.jose.util.JSONObjectUtils.parse(rs.getString("snapshot"));
    Object pkg=snapshot.get("package");String name=pkg instanceof Map<?,?> map?Objects.toString(map.get("name"),"Purchased package"):"Purchased package";
    return new Purchase(new BookingAccess.Context(booking,rs.getObject("request_id",UUID.class),rs.getObject("owner_id",UUID.class),rs.getObject("venue_id",UUID.class),rs.getObject("room_id",UUID.class),rs.getObject("quote_id",UUID.class),rs.getLong("quote_revision"),rs.getLong("amount_minor"),rs.getString("currency"),rs.getTimestamp("session_start").toInstant(),rs.getTimestamp("session_end").toInstant(),rs.getString("timezone")),rs.getInt("guests"),name,snapshot,rs.getBoolean("qualification_only"));
   }catch(java.text.ParseException invalid){throw new IllegalStateException("Invalid purchased context");}
  }).optional();
 }
 Instant now(){return jdbc.sql("SELECT clock_timestamp()").query((rs,n)->rs.getTimestamp(1).toInstant()).single();}
 List<UUID> owned(UUID actor,int page,int size){return jdbc.sql("SELECT booking_id FROM cinenest_booking.trusted_bank_booking WHERE owner_id=:a ORDER BY confirmed_at DESC,booking_id DESC LIMIT :s OFFSET :p").param("a",actor).param("s",size+1).param("p",page*size).query(UUID.class).list();}
 Optional<Long> roster(UUID booking){return jdbc.sql("SELECT revision FROM cinenest_booking.cinema_roster WHERE booking_id=:b FOR UPDATE").param("b",booking).query(Long.class).optional();}
 List<Map<String,String>> guests(UUID booking){return jdbc.sql("SELECT guest_id,kind,label FROM cinenest_booking.cinema_guest WHERE booking_id=:b ORDER BY CASE kind WHEN 'BOOKER' THEN 0 ELSE 1 END,created_at,guest_id").param("b",booking).query((rs,n)->Map.of("id",rs.getString(1),"kind",rs.getString(2),"label",rs.getString(3),"status","UNVERIFIED")).list();}
 void audit(UUID actor,UUID booking,String action){jdbc.sql("INSERT INTO cinenest_booking.cinema_audit VALUES(:e,:a,:b,:x,clock_timestamp())").param("e",UUID.randomUUID()).param("a",actor).param("b",booking).param("x",action).update();}
 void lockKey(UUID actor,UUID key){jdbc.sql("SELECT pg_advisory_xact_lock(hashtextextended(:key,48))").param("key",actor+":"+key).query((rs,n)->true).single();}
 boolean replay(UUID actor,UUID key,UUID booking,String action,String hash){var prior=jdbc.sql("SELECT booking_id,action,payload_hash FROM cinenest_booking.cinema_command WHERE actor_id=:a AND command_key=:k").param("a",actor).param("k",key).query().listOfRows();if(prior.isEmpty())return false;var p=prior.getFirst();if(!booking.equals(p.get("booking_id"))||!action.equals(p.get("action"))||!hash.equals(p.get("payload_hash")))throw new InventoryFailure(409,"Command key conflicts");return true;}
 void remember(UUID actor,UUID key,UUID booking,String action,String hash){jdbc.sql("INSERT INTO cinenest_booking.cinema_command(actor_id,command_key,booking_id,action,payload_hash) VALUES(:a,:k,:b,:x,:h)").param("a",actor).param("k",key).param("b",booking).param("x",action).param("h",hash).update();}
}
