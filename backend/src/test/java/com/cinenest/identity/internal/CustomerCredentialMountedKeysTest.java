package com.cinenest.identity.internal;

import java.io.IOException;
import java.nio.file.*;
import java.util.*;
import org.junit.jupiter.api.Test;
import org.springframework.mock.env.MockEnvironment;
import static org.assertj.core.api.Assertions.*;

class CustomerCredentialMountedKeysTest {
    static final class Fake implements CustomerCredentialMountedKeys.Access {
        final Map<Path,CustomerCredentialMountedKeys.Metadata> meta=new HashMap<>();
        final Map<Path,byte[]> values=new HashMap<>();
        final List<byte[]> returned=new ArrayList<>();int reads;boolean ioFailure,identityChanged;
        Fake(){
            int n=1;for(String purpose:CustomerCredentialMountedKeys.PURPOSES){
                Path file=path(purpose);for(Path p=file.getParent();p!=null;p=p.getParent())meta.put(p,dir());
                meta.put(file,new CustomerCredentialMountedKeys.Metadata(false,true,false,0,0444,32,purpose));byte[] data=new byte[32];Arrays.fill(data,(byte)n++);values.put(file,data);
            }
        }
        static Path path(String purpose){return CustomerCredentialMountedKeys.ROOT.resolve(purpose).resolve("key");}
        static CustomerCredentialMountedKeys.Metadata dir(){return new CustomerCredentialMountedKeys.Metadata(true,false,false,0,0755,0,"dir");}
        public CustomerCredentialMountedKeys.Metadata metadata(Path p)throws IOException{
            if(ioFailure)throw new IOException("SYNTHETIC_SECRET_MUST_NOT_ESCAPE");var m=meta.get(p);if(m==null)throw new IOException();
            if(identityChanged&&reads>0&&values.containsKey(p))return new CustomerCredentialMountedKeys.Metadata(m.directory(),m.regular(),m.symbolic(),m.uid(),m.mode(),m.size(),"changed");return m;
        }
        public byte[] bytes(Path p){reads++;var b=values.get(p).clone();returned.add(b);return b;}
        void file(String purpose,boolean regular,boolean symlink,int uid,int mode,long size,Object key){meta.put(path(purpose),new CustomerCredentialMountedKeys.Metadata(false,regular,symlink,uid,mode,size,key));}
    }
    static MockEnvironment env(){
        var e=new MockEnvironment();e.setActiveProfiles("production");e.setProperty("CINENEST_PRODUCTION_REALM","customer");e.setProperty("cinenest.identity.customer.key-source","SECRET_MANAGER_MOUNTS");e.setProperty("cinenest.identity.customer.enabled","true");
        for(String p:CustomerCredentialMountedKeys.PURPOSES)e.setProperty(CustomerCredentialMountedKeys.PREFIX+p+"-reference","projects/980464067041/secrets/customer_"+p+"/versions/1");return e;
    }
    static void denied(MockEnvironment e,Fake f){assertThatThrownBy(()->CustomerCredentialMountedKeys.load(e,f)).isInstanceOf(IllegalStateException.class).hasMessage(CustomerCredentialMountedKeys.DENIED).hasNoCause();}
    @Test void selectedProductionCustomerBundleLoadsOnceWithDefensiveCopies(){var f=new Fake();var source=CustomerCredentialMountedKeys.load(env(),f);assertThat(f.reads).isEqualTo(3);var k=source.keys();assertThat(k.version()).startsWith("GSM_BUNDLE_V1_");k.encryption()[0]=99;assertThat(source.keys().encryption()[0]).isEqualTo((byte)1);assertThat(f.reads).isEqualTo(3);assertThat(source.toString()).isEqualTo("MountedCustomerCredentialKeys[REDACTED]");assertThat(k.toString()).isEqualTo("CustomerCredentialKeys[REDACTED]");}
    @Test void temporaryMaterialIsClearedAfterSuccess(){var f=new Fake();CustomerCredentialMountedKeys.load(env(),f);for(var b:f.returned)assertThat(b).containsOnly((byte)0);}
    @Test void stableReferenceBundleHasStableVersion(){assertThat(CustomerCredentialMountedKeys.load(env(),new Fake()).keys().version()).isEqualTo(CustomerCredentialMountedKeys.load(env(),new Fake()).keys().version());}
    @Test void changedNumericReferenceChangesVersionWithoutAutomaticRotation(){var e=env();e.setProperty(CustomerCredentialMountedKeys.PREFIX+"lookup-reference","projects/980464067041/secrets/customer_lookup/versions/2");assertThat(CustomerCredentialMountedKeys.load(e,new Fake()).keys().version()).isNotEqualTo(CustomerCredentialMountedKeys.load(env(),new Fake()).keys().version());}
    @Test void missingSelectionCannotReadFiles(){var e=env();e.setProperty("cinenest.identity.customer.key-source","DISABLED");var f=new Fake();denied(e,f);assertThat(f.reads).isZero();}
    @Test void staffRealmCannotReadCustomerKeys(){var e=env();e.setProperty("CINENEST_PRODUCTION_REALM","staff");var f=new Fake();denied(e,f);assertThat(f.reads).isZero();}
    @Test void disabledCustomerCannotReadKeys(){var e=env();e.setProperty("cinenest.identity.customer.enabled","false");var f=new Fake();denied(e,f);assertThat(f.reads).isZero();}
    @Test void missingOrMixedOrSyntheticProfilesAreRejected(){for(String[] profiles:new String[][]{{},{"production","staff-oidc-qualification"},{"customer-qualification"},{"local-synthetic"}}){var e=env();e.setActiveProfiles(profiles);var f=new Fake();denied(e,f);assertThat(f.reads).isZero();}}
    @Test void missingReferenceRejectedBeforeReads(){var e=env();e.setProperty(CustomerCredentialMountedKeys.PREFIX+"lookup-reference","");var f=new Fake();denied(e,f);assertThat(f.reads).isZero();}
    @Test void latestZeroWrongProjectAndCredentialStringsRejected(){for(String ref:List.of("projects/980464067041/secrets/x/versions/latest","projects/980464067041/secrets/x/versions/0","projects/123/secrets/x/versions/1","SYNTHETIC_SECRET_MUST_NOT_ESCAPE","projects/980464067041/secrets/x/../versions/1")){var e=env();e.setProperty(CustomerCredentialMountedKeys.PREFIX+"lookup-reference",ref);var f=new Fake();denied(e,f);assertThat(f.reads).isZero();}}
    @Test void distinctPurposesRequireDifferentSecretResources(){var e=env();e.setProperty(CustomerCredentialMountedKeys.PREFIX+"lookup-reference","projects/980464067041/secrets/customer_encryption/versions/2");denied(e,new Fake());}
    @Test void identicalKeyMaterialRejectedAndCleared(){var f=new Fake();f.values.put(Fake.path("lookup"),f.values.get(Fake.path("encryption")).clone());denied(env(),f);for(var b:f.returned)assertThat(b).containsOnly((byte)0);}
    @Test void symbolicLeafRejectedBeforeRead(){var f=new Fake();f.file("encryption",true,true,0,0444,32,"x");denied(env(),f);assertThat(f.reads).isZero();}
    @Test void directoryOrOtherObjectCannotBeKey(){var f=new Fake();f.file("encryption",false,false,0,0444,32,"x");denied(env(),f);assertThat(f.reads).isZero();}
    @Test void nonRootOwnedKeyRejected(){var f=new Fake();f.file("encryption",true,false,10001,0444,32,"x");denied(env(),f);assertThat(f.reads).isZero();}
    @Test void writableOrExecutableOrUnreadableModesRejected(){for(int mode:new int[]{0644,0600,0446,0555,0000}){var f=new Fake();f.file("encryption",true,false,0,mode,32,"x");denied(env(),f);assertThat(f.reads).isZero();}}
    @Test void wrongMetadataSizeOrMissingIdentityRejected(){for(long size:new long[]{0,31,33,1024}){var f=new Fake();f.file("encryption",true,false,0,0444,size,"x");denied(env(),f);assertThat(f.reads).isZero();}var f=new Fake();f.file("encryption",true,false,0,0444,32,null);denied(env(),f);}
    @Test void ancestorSymlinkOrWritableOrWrongOwnerRejected(){for(int mode:new int[]{0777,0775}){var f=new Fake();f.meta.put(CustomerCredentialMountedKeys.ROOT,new CustomerCredentialMountedKeys.Metadata(true,false,false,0,mode,0,"x"));denied(env(),f);assertThat(f.reads).isZero();}var f=new Fake();f.meta.put(CustomerCredentialMountedKeys.ROOT,new CustomerCredentialMountedKeys.Metadata(true,false,true,0,0755,0,"x"));denied(env(),f);f=new Fake();f.meta.put(CustomerCredentialMountedKeys.ROOT,new CustomerCredentialMountedKeys.Metadata(true,false,false,10001,0755,0,"x"));denied(env(),f);}
    @Test void missingFileRejectedWithoutFallback(){var f=new Fake();f.meta.remove(Fake.path("commands"));denied(env(),f);for(var b:f.returned)assertThat(b).containsOnly((byte)0);}
    @Test void contentLengthMismatchRejectedAndCleared(){for(int size:new int[]{31,33}){var f=new Fake();f.values.put(Fake.path("encryption"),new byte[size]);denied(env(),f);for(var b:f.returned)assertThat(b).containsOnly((byte)0);}}
    @Test void fileIdentityChangeRejectedAndCleared(){var f=new Fake();f.identityChanged=true;denied(env(),f);for(var b:f.returned)assertThat(b).containsOnly((byte)0);}
    @Test void ioExceptionsAreRedacted(){var f=new Fake();f.ioFailure=true;denied(env(),f);}
    @Test void beanActivationRequiresProductionAndExplicitSelection(){var p=CustomerCredentialMountedKeys.class.getAnnotation(org.springframework.context.annotation.Profile.class);assertThat(p.value()).containsExactly("production");var c=CustomerCredentialMountedKeys.class.getAnnotation(org.springframework.boot.autoconfigure.condition.ConditionalOnProperty.class);assertThat(c.name()).containsExactly("cinenest.identity.customer.key-source");assertThat(c.havingValue()).isEqualTo("SECRET_MANAGER_MOUNTS");assertThat(c.matchIfMissing()).isFalse();}
    @Test void realReaderIsBoundedForSyntheticTemporaryFiles()throws Exception{Path p=Files.createTempFile("cinenest-key-reader-synthetic-",".bin");try{Files.write(p,new byte[100]);assertThat(new CustomerCredentialMountedKeys.FilesAccess().bytes(p)).hasSize(33);}finally{Files.delete(p);}}

