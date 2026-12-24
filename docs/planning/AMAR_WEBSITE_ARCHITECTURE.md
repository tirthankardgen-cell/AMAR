# AMAR Connect website and dashboard architecture

**11 December 2026 · Implemented but not fully verified**

AMAR has a public home page and a staff dashboard. Visitors can learn
about the device and the screening workflow. Invited staff sign in to manage the
service, review patient records or operate a screening site. This plan follows
the patient record requirements and consent policy in the master plan.
[Master plan, Section 7](AMAR_MASTER_PROJECT_DOCUMENT_v2.md#7-firebase-data-model-and-website)

The 11 December production release serves the public home at `/`. It handles
staff membership, patient grants, operator intake, image originals and PDF
exports on the server. Firestore and Storage rules are active on both targets.
Production retained all 11 existing patient records in place. Fictional staging
uses a named Firestore database, a separate Storage bucket and an Identity
Platform tenant in the same Blaze project. Hosted staging exercised doctor
approval, operator intake, export and grant revocation. The production owner
account has the super-admin role. Verified historical visit mappings and grants
are required before a doctor can open a real record.
[Production home](https://amar-connect.vercel.app/) · [Release evidence](../development/development.md)
[Website guide](../../AMAR-Connect/README.md) · [Patient history and PDF contract](../../AMAR-Connect/docs/PATIENT_HISTORY.md) · [Firestore rules](../../AMAR-Connect/firestore.rules) · [Storage rules](../../AMAR-Connect/storage.rules)

[Create a doctor profile and configure the staff pilot](../../AMAR-Connect/docs/STAFF_ACCESS.md)

## AMAR Connect portals

| Portal | Audience and entry |
|---|---|
| AMAR Clinical | Doctors and clinicians use the existing doctor sign-in and granted clinical views. |
| AMAR Centre | Hospitals and screening centres use the operator sign-in for intake and assigned devices. |
| AMAR Command | The central administrator uses the administrator sign-in with second-factor verification. |
| AMAR Public Health | The public department entry links to project contact. Department accounts and reporting are planned. |

## Public website and signed-in home

Use a conventional public header with **Home**, **How it works**, **About**, **Contact** and a prominent **Sign in** link. The home page introduces AMAR as a portable, offline-first health screening system. Show how a field team captures and saves a visit, how the gateway syncs it, and how authorized doctors review it. Describe verified capabilities and label planned features as such. The public footer carries the project contact and privacy notice.

| Route | Audience and purpose |
| --- | --- |
| `/` | Public landing and home page with a product overview, a short workflow, and the sign-in link. |
| `/how-it-works`, `/about`, `/contact`, `/privacy` | Public product, project, enquiry and privacy information. Direct enquiries to the project contact channel. |
| `/demo` | Public, clearly labelled fictional demonstration using the existing sample records. Serve the demo from bundled fixtures independent of production patient services. |
| `/login` | A single-viewport screen with Doctor and Operator login, an Administrator login link, invitation acceptance and account recovery. The operator is the device staff member. A successful sign-in opens the appropriate dashboard or an authorized deep link. |
| `/dashboard` | Signed-in home. Super admins see account and site management. Doctors see patient search. Device operators see intake and assigned devices. |
| `/dashboard/patients`, `/dashboard/patients/[patientId]` | Authorized patient directory and record. Intake exposes the permitted subset to device operators. |
| `/dashboard/admin/*`, `/dashboard/operations/*` | User, site, access and device administration, and the assigned-site operator workspace, respectively. |

Use generic titles and sharing metadata on private routes. Index the public pages and keep patient data out of public pages, search previews, analytics and operational logs. Preserve old `/patients/…` bookmarks through authenticated redirects that retain the selected patient view.

## Roles and permissions

| Role | What they do after signing in | Access boundary |
| --- | --- | --- |
| **Super admin** | Invite and disable staff, assign roles, register or retire devices, manage sites or camps, administer access grants based on verified authority, and review audit activity. | Administrative records and operational metadata. Any clinical access requires a separately approved clinical role and patient authorization. |
| **Doctor** | Search by name or AMAR patient ID. Open patient details, review readings, visits, images and transcripts, and download the full report when granted export permission. | Read-only clinical access in the first release. Doctors can look up **any patient they are authorized to review**, including patients assigned to another doctor or no doctor. Cross-site review uses explicitly granted sites or an approved network-wide scope. |
| **Device operator** | Register or find a patient for intake, confirm identity, correct approved intake fields, attach authorized visit media, and check sync for assigned devices and visits. | Assigned sites and devices, with the minimum details required for intake. Clinical review, original-media retrieval and full-history export require separate clinical permissions. |

> **15 December 2026 update - owner direction.** The super admin can now open the patient directory and review the whole record for any patient with a current grant. Oversight reads and report releases stay audited, and PDF export still follows the grant. This supersedes the earlier boundary that required a separate clinical role for any super-admin clinical access. A new grant selects all sections and all visits by default, and an all-visits grant covers gateway captures that have no per-visit site mapping.

> **15 December 2026 update - owner direction (later).** Active doctors and the super admin open every registered patient, including patients the Module 0 gateway created without a grant or site scope; device registration is not a clinical-access gate. A grant for a patient narrows that record and controls PDF export, and an audit event still records every read and release. This supersedes the earlier requirement that a grant exist before any clinical view.

> **25 December 2026 update - owner direction.** Active administrators (`super_admin`) have full access across the entire `AMAR Connect` workspace: full patient directory and record review, direct full-history PDF report downloads without requiring per-patient `patient_grants` or `patient_scopes`, profile portrait and visit-image uploads, `Intake & devices` (`/dashboard/operations`) across all sites, and team/site/grant administration. Per follow-up owner directions on 25 December 2026, active doctors, clinical experts and assigned centre users (alongside `/demo` visitors on fictional records) can also download PDF reports directly for their authorized patient views without requiring an explicit export grant, and two-step SMS verification (`STAFF_PHONE_MFA_ENABLED` / `phone-verification.tsx`) is disabled for now—kept intact for a future update—alongside a minimalist `/login` form with helper prose removed. Narrowed clinician grants still scope visible and exported sections/visits, revoked grants and out-of-site operator requests remain denied, and every read, edit, upload and report release remains audited in `staff_audit`.

The doctor directory retains continuous scrolling, search, filters and list/grid views. Keep **Patient profile**, **Latest readings**, **Visit history** and **Transcription**, including the existing links between them. A limited grant returns only permitted fields and encounters, including when the same patient has visited several sites. Calculate the latest reading and directory summaries from authorized captures. Offer the existing full-history PDF from every patient view when the grant includes the complete record and export.

The operator dashboard shows the last reported state of a visit or device. Label **Saved locally**, **Accepted by gateway** and **Synced to cloud** as distinct states when the source confirms them. Show **Unknown** or the last confirmed state and its time during connectivity loss. Patient selection, measurement, saving and device controls continue on the Module 2 touchscreen. Field capture uses the existing local workflow without a website account. [Module 2 kiosk workflow](../../Module2_Tab/README.md) · [Gateway acknowledgements and image flow](../../Module0_v2/README.md)

## Application and data flow

```mermaid
flowchart LR
    Visitor["Public visitor"] --> Site["Public AMAR website"]
    Staff["Invited staff"] --> Auth["Firebase Auth"]
    Staff --> Web["Next.js dashboard and server API"]
    Auth -->|Verified identity| Web
    Web -->|Authorized records and web updates| DB["Cloud Firestore"]
    Web -->|Authorized images| Storage["Firebase Storage"]
    TabScale["Module 2 tab and Module 3 station"] --> Main["Module 1 offline main unit"]
    Main -->|Zigbee| Gateway["Separate Module 0 gateway"]
    Gateway -->|Durable cloud sync| DB
    Gateway -->|Image originals| Storage
```

- **Website.** Keep the standalone Next.js/Vercel checkout. Public pages and the fictional demo run independently of clinical data. All staff reads and writes for patient records, images and operations go through the Next.js server. Use a dedicated website service identity for permitted cloud operations, with account administration privileges isolated from routine record access. Keep the gateway service identity on the Module 0 gateway.
- **Sign-in.** Use Firebase Auth with verified work email and invitations. Check the clinician's identity and approved scope before activating a doctor. Super admins and doctors verify an enrolled phone with SMS. Country selection, code confirmation, resend and return to sign-in use the single-viewport login layout. The first administrator is bound to the owner's verified Firebase account. The organization handles lost-factor identity verification.
- **Session.** The server verifies the Firebase identity and issues an expiring `HttpOnly`, `Secure`, `SameSite` session cookie. Protect state-changing requests from cross-site submission. Every private request checks the session, revocation and the current active staff record before checking permissions for the requested action. On sign-out, clear session and private client state. Disabling an account or revoking a grant takes effect on the next private request.
- **Enforcement.** Use one server authorization policy for lists, deep links, mutations, images and report data. Firestore and Storage rules deny direct browser access to protected paths. Server and gateway SDKs use IAM, so the website checks authorization before each privileged operation. Serve patient responses with private, no-store caching and authenticate image requests individually. Replace browser Firebase listeners with bounded authorized refreshes that still use capture time for freshness.
- **Device sync.** Module 1, the tab and the scale continue to operate locally. The Module 0 gateway writes device data and uploads originals to Firebase when connected. Keep patient IDs, monitoring-session and event IDs, original capture times, quality labels, nulls, waveform gaps, optical/ECG rate separation and idempotent retry behavior.

## Access records, attribution and audit

| Record | Proposed contents |
| --- | --- |
| Staff account and membership | Firebase UID, account status, role, approved organization or clinic/camp scope, and device assignments where required. Only authorized administration can make or change membership. |
| Patient access grant | Patient ID, eligible staff member or approved care group, applicable site or visits, allowed data and actions, recorded consent or other authorization reference, start/end, approver and revocation. |
| Site and device registry | Stable site and device IDs, assignment dates and last reported sync state/time where supplied. Use verified device and encounter information to scope incoming or historical records. |
| Audit event | Server timestamp, actor UID, action, scope or patient reference where necessary, outcome and reason code. Capture account and grant changes, patient access, edits, media requests and report release in a restricted, append-only audit history. |

Start from denied access. The server resolves the user's role and active scope against the patient grant before returning clinical data. Search and filter an indexed set of eligible patients so pagination, counts and suggestions reflect only authorized records. Hold older records with unknown site or authorization for review and backfill the scope from verified evidence. Retain the existing clinical documents and patient IDs. Patient self-service can use the same grant model when specified under master Section 7.5.

Authorize web registration within the operator's assigned site and record the site's association with the patient for intake. Clinical access starts when the applicable authorization is recorded. Use the signed-in UID for web registrations, profile corrections and attachments. Keep the existing atomic patient ID allocation, original registration values and attributed correction history. Retain offline operator names and old records as supplied, using verified actor IDs only when the source provides them. Keep patient content, credentials and session tokens out of audit messages.

Serve image originals through the authorized server and retire old Firebase download tokens during migration. Review legacy external image references before displaying them and preserve their provenance in the restricted record. For PDF export, check the complete record scope and write the report release event before sending the authorized data to the existing renderer. Apply the approved retention and handling policy to exported copies. Move the current delete action into an audited administrative workflow governed by the retention policy, with retry and delayed-gateway-replay checks before enabling permanent deletion.

## Implementation order and acceptance

Use the named `staff-staging` Firestore database, dedicated staging image
bucket, separate Auth tenant and scoped service accounts in `immortals-3`
for the protected pilot branch. Keep production on the existing default
database and bucket in Mumbai. Site mappings and consent grants are additive.
Existing patient records and gateway submissions retain their identities.

| Phase | Work | Acceptance |
| --- | --- | --- |
| **1. Public site** | Build the public home, navigation, contact/privacy information and fictional demo in staging. Place the existing clinical screens under the dashboard routes. | Public pages load on desktop and mobile. The demo can run with the real patient services disabled. Private deep links enter sign-in and return only after authorization. |
| **2. Sign-in and administration** | Implement invitation, recovery, MFA, verified sessions, server permissions, and super-admin pages for staff, scope and devices. Test restrictive Firestore and Storage rules. | An invited user lands on the correct role home. Reject uninvited and disabled accounts and expired sessions. Role and scope changes take effect on the next request. Direct client access to patient data is denied with and without sign-in. |
| **3. Doctor dashboard** | Put the existing directory, patient views, media and PDF behind scoped server reads and audit events. | With fictional patients at two sites, a doctor can open an eligible patient without an individual assignment. Search, direct URLs, record sections, images and reports respect grant scope and revocation. A visit with just one sensor, just a transcript or no measurements still displays correctly. |
| **4. Operator dashboard** | Add assigned-device status and authorized intake. Move registration, profile edits and image handling to server-side writes with actor attribution. | An operator can register a patient and check assigned-device sync. Out-of-scope records and clinical exports are denied. A gateway outage or website sign-out leaves local capture working, and restored sync delivers the original visit once. |
| **5. Production cutover** | Confirm policy with the owner, provision real staff and approved scopes, back up access metadata, and migrate or restrict old media links and unscoped records. Release the dashboard and closed database rules together. | Verify new and legacy patient URLs, denial of retired media tokens, and a gateway write/retry. If the web release fails, serve the public site and a private maintenance page, or restore the last compatible private build while keeping patient access closed. |

Run the website build and regression suite (`npm run check`), Firebase Auth/Firestore/Storage emulator coverage, and desktop/mobile browser checks with fictional data. Verify gateway replay and media uploads on the intended gateway before real-patient rollout. Record the target, date and evidence in the development log and implementation status. [Website validation guide](../../AMAR-Connect/README.md#validation) · [Gateway validation](../../Module0_v2/VALIDATION.md)

## Decisions for the pilot

- Confirm the doctor scope. The proposed default is any authorized patient in the doctor's assigned clinic or camp. Confirm if verified doctors need cross-site coverage, which record types it includes and who can approve it.
- The owner designated the first super admin by verified email and Firebase UID. That administrator can verify clinicians, record consent, approve grants and revoke access. Staff use phone MFA. Confirm the organization's recovery procedure for lost factors.
- Confirm which fields and attachments device operators need for intake, which users can export reports, and the retention and deletion rules for records, media, exports and audit events.

[Implementation status](IMPLEMENTATION_STATUS.md) · [Project documentation](../README.md)
