package com.cinenest.foundation.internal;

import com.cinenest.foundation.DeferredWakeups;
import jakarta.servlet.*;
import jakarta.servlet.http.*;
import java.io.IOException;
import java.util.*;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.*;
import org.springframework.core.annotation.Order;
import org.springframework.core.env.Environment;
import org.springframework.http.ResponseEntity;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.oauth2.jwt.*;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.authentication.AnonymousAuthenticationFilter;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.filter.OncePerRequestFilter;

/** Internal service-token boundary. Task headers, user cookies and caller-selected audiences confer no authority. */
@Configuration(proxyBeanMethods=false)
@ConditionalOnProperty(name="cinenest.deferred.enabled",havingValue="true")
class DeferredWorkSecurity {
    static boolean claims(Jwt jwt,String audience,String email) {
        java.time.Instant now=java.time.Instant.now();
        return jwt.getExpiresAt()!=null&&jwt.getExpiresAt().isAfter(now)&&jwt.getIssuedAt()!=null
            &&!jwt.getIssuedAt().isAfter(now.plusSeconds(60))&&jwt.getExpiresAt().isAfter(jwt.getIssuedAt())
            &&java.time.Duration.between(jwt.getIssuedAt(),jwt.getExpiresAt()).getSeconds()<=3660
            &&jwt.getIssuer()!=null&&Set.of("https://accounts.google.com","accounts.google.com").contains(jwt.getIssuer().toString())
            &&jwt.getAudience().equals(List.of(audience))&&email.equals(jwt.getClaimAsString("email"))
            &&Boolean.TRUE.equals(jwt.getClaim("email_verified"))&&jwt.getSubject()!=null&&!jwt.getSubject().isBlank();
    }
    @Bean @Order(-10)
    SecurityFilterChain deferredBoundary(HttpSecurity http,Environment env)throws Exception {
        String audience=env.getRequiredProperty("CINENEST_TASK_ORIGIN"),email=env.getRequiredProperty("CINENEST_TASK_IDENTITY");
        JwtDecoder decoder=NimbusJwtDecoder.withJwkSetUri("https://www.googleapis.com/oauth2/v3/certs").build();
        var filter=new OncePerRequestFilter(){
            protected void doFilterInternal(HttpServletRequest request,HttpServletResponse response,FilterChain chain)throws ServletException,IOException {
                SecurityContextHolder.clearContext();
                try {
                    String value=request.getHeader("Authorization");
                    if(!"POST".equals(request.getMethod())||value==null||!value.startsWith("Bearer ")||value.length()>16384)throw new IllegalArgumentException();
                    Jwt jwt=decoder.decode(value.substring(7));if(!claims(jwt,audience,email))throw new IllegalArgumentException();
                    var context=SecurityContextHolder.createEmptyContext();context.setAuthentication(new UsernamePasswordAuthenticationToken(jwt.getSubject(),null,List.of(new SimpleGrantedAuthority("TASK"))));SecurityContextHolder.setContext(context);
                }catch(RuntimeException denied){response.setStatus(401);response.setHeader("Cache-Control","no-store");return;}
                try{chain.doFilter(request,response);}finally{SecurityContextHolder.clearContext();}
            }
        };
        return http.securityMatcher("/internal/tasks/**").sessionManagement(s->s.sessionCreationPolicy(org.springframework.security.config.http.SessionCreationPolicy.STATELESS))
            .csrf(c->c.disable()).requestCache(c->c.disable()).securityContext(c->c.requireExplicitSave(true))
            .addFilterBefore(filter,AnonymousAuthenticationFilter.class).authorizeHttpRequests(r->r.anyRequest().hasAuthority("TASK")).build();
    }
    @RestController
    @ConditionalOnProperty(name="cinenest.deferred.enabled",havingValue="true")
    static class Endpoint {
        private final Map<DeferredWakeups.Owner,DeferredWakeups.Handler> handlers;
        Endpoint(List<DeferredWakeups.Handler> supplied){var map=new EnumMap<DeferredWakeups.Owner,DeferredWakeups.Handler>(DeferredWakeups.Owner.class);for(var handler:supplied)if(map.put(handler.owner(),handler)!=null)throw new IllegalStateException("Duplicate work owner");handlers=Map.copyOf(map);}
        @PostMapping("/internal/tasks/{owner}/reconcile")
        ResponseEntity<Void> reconcile(@PathVariable String owner){
            try{var handler=handlers.get(DeferredWakeups.Owner.valueOf(owner.toUpperCase(Locale.ROOT)));if(handler==null)return ResponseEntity.status(503).build();
                return ResponseEntity.status(handler.reconcile()==DeferredWakeups.Outcome.COMPLETE?204:503).header("Cache-Control","no-store").build();
            }catch(IllegalArgumentException invalid){return ResponseEntity.notFound().build();}
        }
        @PostMapping("/internal/tasks/{owner}/{id}")
        ResponseEntity<Void> execute(@PathVariable String owner,@PathVariable UUID id){
            try{var handler=handlers.get(DeferredWakeups.Owner.valueOf(owner.toUpperCase(Locale.ROOT)));if(handler==null)return ResponseEntity.status(503).build();
                var result=handler.execute(id);return ResponseEntity.status(result==DeferredWakeups.Outcome.COMPLETE||result==DeferredWakeups.Outcome.QUARANTINED?204:503).header("Cache-Control","no-store").build();
            }catch(IllegalArgumentException invalid){return ResponseEntity.notFound().build();}
        }
    }
}
