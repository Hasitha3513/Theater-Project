package com.cinenest.verification;
import java.util.UUID;
/** Verification-owned current scoped approval; bank payment never substitutes for eligibility. */
public interface CommercialBookingEligibility {boolean eligible(UUID actor,UUID quote,UUID venue,UUID privacy,boolean qualificationOnly);}
