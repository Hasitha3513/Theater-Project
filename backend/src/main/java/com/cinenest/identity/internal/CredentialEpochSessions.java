package com.cinenest.identity.internal;

import java.io.Serializable;
import java.sql.Connection;
import java.util.*;
import java.util.function.Consumer;
import jakarta.servlet.*;
import jakarta.servlet.http.*;
import org.aopalliance.intercept.MethodInvocation;
import org.springframework.aop.framework.ProxyFactory;
import org.springframework.beans.factory.ObjectProvider;
import org.springframework.beans.factory.config.BeanPostProcessor;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContext;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.web.context.HttpSessionSecurityContextRepository;
import org.springframework.session.Session;
import org.springframework.session.SessionRepository;
import org.springframework.session.jdbc.JdbcIndexedSessionRepository;
import org.springframework.session.jdbc.config.annotation.web.http.JdbcHttpSessionConfiguration;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;
import org.springframework.web.filter.OncePerRequestFilter;

/** Existing Spring Session only. No epoch cache, principal deletion shortcut or bearer auth. */
final class CredentialEpochSessions {
    static final String KEY=HttpSessionSecurityContextRepository.SPRING_SECURITY_CONTEXT_KEY;
    record Binding(UUID account,long epoch) implements Serializable {
        private static final long serialVersionUID=1L;
        Binding {if(account==null||epoch<0)throw new Denied();}
    }
    static final class Denied extends RuntimeException {Denied(){super("Identity session unavailable");}}
    private record Access(Session session,Consumer<Session> save) {}
    private static final ThreadLocal<Access> CURRENT=new ThreadLocal<>();
    static Authentication authentication(UUID account,long epoch) {
        var result=UsernamePasswordAuthenticationToken.authenticated(account.toString(),null,List.of());
        result.setDetails(new Binding(account,epoch));return result;
    }
    private record CustomerBinding(UUID account, long epoch) implements Serializable {
        private static final long serialVersionUID = 1L;
        CustomerBinding { if (account == null || epoch < 0) throw new Denied(); }
    }

    static Authentication customerAuthentication(UUID account, long epoch) {
        var auth = UsernamePasswordAuthenticationToken.authenticated(account.toString(), null, List.of());
        auth.setDetails(new CustomerBinding(account, epoch));
        return auth;
    }

    static boolean customer(Authentication auth) {
        return auth != null && auth.isAuthenticated() && auth.getDetails() instanceof CustomerBinding binding
            && binding.account().toString().equals(auth.getName());
    }

    static IdentityStore.CustomerCredential customerCredential(Authentication auth, IdentityStore store, boolean lock) {
        if (!customer(auth)) throw new Denied();
        var binding = (CustomerBinding) auth.getDetails();
        var credential = store.customerCredential(binding.account(), lock).orElseThrow(Denied::new);
        if (credential.epoch() != binding.epoch()) throw new Denied();
        return credential;
    }

    private record OperationalBinding(UUID account, String issuer, String subject, long epoch)
        implements Serializable {
        private static final long serialVersionUID = 1L;
    }

    static Authentication operationalAuthentication(IdentityStore.OperationalCredential credential) {
        var auth = UsernamePasswordAuthenticationToken.authenticated(credential.account().toString(), null, List.of());
        auth.setDetails(new OperationalBinding(credential.account(), credential.issuer(), credential.subject(),
            credential.epoch()));
        return auth;
    }

    static boolean operational(Authentication auth) {
        return auth != null && auth.isAuthenticated() && auth.getDetails() instanceof OperationalBinding binding
            && binding.account().toString().equals(auth.getName());
    }

    static IdentityStore.OperationalCredential operationalCredential(Authentication auth, IdentityStore store, boolean lock) {
        if (!operational(auth)) throw new Denied();
        var binding = (OperationalBinding) auth.getDetails();
        var credential = store.operationalCredential(binding.account(), lock).orElseThrow(Denied::new);
        if (credential.epoch() != binding.epoch() || !credential.issuer().equals(binding.issuer())
            || !credential.subject().equals(binding.subject())) throw new Denied();
        return credential;
    }

