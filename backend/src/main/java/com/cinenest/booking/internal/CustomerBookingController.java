package com.cinenest.booking.internal;
import java.security.Principal;import java.util.*;
import org.springframework.web.bind.annotation.*;
import org.springframework.http.ResponseEntity;
import org.springframework.transaction.annotation.Transactional;
@RestController
@Transactional
class CustomerBookingController {
 final CustomerBookingService cinema;
 CustomerBookingController(CustomerBookingService c){cinema=c;}
 UUID actor(Principal p){if(p==null)throw new InventoryFailure(401,"Sign-in required");return UUID.fromString(p.getName());}
 @GetMapping("/api/admin/venues/{venue}/bookings/{booking}/guest-decisions")Object csrf(Principal p,@PathVariable UUID venue,@PathVariable UUID booking,org.springframework.security.web.csrf.CsrfToken token){cinema.csrfAuthority(actor(p),venue,booking);return ok(Map.of("token",token.getToken()));}
 @PostMapping("/api/admin/venues/{venue}/bookings/{booking}/guest-decisions")Object guestReview(Principal p,@PathVariable UUID venue,@PathVariable UUID booking,@RequestBody Map<String,Object> body){return ok(cinema.reviewGuest(actor(p),venue,booking,body));}
 Object ok(Object value){return ResponseEntity.ok().header("Cache-Control","private, no-store").body(value);}
 @ExceptionHandler(InventoryFailure.class)Object rejected(InventoryFailure f){return ResponseEntity.status(f.status).header("Cache-Control","no-store").body(Map.of("message",f.getMessage()));}
 @ExceptionHandler(SecurityException.class)Object denied(){return ResponseEntity.status(403).header("Cache-Control","no-store").build();}
 @ExceptionHandler(IllegalArgumentException.class)Object invalid(){return ResponseEntity.badRequest().header("Cache-Control","no-store").build();}
 @ExceptionHandler(org.springframework.dao.DataAccessException.class)Object unavailable(){return ResponseEntity.status(503).header("Cache-Control","no-store").build();}

 /** Customer booking reads must not depend on enabling the legacy synthetic ledger. */
 @RestController
 @org.springframework.boot.autoconfigure.condition.ConditionalOnExpression("${cinenest.booking.journey.enabled:false} and !${cinenest.bank.ledger.enabled:false}")
 static class CustomerReadsController {
  final CustomerBookingService cinema;
  CustomerReadsController(CustomerBookingService cinema){this.cinema=cinema;}
  UUID actor(Principal principal){if(principal==null)throw new InventoryFailure(401,"Sign-in required");return UUID.fromString(principal.getName());}
  @GetMapping("/api/bookings") Object history(Principal principal,@RequestParam(defaultValue="0")int page,@RequestParam(defaultValue="10")int size){return ResponseEntity.ok().header("Cache-Control","private, no-store").body(cinema.customerHistory(actor(principal),page,size));}
  @GetMapping("/api/bookings/{booking}") Object detail(Principal principal,@PathVariable UUID booking){return ResponseEntity.ok().header("Cache-Control","private, no-store").body(cinema.customerRead(actor(principal),booking));}
  @ExceptionHandler(com.cinenest.booking.BookingAccess.CustomerReads.Refused.class) Object refused(com.cinenest.booking.BookingAccess.CustomerReads.Refused failure){return ResponseEntity.status(failure.status).header("Cache-Control","no-store").body(Map.of("message","Booking unavailable"));}
  @ExceptionHandler(InventoryFailure.class) Object rejected(InventoryFailure failure){return ResponseEntity.status(failure.status).header("Cache-Control","no-store").body(Map.of("message","Booking unavailable"));}
  @ExceptionHandler(org.springframework.dao.DataAccessException.class) Object unavailable(){return ResponseEntity.status(503).header("Cache-Control","no-store").build();}
 }
}
