-- Real RLS regressions, in the disposable database only. No production records.
BEGIN;
RESET ROLE;
SELECT set_config('request.jwt.claim.sub','',false);
SELECT set_config('request.jwt.claim.aal','',false);
INSERT INTO auth.users(id,raw_user_meta_data) VALUES
 ('91000000-0000-0000-0000-000000000001','{"full_name":"Private owner","is_rights_holder":true}'),
 ('91000000-0000-0000-0000-000000000002','{"full_name":"Administrator"}'),
 ('91000000-0000-0000-0000-000000000003','{"full_name":"Reviewer"}'),
 ('91000000-0000-0000-0000-000000000004','{"full_name":"Unrelated viewer"}'),
 ('91000000-0000-0000-0000-000000000005','{"full_name":"Active seller","is_rights_holder":true}'),
 ('91000000-0000-0000-0000-000000000006','{"full_name":"Deal buyer"}'),
 ('91000000-0000-0000-0000-000000000007','{"full_name":"Super administrator"}');
INSERT INTO user_roles(user_id,role) VALUES
 ('91000000-0000-0000-0000-000000000002','admin'),
 ('91000000-0000-0000-0000-000000000003','verifier'),
 ('91000000-0000-0000-0000-000000000007','admin');
INSERT INTO super_admin(user_id) VALUES('91000000-0000-0000-0000-000000000007');
UPDATE profiles SET kyc_status='approved' WHERE id IN ('91000000-0000-0000-0000-000000000001','91000000-0000-0000-0000-000000000005');
INSERT INTO ip_listings(id,owner_id,title,ip_type,abstract,documents,status,verification_status) VALUES
 ('92000000-0000-0000-0000-000000000001','91000000-0000-0000-0000-000000000001','Pending fixture','patent','Synthetic pending asset','[]','pending_review','pending'),
 ('92000000-0000-0000-0000-000000000005','91000000-0000-0000-0000-000000000005','Active fixture','patent','Synthetic approved asset','[{"kind":"registration_certificate","path":"fixture/certificate.png"}]','active','verified');

SET ROLE authenticated;
SELECT set_config('request.jwt.claim.sub','91000000-0000-0000-0000-000000000001',false);
SELECT pg_temp.assert_true((SELECT count(*)=1 FROM profiles WHERE id=auth.uid()),'owner reads own private profile');
SELECT pg_temp.assert_true((SELECT count(*)=0 FROM super_admin),'ordinary owner cannot discover super-admin identity');

SELECT set_config('request.jwt.claim.sub','91000000-0000-0000-0000-000000000004',false);
SELECT pg_temp.assert_true((SELECT count(*)=0 FROM profiles WHERE id='91000000-0000-0000-0000-000000000001'),'pending-listing owner hidden from unrelated viewer');
SELECT pg_temp.assert_true((SELECT count(*)=1 FROM profiles WHERE id='91000000-0000-0000-0000-000000000005'),'active visible listing exposes seller profile to signed-in viewer');
SELECT pg_temp.assert_true((SELECT count(*)=0 FROM profiles WHERE id='91000000-0000-0000-0000-000000000006'),'unrelated private profile is hidden');
SELECT pg_temp.assert_true((SELECT count(*)=0 FROM super_admin),'active-listing viewer cannot discover super-admin identity');

RESET ROLE;
UPDATE listing_subscriptions SET expires_at=now()-interval '1 second' WHERE ip_listing_id='92000000-0000-0000-0000-000000000005';
SET ROLE authenticated;
SELECT pg_temp.assert_true((SELECT count(*)=0 FROM profiles WHERE id='91000000-0000-0000-0000-000000000005'),'expired active listing does not expose seller profile');
RESET ROLE;
UPDATE listing_subscriptions SET expires_at=now()+interval '30 days',admin_hidden=true WHERE ip_listing_id='92000000-0000-0000-0000-000000000005';
SET ROLE authenticated;
SELECT pg_temp.assert_true((SELECT count(*)=0 FROM profiles WHERE id='91000000-0000-0000-0000-000000000005'),'admin-hidden active listing does not expose seller profile');
RESET ROLE;
UPDATE listing_subscriptions SET admin_hidden=false WHERE ip_listing_id='92000000-0000-0000-0000-000000000005';
SET ROLE authenticated;
SELECT pg_temp.assert_true((SELECT count(*)=1 FROM profiles WHERE id='91000000-0000-0000-0000-000000000005'),'restored listing restores signed-in seller profile visibility');

