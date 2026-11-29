package com.cinenest.verification.internal;
import com.cinenest.verification.CommercialBookingEligibility;import java.util.UUID;import org.springframework.jdbc.core.simple.JdbcClient;import org.springframework.stereotype.Component;
@Component
class CommercialBookingEligibilityAdapter implements CommercialBookingEligibility {
 private final JdbcClient jdbc;CommercialBookingEligibilityAdapter(JdbcClient jdbc){this.jdbc=jdbc;}
 public boolean eligible(UUID a,UUID q,UUID v,UUID privacy,boolean test){return !jdbc.sql("SELECT eligibility_id FROM cinenest_verification.commercial_booking_eligibility WHERE owner_id=:a AND quote_id=:q AND venue_id=:v AND privacy_reference=:p AND qualification_only=:t AND revoked_at IS NULL AND valid_from<=clock_timestamp() AND valid_until>clock_timestamp() FOR SHARE").param("a",a).param("q",q).param("v",v).param("p",privacy).param("t",test).query(UUID.class).list().isEmpty();}
}
