package com.cinenest.notifications.internal;

import com.cinenest.foundation.DeferredWakeups;
import com.cinenest.foundation.DeferredWakeups.*;
import java.time.*;
import java.util.*;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Component;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.*;

/** notifications owns its intent table, transactions and business dispatch. No foreign persistence is accessed. */
@Component
@ConditionalOnProperty(name="cinenest.deferred.enabled",havingValue="true")
final class NotificationDeferredWork implements DeferredWakeups.Handler {
    private final JdbcClient jdbc;private final TransactionTemplate tx;private final DeferredWakeups gateway;
    private final org.springframework.beans.factory.ObjectProvider<NotificationService> service;
    private final org.springframework.beans.factory.ObjectProvider<NotificationRepository> repositories;private final org.springframework.beans.factory.ObjectProvider<NotificationCapture> captures;
    NotificationDeferredWork(JdbcClient jdbc,PlatformTransactionManager manager,DeferredWakeups gateway,org.springframework.beans.factory.ObjectProvider<NotificationService> service,org.springframework.beans.factory.ObjectProvider<NotificationRepository> repositories,org.springframework.beans.factory.ObjectProvider<NotificationCapture> captures) {
        this.repositories=repositories;this.captures=captures;
        this.jdbc=jdbc;this.tx=new TransactionTemplate(manager);tx.setTimeout(8);this.gateway=gateway;this.service=service;
    }
    public Owner owner(){return Owner.NOTIFICATIONS;}
    void schedule(UUID target,Instant due) {
        if(!TransactionSynchronizationManager.isActualTransactionActive())throw new IllegalStateException("Owning transaction required");
        Instant now=jdbc.sql("SELECT clock_timestamp()").query(Instant.class).single();
        if(due.isBefore(now.plusSeconds(35)))due=now.plusSeconds(35);
        UUID id=UUID.randomUUID();
        jdbc.sql("INSERT INTO cinenest_notifications.deferred_wakeup(intent_id,target_id,kind,due_at,deadline,next_delivery_at) VALUES(:id,:target,'RESOLVE',:due,:deadline,LEAST(:due,clock_timestamp()+interval '27 days'))")
            .param("id",id).param("target",target).param("due",java.sql.Timestamp.from(due)).param("deadline",java.sql.Timestamp.from(due.plusSeconds(900))).update();
        gateway.reserve(new Intent(owner(),id,due));
    }
    public Outcome execute(UUID id) {
        // Long-horizon work is re-reserved in bounded provider-sized chunks under the owner's row lock.
        Outcome future=tx.execute(status->{
            var due=jdbc.sql("UPDATE cinenest_notifications.deferred_wakeup SET next_delivery_at=LEAST(due_at,clock_timestamp()+interval '27 days') WHERE intent_id=:id AND state='PENDING' AND due_at>clock_timestamp()+interval '60 seconds' AND next_delivery_at<=clock_timestamp()+interval '5 seconds' RETURNING due_at")
                .param("id",id).query(Instant.class).optional();
            if(due.isPresent()){gateway.reserve(new Intent(owner(),id,due.get()));return Outcome.COMPLETE;}
            return null;
        });
        if(future!=null)return future;
        var claim=tx.execute(status->jdbc.sql("UPDATE cinenest_notifications.deferred_wakeup SET state='LEASED',fence=fence+1,attempts=attempts+1,lease_until=LEAST(clock_timestamp()+interval '45 seconds',deadline) WHERE intent_id=:id AND state IN ('PENDING','LEASED') AND due_at<=clock_timestamp() AND deadline>clock_timestamp() AND attempts<5 AND (lease_until IS NULL OR lease_until<=clock_timestamp()) RETURNING target_id,fence,attempts")
            .param("id",id).query((r,n)->new Claim(r.getObject(1,UUID.class),r.getLong(2),r.getInt(3))).optional());
        if(claim==null||claim.isEmpty())return tx.execute(status->{
            jdbc.sql("UPDATE cinenest_notifications.deferred_wakeup SET state='QUARANTINED',lease_until=NULL WHERE intent_id=:id AND state IN ('PENDING','LEASED') AND (deadline<=clock_timestamp() OR (attempts>=5 AND lease_until<=clock_timestamp()))").param("id",id).update();
            return jdbc.sql("SELECT CASE WHEN state='PENDING' AND due_at>clock_timestamp()+interval '60 seconds' AND next_delivery_at>clock_timestamp()+interval '5 seconds' THEN 'DONE' ELSE state END FROM cinenest_notifications.deferred_wakeup WHERE intent_id=:id").param("id",id).query(String.class).optional()
                .map(state->state.equals("DONE")?Outcome.COMPLETE:state.equals("QUARANTINED")?Outcome.QUARANTINED:Outcome.RETRY).orElse(Outcome.RETRY);
        });
        Outcome outcome;
        try{outcome=dispatch(claim.get().target());}catch(RuntimeException failure){outcome=Outcome.RETRY;}
        if(outcome==Outcome.RETRY&&claim.get().attempts()>=5)outcome=Outcome.QUARANTINED;
        Outcome settled=outcome;
        int changed=tx.execute(status->jdbc.sql("UPDATE cinenest_notifications.deferred_wakeup SET state=:state,lease_until=NULL WHERE intent_id=:id AND state='LEASED' AND fence=:fence AND lease_until>clock_timestamp() AND deadline>clock_timestamp()")
            .param("state",settled==Outcome.COMPLETE?"DONE":settled==Outcome.QUARANTINED?"QUARANTINED":"PENDING").param("id",id).param("fence",claim.get().fence()).update());
        return changed==1?outcome:Outcome.RETRY;
    }
    public Outcome reconcile(){
        var due=tx.execute(status->jdbc.sql("SELECT intent_id FROM cinenest_notifications.deferred_wakeup WHERE state IN ('PENDING','LEASED') AND (due_at<=clock_timestamp() OR next_delivery_at<=clock_timestamp()) ORDER BY LEAST(due_at,next_delivery_at),intent_id LIMIT 4").query(UUID.class).list());
        Outcome result=Outcome.COMPLETE;for(UUID id:due)if(execute(id)==Outcome.RETRY)result=Outcome.RETRY;
        return result;
    }
    private Outcome dispatch(UUID target){service.getObject().resolve();
        var repo=repositories.getObject();var capture=captures.getObject();boolean uncertain=false;
        for(UUID operation:repo.pending()) {
            var row=service.getObject().claim(operation);if(row.isEmpty())continue;
            var result=capture.capture((UUID)row.get("operation_id"),((Number)row.get("fence")).longValue(),row.get("fixture").toString());
            service.getObject().finish(row,result.outcome(),result.evidence());
            if(result.outcome().equals("DELIVERY_UNKNOWN"))uncertain=true;
        }
        return uncertain?Outcome.QUARANTINED:repo.pending().isEmpty()?Outcome.COMPLETE:Outcome.RETRY;
    }
    private record Claim(UUID target,long fence,int attempts){}
}
