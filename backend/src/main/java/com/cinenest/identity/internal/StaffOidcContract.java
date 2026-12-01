package com.cinenest.identity.internal;

import java.net.URI;
import java.util.Set;
import org.springframework.core.env.Environment;
import org.springframework.core.env.Profiles;

/** Native staff OIDC routing only; configuration references do not appoint staff or approve a provider. */
final class StaffOidcContract {
    static final String DENIED="Staff sign-in unavailable";
    static boolean enabled(Environment env){return env.getProperty("cinenest.identity.staff-oidc.enabled",Boolean.class,false);}
    static String redirect(Environment env){
        try {
            if(!enabled(env)||!env.getProperty("cinenest.identity.operational-enabled",Boolean.class,false))throw new IllegalArgumentException();
            for(String flag:Set.of("cinenest.identity.customer.enabled","cinenest.identity.manual.enabled","cinenest.identity.google.enabled","cinenest.identity.facebook.enabled"))
                if(env.getProperty(flag,Boolean.class,false))throw new IllegalArgumentException();
            String mode=env.getRequiredProperty("cinenest.identity.staff-oidc.mode");
            boolean test=mode.equals("CONTRACT_TEST")&&env.acceptsProfiles(Profiles.of("staff-oidc-qualification"))&&!env.acceptsProfiles(Profiles.of("production"));
            if(!test&&!mode.equals("CONFIGURED"))throw new IllegalArgumentException();
            if(!env.getRequiredProperty("cinenest.identity.staff-oidc.approval-reference").matches("[A-Za-z0-9._:/-]{1,160}"))throw new IllegalArgumentException();
            if(env.getRequiredProperty("cinenest.identity.client-id").isBlank()||env.getRequiredProperty("cinenest.identity.client-secret").isBlank())throw new IllegalArgumentException();
            if(!test&&!env.getRequiredProperty("cinenest.identity.staff-oidc.client-secret-reference").matches("projects/[0-9]+/secrets/[A-Za-z0-9_-]+/versions/[1-9][0-9]*"))throw new IllegalArgumentException();
            URI publicOrigin=URI.create(env.getRequiredProperty("cinenest.identity.staff-oidc.public-origin"));
            if(!"https".equals(publicOrigin.getScheme())||publicOrigin.getHost()==null||publicOrigin.getUserInfo()!=null||publicOrigin.getRawQuery()!=null||publicOrigin.getFragment()!=null||!Set.of("","/").contains(publicOrigin.getPath())||(!test&&publicOrigin.getPort()!=-1))throw new IllegalArgumentException();
            if(test&&!Set.of("localhost","127.0.0.1","[::1]").contains(publicOrigin.getHost()))throw new IllegalArgumentException();
            if(!test&&Set.of("localhost","127.0.0.1","[::1]").contains(publicOrigin.getHost()))throw new IllegalArgumentException();
            URI issuer=URI.create(env.getRequiredProperty("cinenest.identity.issuer"));
            boolean loopback=test&&"http".equals(issuer.getScheme())&&Set.of("localhost","127.0.0.1","[::1]").contains(issuer.getHost());
            if((!loopback&&!"https".equals(issuer.getScheme()))||issuer.getHost()==null||issuer.getUserInfo()!=null||issuer.getQuery()!=null||issuer.getFragment()!=null)throw new IllegalArgumentException();
            for(String property:Set.of("authorization-uri","token-uri","jwk-set-uri")){
                URI endpoint=URI.create(env.getRequiredProperty("cinenest.identity."+property));
                if(!endpoint.getScheme().equals(issuer.getScheme())||!endpoint.getHost().equals(issuer.getHost())||endpoint.getPort()!=issuer.getPort()||endpoint.getUserInfo()!=null||endpoint.getQuery()!=null||endpoint.getFragment()!=null)throw new IllegalArgumentException();
            }
            return publicOrigin.resolve("/login/oauth2/code/cinenest").toString();
        }catch(RuntimeException failure){throw new IllegalStateException(DENIED);}
    }
}
