package com.cinenest.foundation.internal;

import com.cinenest.foundation.DeferredWakeups;
import com.nimbusds.jose.util.JSONObjectUtils;
import java.net.URI;
import java.net.http.*;
import java.nio.charset.StandardCharsets;
import java.time.*;
import java.util.*;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.core.env.Environment;
import org.springframework.stereotype.Component;

/** Keyless fixed-origin Cloud Tasks adapter. No business payload, credentials or response bodies are logged. */
@Component
@ConditionalOnProperty(name="cinenest.deferred.enabled",havingValue="true")
final class GoogleTaskWakeupGateway implements DeferredWakeups {
    private final HttpClient client;private final Clock clock;private final String queue,origin,identity;
    @org.springframework.beans.factory.annotation.Autowired
    GoogleTaskWakeupGateway(Environment env) {
        this(HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(2)).followRedirects(HttpClient.Redirect.NEVER).build(),Clock.systemUTC(),
            env.getRequiredProperty("CINENEST_TASK_QUEUE"),env.getRequiredProperty("CINENEST_TASK_ORIGIN"),env.getRequiredProperty("CINENEST_TASK_IDENTITY"));
    }
    GoogleTaskWakeupGateway(HttpClient client,Clock clock,String queue,String origin,String identity) {
        this.client=client;this.clock=clock;this.queue=queue;this.origin=origin;this.identity=identity;
        if(!queue.matches("projects/[a-z][a-z0-9-]{4,61}[a-z0-9]/locations/us-east1/queues/[A-Za-z0-9_-]{1,100}")
            ||!origin.matches("https://[a-z0-9-]+(?:-[a-z0-9]+)?\\.us-east1\\.run\\.app")
            ||!identity.matches("[a-z][a-z0-9-]{4,28}[a-z0-9]@[a-z][a-z0-9-]{4,61}[a-z0-9]\\.iam\\.gserviceaccount\\.com"))throw unavailable();
        if(!identity.endsWith("@"+queue.split("/")[1]+".iam.gserviceaccount.com"))throw unavailable();
    }
    public void reserve(Intent intent) {
        Instant now=clock.instant();if(intent.due().isBefore(now.plusSeconds(15)))throw unavailable();
        try {
            var metadata=HttpRequest.newBuilder(URI.create("http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token"))
                .timeout(Duration.ofSeconds(2)).header("Metadata-Flavor","Google").GET().build();
            var credentials=client.send(metadata,HttpResponse.BodyHandlers.ofString(StandardCharsets.UTF_8));
            if(credentials.statusCode()!=200||credentials.body().length()>16384)throw unavailable();
            Object raw=JSONObjectUtils.parse(credentials.body()).get("access_token");
            if(!(raw instanceof String token)||!token.matches("[A-Za-z0-9._~-]{20,8192}"))throw unavailable();
            var request=Map.of("httpMethod","POST","url",origin+intent.path(),"oidcToken",Map.of("serviceAccountEmail",identity,"audience",origin),
                "headers",Map.of("Content-Type","application/json"),"body",Base64.getEncoder().encodeToString("{}".getBytes(StandardCharsets.UTF_8)));
            var task=Map.of("name",queue+"/tasks/"+intent.id()+"-"+UUID.randomUUID(),"scheduleTime",(intent.due().isAfter(now.plus(Duration.ofDays(27)))?now.plus(Duration.ofDays(27)):intent.due()).toString(),"dispatchDeadline","60s","httpRequest",request);
            var response=client.send(HttpRequest.newBuilder(URI.create("https://cloudtasks.googleapis.com/v2/"+queue+"/tasks"))
                .timeout(Duration.ofSeconds(4)).header("Authorization","Bearer "+token).header("Content-Type","application/json")
                .POST(HttpRequest.BodyPublishers.ofString(JSONObjectUtils.toJSONString(Map.of("task",task)))).build(),HttpResponse.BodyHandlers.discarding());
            // ALREADY_EXISTS can be a tombstone from a completed/deleted task. It is never accepted as enqueue proof.
            if(response.statusCode()!=200)throw unavailable();
        }catch(InterruptedException interrupted){Thread.currentThread().interrupt();throw unavailable();}
        catch(Exception failure){throw unavailable();}
    }
    private static IllegalStateException unavailable(){return new IllegalStateException("Deferred transport unavailable");}
}