SELECT set_config('request.jwt.claim.sub','91000000-0000-0000-0000-000000000002',false);
SELECT set_config('request.jwt.claim.aal','aal1',false);
SELECT pg_temp.assert_true((SELECT count(*)=1 FROM profiles WHERE id=auth.uid()),'administrator without MFA still reads own profile');
SELECT pg_temp.assert_true((SELECT count(*)=0 FROM profiles WHERE id='91000000-0000-0000-0000-000000000001'),'administrator without MFA cannot read private owner profile');
SELECT pg_temp.assert_true((SELECT count(*)=0 FROM super_admin),'administrator without MFA cannot discover super-admin identity');
SELECT set_config('request.jwt.claim.aal','aal2',false);
SELECT pg_temp.assert_true((SELECT count(*)=7 FROM profiles WHERE id::text LIKE '91000000-%'),'MFA administrator reads all fixture profiles');
SELECT pg_temp.assert_true((SELECT count(*)=1 FROM super_admin WHERE user_id='91000000-0000-0000-0000-000000000007'),'MFA administrator sees super-admin identity');

SELECT set_config('request.jwt.claim.sub','91000000-0000-0000-0000-000000000003',false);
SELECT set_config('request.jwt.claim.aal','aal1',false);
SELECT pg_temp.assert_true((SELECT count(*)=7 FROM profiles WHERE id::text LIKE '91000000-%'),'reviewer reads all fixture profiles including pending owners');
SELECT pg_temp.assert_true((SELECT count(*)=0 FROM super_admin),'reviewer cannot discover super-admin identity');

RESET ROLE;
INSERT INTO escrow_transactions(listing_id,buyer_id,seller_id,amount,deal_type) VALUES
 ('92000000-0000-0000-0000-000000000001','91000000-0000-0000-0000-000000000006','91000000-0000-0000-0000-000000000001',100,'license');
SET ROLE authenticated;
SELECT set_config('request.jwt.claim.sub','91000000-0000-0000-0000-000000000006',false);
SELECT pg_temp.assert_true((SELECT count(*)=1 FROM profiles WHERE id='91000000-0000-0000-0000-000000000001'),'deal buyer reads private seller profile without active listing');
SELECT pg_temp.assert_true((SELECT count(*)=0 FROM super_admin),'deal buyer cannot discover super-admin identity');
SELECT set_config('request.jwt.claim.sub','91000000-0000-0000-0000-000000000001',false);
SELECT pg_temp.assert_true((SELECT count(*)=1 FROM profiles WHERE id='91000000-0000-0000-0000-000000000006'),'deal seller reads private buyer profile');
SELECT pg_temp.assert_true((SELECT count(*)=0 FROM super_admin),'deal seller cannot discover super-admin identity');
SELECT set_config('request.jwt.claim.sub','91000000-0000-0000-0000-000000000004',false);
SELECT pg_temp.assert_true((SELECT count(*)=0 FROM profiles WHERE id IN ('91000000-0000-0000-0000-000000000001','91000000-0000-0000-0000-000000000006')),'deal does not expose either private participant to outsiders');

SELECT set_config('request.jwt.claim.sub','91000000-0000-0000-0000-000000000007',false);
SELECT pg_temp.assert_true((SELECT count(*)=1 FROM super_admin WHERE user_id=auth.uid()),'super-admin reads own singleton record without MFA');
SELECT pg_temp.assert_true(NOT is_super_admin(auth.uid()),'own singleton visibility does not grant super-admin privileges without MFA');
SELECT set_config('request.jwt.claim.aal','aal2',false);
SELECT pg_temp.assert_true(is_super_admin(auth.uid()),'super-admin privileges require MFA');
RESET ROLE;
SET ROLE anon;
SELECT set_config('request.jwt.claim.sub','',false);
SELECT pg_temp.assert_true((SELECT count(*)=0 FROM profiles),'anonymous visitor cannot read profiles');
SELECT pg_temp.assert_true((SELECT count(*)=0 FROM super_admin),'anonymous visitor cannot discover super-admin identity');
RESET ROLE;
ROLLBACK;