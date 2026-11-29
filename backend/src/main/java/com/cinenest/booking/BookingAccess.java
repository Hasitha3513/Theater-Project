package com.cinenest.booking;
import java.time.Instant;import java.util.*;
/** Authoritative purchased context. Caller transaction required; never an ACTIVE hold decision. */
public interface BookingAccess {
 record Context(UUID booking,UUID request,UUID owner,UUID venue,UUID room,UUID quote,long revision,long amount,String currency,Instant start,Instant end,String timezone){}
 interface CustomerReads {
  final class Refused extends RuntimeException {public final int status;public Refused(int s){super("Booking unavailable");status=s;}}
  boolean supportsCustomer(UUID actor);Object customerHistory(UUID actor,int page,int size);Object customerRead(UUID actor,UUID booking);
 }
 Optional<Context> lock(UUID booking);
 boolean amendmentPending(UUID booking);
 boolean extensionPending(UUID booking);
 default boolean pendingChange(UUID booking){return amendmentPending(booking)||extensionPending(booking);}
}
