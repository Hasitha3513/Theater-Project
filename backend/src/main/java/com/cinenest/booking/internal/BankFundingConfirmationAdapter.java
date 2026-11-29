package com.cinenest.booking.internal;
import com.cinenest.booking.*;import com.cinenest.identity.ScopedAuthorization;import java.util.*;import org.springframework.jdbc.core.simple.JdbcClient;import org.springframework.stereotype.Component;import org.springframework.transaction.support.TransactionSynchronizationManager;
@Component
class BankFundingConfirmationAdapter implements BankFundingConfirmation {
 private final JdbcClient jdbc;private final com.cinenest.rooms.InventoryConstraints rooms;private final ScopedAuthorization auth;private final InventoryRepository inventory;private final BankFundingConfirmation.TermsVerifier terms;
 BankFundingConfirmationAdapter(JdbcClient j,com.cinenest.rooms.InventoryConstraints h,ScopedAuthorization a,InventoryRepository i,BankFundingConfirmation.TermsVerifier terms){jdbc=j;rooms=h;auth=a;inventory=i;this.terms=terms;}
 public Optional<UUID> forRequest(UUID r){return jdbc.sql("SELECT booking_id FROM cinenest_booking.trusted_bank_booking WHERE request_id=:r").param("r",r).query(UUID.class).optional();}
 public boolean entitled(BankFundingConfirmation.Terms t){
  if(!TransactionSynchronizationManager.isActualTransactionActive())throw new IllegalStateException("Caller transaction required");
  var found=inventory.hold(t.hold());if(found.isEmpty()||!found.get().owner().equals(t.owner())||!found.get().venue().equals(t.venue()))return false;
  rooms.lock(t.venue());var h=inventory.hold(t.hold()).orElseThrow();
  if(h.revision()!=t.holdRevision()||!h.state().equals("ACTIVE")||!h.expires().isAfter(inventory.now())||!h.start().isAfter(inventory.now()))return false;
  try{var facts=rooms.inspect(h.room()).orElseThrow();var candidate=InventoryRules.candidate(facts,h.start(),Math.toIntExact(java.time.Duration.between(h.start(),h.end()).toMinutes()),h.guests());return h.timezone().equals(facts.timezone())&&h.configuration().equals(facts.configuration())&&candidate.blockedUntil().equals(h.until());}catch(RuntimeException invalid){return false;}
 }
 public UUID confirm(Funding f){
  if(!TransactionSynchronizationManager.isActualTransactionActive())throw new IllegalStateException("Caller transaction required");var t=f.terms();
  if(!terms.current(t)||f.allocator().equals(t.owner())||auth.matchedOperationalGrant(f.allocator(),t.venue(),"bank.trusted.allocate",true).isEmpty()||!entitled(t))throw new BankRequestHolds.Rejected();
  var prior=forRequest(f.request());if(prior.isPresent())return prior.get();UUID id=UUID.randomUUID();
  jdbc.sql("INSERT INTO cinenest_booking.trusted_bank_booking VALUES(:id,:r,:o,:v,:h,:t,:q,:rev,:hash,:amount,:currency,CAST(:snapshot AS jsonb),:test,clock_timestamp(),:key)").param("id",id).param("r",f.request()).param("o",t.owner()).param("v",t.venue()).param("h",t.hold()).param("t",t.id()).param("q",t.quote()).param("rev",t.quoteRevision()).param("hash",t.hash()).param("amount",t.amount()).param("currency",t.currency()).param("snapshot",com.nimbusds.jose.util.JSONObjectUtils.toJSONString(t.snapshot())).param("test",t.qualificationOnly()).param("key",f.command()).update();
  if(jdbc.sql("UPDATE cinenest_booking.reservation_hold SET state='CONSUMED',revision=revision+1 WHERE hold_id=:h AND state='ACTIVE' AND revision=:rev AND expires_at>clock_timestamp()").param("h",t.hold()).param("rev",t.holdRevision()).update()!=1)throw new BankRequestHolds.Rejected();
  if(jdbc.sql("UPDATE cinenest_booking.inventory_block SET kind='CONFIRMED',revision=revision+1 WHERE block_id=(SELECT block_id FROM cinenest_booking.reservation_hold WHERE hold_id=:h) AND blocking AND kind='HOLD'").param("h",t.hold()).update()!=1)throw new BankRequestHolds.Rejected();
  inventory.audit(f.allocator(),t.hold(),"TRUSTED_BANK_CONFIRM","ACTIVE","CONSUMED");return id;
 }
}