    @Test void ambiguousCustomerEnableValueCannotReadKeys(){var e=env();e.setProperty("cinenest.identity.customer.enabled","yes");var f=new Fake();denied(e,f);assertThat(f.reads).isZero();}
    @Test void actualSpringContextDoesNotActivateWithoutExplicitSelection(){try(var c=new org.springframework.context.annotation.AnnotationConfigApplicationContext()){c.setEnvironment(env().withProperty("cinenest.identity.customer.key-source","DISABLED"));c.register(CustomerCredentialMountedKeys.class);c.refresh();assertThat(c.getBeansOfType(CustomerCredentialConfiguration.KeySource.class)).isEmpty();}}
    @Test void actualSpringContextDoesNotActivateInQualificationProfile(){var e=env();e.setActiveProfiles("customer-qualification");try(var c=new org.springframework.context.annotation.AnnotationConfigApplicationContext()){c.setEnvironment(e);c.register(CustomerCredentialMountedKeys.class);c.refresh();assertThat(c.getBeansOfType(CustomerCredentialConfiguration.KeySource.class)).isEmpty();}}

    @Test void realReaderRejectsSyntheticLeafSymlink()throws Exception{Path d=Files.createTempDirectory("cinenest-key-link-synthetic-");Path target=d.resolve("target"),link=d.resolve("link");try{Files.write(target,new byte[32]);Files.createSymbolicLink(link,target);assertThatThrownBy(()->new CustomerCredentialMountedKeys.FilesAccess().bytes(link)).isInstanceOf(IOException.class);}finally{Files.deleteIfExists(link);Files.deleteIfExists(target);Files.delete(d);}}
}
