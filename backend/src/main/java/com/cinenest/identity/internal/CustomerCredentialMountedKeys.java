package com.cinenest.identity.internal;

import java.io.IOException;
import java.nio.channels.Channels;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.*;
import org.springframework.core.env.Environment;

/** Explicit, startup-only protected mounts. Configuration references are not release authority. */
@Configuration(proxyBeanMethods=false)
@Profile("production")
@ConditionalOnProperty(name="cinenest.identity.customer.key-source",havingValue="SECRET_MANAGER_MOUNTS")
class CustomerCredentialMountedKeys {
    static final Path ROOT=Path.of("/run/secrets/cinenest-customer-keys");
    static final String PREFIX="cinenest.identity.customer.secret-mounts.";
    static final String DENIED="Protected customer key mounts unavailable";
    static final List<String> PURPOSES=List.of("encryption","lookup","commands");
    record Metadata(boolean directory,boolean regular,boolean symbolic,int uid,int mode,long size,Object identity){}
    interface Access { Metadata metadata(Path path)throws IOException; byte[] bytes(Path path)throws IOException; }
    static final class FilesAccess implements Access {
        public Metadata metadata(Path path)throws IOException {
            var b=Files.readAttributes(path,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
            int uid=(Integer)Files.getAttribute(path,"unix:uid",LinkOption.NOFOLLOW_LINKS);
            int mode=(Integer)Files.getAttribute(path,"unix:mode",LinkOption.NOFOLLOW_LINKS)&0777;
            return new Metadata(b.isDirectory(),b.isRegularFile(),b.isSymbolicLink(),uid,mode,b.size(),b.fileKey());
        }
        public byte[] bytes(Path path)throws IOException {
            try(var channel=Files.newByteChannel(path,Set.of(StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS));var in=Channels.newInputStream(channel)){
                return in.readNBytes(33);
            }
        }
    }
    @Bean CustomerCredentialConfiguration.KeySource customerCredentialMountedKeySource(Environment env){return load(env,new FilesAccess());}
    static CustomerCredentialConfiguration.KeySource load(Environment env,Access access){
        var material=new ArrayList<byte[]>(3);
        try {
            if(!Set.of(env.getActiveProfiles()).equals(Set.of("production"))
                ||!"customer".equals(env.getProperty("CINENEST_PRODUCTION_REALM"))
                ||!"SECRET_MANAGER_MOUNTS".equals(env.getProperty("cinenest.identity.customer.key-source"))
                ||!"true".equals(env.getProperty("cinenest.identity.customer.enabled")))throw new IllegalStateException();
            var refs=new ArrayList<String>(3);var names=new HashSet<String>();
            for(String purpose:PURPOSES){
                String ref=env.getRequiredProperty(PREFIX+purpose+"-reference");
                if(!ref.matches("projects/980464067041/secrets/[A-Za-z0-9_-]{1,255}/versions/[1-9][0-9]{0,18}")||!names.add(ref.split("/")[3]))throw new IllegalStateException();
                refs.add(ref);
            }
            // All ancestors are provider/root-owned, non-writable by group/others, with no symlink traversal.
            var directories=new LinkedHashSet<Path>();
            for(String purpose:PURPOSES)for(Path dir=ROOT.resolve(purpose);dir!=null;dir=dir.getParent())directories.add(dir);
            for(Path dir:directories){var m=access.metadata(dir);if(!m.directory()||m.symbolic()||m.uid()!=0||(m.mode()&0022)!=0)throw new IllegalStateException();}
            for(String purpose:PURPOSES){
                Path path=ROOT.resolve(purpose).resolve("key");var before=access.metadata(path);
                if(!before.regular()||before.symbolic()||before.uid()!=0||(before.mode()&0333)!=0||(before.mode()&0444)==0||before.size()!=32||before.identity()==null)throw new IllegalStateException();
                byte[] bytes=access.bytes(path);if(bytes==null)throw new IllegalStateException();material.add(bytes);
                var after=access.metadata(path);
                if(bytes.length!=32||!before.equals(after))throw new IllegalStateException();
            }
            String version="GSM_BUNDLE_V1_"+HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(String.join("\n",refs).getBytes(StandardCharsets.US_ASCII)));
            var keys=new CustomerCredentialConfiguration.Keys(version,material.get(0),material.get(1),material.get(2));
            // One immutable bundle per process. No automatic key rotation, env fallback or provider calls.
            return new CustomerCredentialConfiguration.KeySource(){
                public CustomerCredentialConfiguration.Keys keys(){return new CustomerCredentialConfiguration.Keys(keys.version(),keys.encryption(),keys.lookup(),keys.commands());}
                @Override public String toString(){return "MountedCustomerCredentialKeys[REDACTED]";}
            };
        }catch(Exception denied){throw new IllegalStateException(DENIED);}
        finally{for(byte[] bytes:material)Arrays.fill(bytes,(byte)0);}
    }
}