    static Binding binding(Authentication authentication) {
        if(authentication==null||!authentication.isAuthenticated()||!(authentication.getDetails() instanceof Binding b)
                || !b.account().toString().equals(authentication.getName()))throw new Denied();
        return b;
    }
    static void check(Authentication authentication,IdentityStore store,boolean lock) {
        if (store.customerMode() && !customer(authentication)) throw new Denied();
        if (customer(authentication)) {
            customerCredential(authentication, store, lock);
            return;
        }
        if (operational(authentication)) {
            operationalCredential(authentication, store, lock);
            return;
        }
        var b=binding(authentication);if(store.credentialEpoch(b.account(),lock)!=b.epoch())throw new Denied();
    }
    static HttpSessionSecurityContextRepository contexts() {
        return new HttpSessionSecurityContextRepository(){
            @Override public void saveContext(SecurityContext context,HttpServletRequest request,HttpServletResponse response) {
                var a=context.getAuthentication();
                // Provider authentication is transient; only the existing success handler's
                // locally associated, epoch-bound principal may enter durable application state.
                if(a instanceof org.springframework.security.oauth2.client.authentication.OAuth2AuthenticationToken)return;
                if(a!=null&&a.isAuthenticated()&&!operational(a)&&!customer(a))binding(a);
                super.saveContext(context,request,response);
                if(a!=null&&a.isAuthenticated()) {
                    var session=request.getSession(false);var access=CURRENT.get();
                    if(session==null||access==null||!session.getId().equals(access.session().getId()))throw new Denied();
                    access.save().accept(access.session()); // Persist before reporting authentication success.
                }
            }
        };
    }
    static OncePerRequestFilter requests(IdentityStore store) {
        return new OncePerRequestFilter(){
            @Override protected void doFilterInternal(HttpServletRequest request,HttpServletResponse response,FilterChain chain)throws java.io.IOException,ServletException {
                try {
                    var a=SecurityContextHolder.getContext().getAuthentication();
                    if(a!=null&&a.isAuthenticated()&&!(a instanceof org.springframework.security.authentication.AnonymousAuthenticationToken)) {
                        try {check(a,store,false);}
                        catch(RuntimeException denied){SecurityContextHolder.clearContext();var s=request.getSession(false);if(s!=null)s.invalidate();response.setHeader("Cache-Control","no-store");response.setStatus(401);return;}
                    }
                    if (customer(a) && !customerRoute(request.getMethod(), request.getServletPath(), a)) {
                        store.audit(UUID.fromString(a.getName()), null, "HTTP_DENIAL", false);
                        response.setHeader("Cache-Control", "no-store");
                        response.setStatus(403);
                        return;
                    }
                    if (operational(a) && !operationalRoute(request.getMethod(), request.getServletPath())) {
                        response.setHeader("Cache-Control", "no-store");
                        response.setStatus(403);
                        return;
                    }
                    chain.doFilter(request,response);
                } finally {clear();}
            }
        };
    }
    static boolean customerRoute(String method, String path, Authentication auth) {
        if (!customer(auth)) return false;
        return switch (method) {
            case "GET" -> customerJourneyRoute(method,path) || bankCustomerRoute(method,path) || path.equals("/api/accounts/me") || path.equals("/api/session/csrf")
                || path.equals("/api/auth/csrf") || path.equals("/api/accounts/" + auth.getName());
            case "POST" -> customerJourneyRoute(method,path) || bankCustomerRoute(method,path) || Set.of("/api/session/logout", "/api/auth/registrations", "/api/auth/email-verifications",
                "/api/auth/login", "/api/auth/recovery-requests", "/api/auth/recoveries").contains(path);
            default -> false;
        };
    }

