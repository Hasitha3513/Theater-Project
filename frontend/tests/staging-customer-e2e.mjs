import assert from 'node:assert/strict';
import {pathToFileURL} from 'node:url';

// Library for a separately admitted supervised staging session. Does not create a browser,
// authenticate, load credentials, approve execution or start provider traffic by itself.
// Owner/testers sign in through the actual HTTPS login UI before these pages are supplied.
export async function verifyCustomerStaging(customer,competitor,fixture) {
  const u=new URL(fixture.origin);
  assert.equal(u.protocol,'https:');assert.equal(u.origin,fixture.origin);
  assert.match(u.hostname,/^cinenest-customer-frontend-qualification-[a-z0-9.-]+\.run\.app$/);
  assert.match(fixture.room,/^[0-9a-f-]{36}$/i);
  assert.match(fixture.venue,/^[0-9a-f-]{36}$/i);
  assert.match(fixture.local,/^\d{4}-\d\d-\d\dT\d\d:\d\d$/);
  const results=[];
  const accounts=[];
  const get=async(page,path)=>page.evaluate(async target=>{
    const response=await fetch(target,{cache:'no-store',redirect:'error'});
    return {status:response.status,cache:response.headers.get('cache-control'),
      body:response.ok?await response.json():null};
  },path);
  for(const page of [customer,competitor]) {
    await page.goto(`${fixture.origin}/account`);
    const account=await get(page,'/api/accounts/me');assert.equal(account.status,200);
    assert.match(account.cache??'',/no-store/);
    assert.match(account.body.accountId,/^[0-9a-f-]{36}$/i);accounts.push(account.body.accountId);
  }
  assert.notEqual(accounts[0],accounts[1],'Cross-customer overlap requires distinct authenticated accounts');
  results.push({case:'customer-authentication',status:'PASS',evidence:'Existing HTTPS login followed by real owned-session read; no injected cookie'});
  await customer.goto(`${fixture.origin}/rooms/${fixture.room}`);
  const packages=await get(customer,`/api/venues/${fixture.venue}/packages?roomId=${fixture.room}`);
  assert.equal(packages.status,200);
  results.push({case:'package-browsing',status:'PASS'});
  const prepare=async page=>{
    await page.goto(`${fixture.origin}/rooms/${fixture.room}`);
    await page.getByLabel('Customer start in venue local time').fill(fixture.local);
    await page.getByLabel('Customer duration (minutes)').fill('180');
    await page.getByLabel('Guests',{exact:true}).fill('4');
    const response=page.waitForResponse(r=>r.url().includes(`/api/rooms/${fixture.room}/availability?`)&&r.request().method()==='GET');
    await page.getByRole('button',{name:'Check inventory (no hold)',exact:true}).click();
    assert.equal((await response).status(),200);
  };
  await prepare(customer);await prepare(competitor);
  results.push({case:'availability',status:'PASS'});
  const create=customer.waitForResponse(r=>new URL(r.url()).pathname==='/api/holds'&&r.request().method()==='POST');
  await customer.getByRole('button',{name:'Create temporary inventory hold',exact:true}).click();
  assert.equal((await create).status(),200);
  results.push({case:'temporary-reservation',status:'PASS'});
  const overlap=competitor.waitForResponse(r=>new URL(r.url()).pathname==='/api/holds'&&r.request().method()==='POST');
  await competitor.getByRole('button',{name:'Create temporary inventory hold',exact:true}).click();
  assert.equal((await overlap).status(),409);
  results.push({case:'overlap-rejection',status:'PASS'});
  if(fixture.seededPendingRequest) {
    assert.match(fixture.seededPendingRequest,/^[0-9a-f-]{36}$/i);
    const observed=await get(customer,`/api/bank/requests/${fixture.seededPendingRequest}`);
    assert.equal(observed.status,200);assert.equal(observed.body.requestState,'OPEN');
    assert.equal(observed.body.reviewState,'PENDING');assert.equal(observed.body.paymentVerified,false);
    assert.equal(observed.body.bookingConfirmed,false);
    assert.equal(observed.body.financial.syntheticFundingStatus,'UNFUNDED');
    assert.equal(observed.body.financial.syntheticBookingStatus,'NOT_CONFIRMED');
    results.push({case:'payment-pending-seeded-observation',status:'PASS',limit:'Separately admitted seed; NOT a customer-created bank request or verified payment'});
  } else results.push({case:'payment-pending-seeded-observation',status:'NOT_TESTED',reason:'No separately qualified pending fixture supplied'});
  results.push({case:'purchased-booking-management',status:'NOT_TESTED',reason:'Ledger and commercial journey disabled; no fabricated purchase'});
  const staff=await get(customer,'/api/admin/venues/'+fixture.venue+'/bookings');
  assert.equal(staff.status,403);results.push({case:'customer-staff-isolation',status:'PASS'});
  return results;
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href) {
  console.error('Separate staging execution authority required; this library never launches a session.');
  process.exitCode=2;
}