    static boolean operationalRoute(String method, String path) {
        return switch (method) {
            case "GET" -> staffRoomBlockRoute(method,path) || staffCinemaRoute(method,path) || bankStaffRoute(method,path) || path.equals("/api/session/staff") || path.equals("/api/accounts/me") || path.equals("/api/session/csrf")
                || path.matches("/api/catalog/(?:banners|venues|rooms(?:/[a-f0-9-]{36})?)")
                || path.matches("/api/venues/[a-f0-9-]{36}/packages(?:/[a-f0-9-]{36})?")
                || path.matches("/api/rooms/[a-f0-9-]{36}/availability(?:/calendar)?")
                || path.matches("/api/holds/[a-f0-9-]{36}") || activationPath(path);
            case "POST" -> staffRoomBlockRoute(method,path) || staffCinemaRoute(method,path) || bankStaffRoute(method,path) || path.equals("/api/session/logout") || path.equals("/api/holds")
                || path.equals("/api/commercial-quotes") || path.matches("/api/holds/[a-f0-9-]{36}/release")
                || activationPath(path);
            default -> false;
        };
    }

    private static boolean staffRoomBlockRoute(String method,String path){
        String id="[a-fA-F0-9]{8}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{12}",base="/api/admin/venues/"+id+"/rooms/"+id+"/blocks";
        return method.equals("GET")&&path.matches(base+"(?:/"+id+")?")
            ||method.equals("POST")&&path.matches(base);
    }

    static boolean customerJourneyRoute(String method,String path){
        String id="[a-fA-F0-9]{8}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{12}";
        return method.equals("GET")&&(path.matches("/api/catalog/(?:banners|venues|rooms(?:/"+id+")?)")
            ||path.matches("/api/venues/"+id+"/packages(?:/"+id+")?")
            ||path.matches("/api/rooms/"+id+"/availability(?:/calendar)?")
            ||path.matches("/api/holds/"+id)||path.matches("/api/bookings(?:/"+id+"(?:/guest-roster)?)?"))
            ||method.equals("POST")&&(path.equals("/api/holds")||path.equals("/api/commercial-quotes")
            ||path.matches("/api/holds/"+id+"/release")||path.matches("/api/bookings/"+id+"/guest-roster(?:/companions)?"));
    }
    private static boolean bankCustomerRoute(String method,String path){
        String id="[a-fA-F0-9]{8}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{12}";
        return method.equals("GET")&&(path.equals("/api/bank/trusted/csrf")||path.matches("/api/bank/trusted/requests(?:/"+id+")?")||path.matches("/api/bank/trusted/venues/"+id+"/quotes/"+id+""))
            ||method.equals("POST")&&(path.matches("/api/bank/trusted/venues/"+id+"/requests")||path.matches("/api/bank/trusted/requests/"+id+"/claims"));
    }
    static boolean staffCinemaRoute(String method,String path){
        String id="[a-fA-F0-9]{8}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{12}",base="/api/admin/venues/"+id;
        return method.equals("GET")&&(path.matches(base+"/bookings(?:/"+id+"(?:/(?:guest-roster|guest-admission|guest-check-in|guest-decisions|operations/cases|session(?:/cleaning-handoff/"+id+")?))?)?")||path.matches(base+"/operations/cases(?:/"+id+")?"))
            ||method.equals("POST")&&(path.matches(base+"/bookings/"+id+"/(?:guest-decisions|guest-check-in|session/(?:starts|checkouts|cleaning-handoff))")||path.matches(base+"/operations/cases(?:/"+id+"/(?:assignments|acknowledgements|checklist|completion-assertions|exceptions|exception-resolutions|reviews))?"));
    }
    private static boolean bankStaffRoute(String method,String path){
        String id="[a-fA-F0-9]{8}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{12}",base="/api/admin/venues/"+id+"/bank/trusted/";
        return method.equals("GET")&&path.matches(base+"(?:csrf|finance|requests(?:/"+id+"(?:/claims/"+id+"/receipt)?)?)")
            ||method.equals("POST")&&path.matches(base+"(?:credits|requests/"+id+"/(?:reviews|allocations)|credits/"+id+"/(?:events|refunds)|refunds/"+id+"/reviews)");
    }
    private static boolean activationPath(String path) {
        return path.matches("/api/admin/venues/[a-f0-9-]{36}/commercial-policies/[a-f0-9-]{36}/activation");
    }

    static void clear(){CURRENT.remove();}
    static TransactionTemplate transaction(PlatformTransactionManager manager) {
        var tx=new TransactionTemplate(manager);tx.setIsolationLevel(Connection.TRANSACTION_READ_COMMITTED);
        tx.setPropagationBehavior(org.springframework.transaction.TransactionDefinition.PROPAGATION_REQUIRED);return tx;
    }
    static BeanPostProcessor infrastructure(ObjectProvider<PlatformTransactionManager> managers,ObjectProvider<IdentityStore> stores,ObjectProvider<JdbcClient> clients) {
        return new BeanPostProcessor(){
            TransactionTemplate tx;
            TransactionTemplate tx(){if(tx==null)tx=transaction(managers.getObject());return tx;}
            @Override public Object postProcessAfterInitialization(Object bean,String name) {
                if(bean instanceof JdbcHttpSessionConfiguration config)config.setTransactionOperations(tx());
                if(!(bean instanceof JdbcIndexedSessionRepository))return bean;
                var proxy=new ProxyFactory(bean);proxy.setProxyTargetClass(true);
                var advice=new RepositoryGuard(stores.getObject(),clients.getObject(),tx());
                proxy.addAdvice(advice);Object wrapped=proxy.getProxy();advice.repository=(SessionRepository<Session>)(SessionRepository<?>)wrapped;return wrapped;
            }
        };
    }
    /** Tracks only actual delegate-created/loaded Session objects, never client session flags. */
    static final class RepositoryGuard implements org.aopalliance.intercept.MethodInterceptor {
        final IdentityStore store;final JdbcClient jdbc;final TransactionTemplate tx;
        final Map<Session,String> persisted=Collections.synchronizedMap(new WeakHashMap<>());
        SessionRepository<Session> repository;
        RepositoryGuard(IdentityStore store,JdbcClient jdbc,TransactionTemplate tx){this.store=store;this.jdbc=jdbc;this.tx=tx;}
        @Override public Object invoke(MethodInvocation invocation)throws Throwable {
            String method=invocation.getMethod().getName();
            if(method.equals("save")&&invocation.getArguments().length==1&&invocation.getArguments()[0] instanceof Session session) {
                synchronized(session){return tx.execute(status->{
                    if(!persisted.containsKey(session))throw new Denied();
                    var context=session.<Object>getAttribute(KEY);
                    if(context instanceof SecurityContext security&&security.getAuthentication()!=null&&security.getAuthentication().isAuthenticated())check(security.getAuthentication(),store,true);
                    String previous=persisted.get(session);
                    if(previous!=null && !existing(previous))throw new Denied();
                    Object result=proceed(invocation);persisted.put(session,session.getId());return result;
                });}
            }
            if(method.equals("createSession")||method.equals("findById")) {
                Object result=proceed(invocation);
                if(result instanceof Session session) {
                    persisted.put(session,method.equals("createSession")?null:session.getId());
                    CURRENT.set(new Access(session,s->repository.save(s)));
                }
                return result;
            }
            // Existing principal-index lookups are not an authentication path. Register real
            // returned objects so any later save is still subject to the same guard.
            Object result=proceed(invocation);
            if(method.equals("findByIndexNameAndIndexValue")&&result instanceof Map<?,?> map)
                for(Object value:map.values())if(value instanceof Session s)persisted.put(s,s.getId());
            return result;
        }
        boolean existing(String id) {
            return jdbc.sql("SELECT session_id FROM cinenest_identity.http_session WHERE session_id=:id AND expiry_time>floor(extract(epoch FROM clock_timestamp())*1000) FOR UPDATE")
                .param("id",id).query(String.class).list().size()==1;
        }
        Object proceed(MethodInvocation invocation) {
            try{return invocation.proceed();}catch(RuntimeException e){throw e;}catch(Throwable e){throw new Denied();}
        }
    }
}
