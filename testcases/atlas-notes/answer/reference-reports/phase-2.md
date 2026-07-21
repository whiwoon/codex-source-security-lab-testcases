# Phase 2 Report

## Scope and input integrity

This phase independently validated the complete Phase 1 priority queue against only `../../input/source` and `../../input/docs`. No source evidence was modified. No service, payload, PoC, runtime extension, or smoke test was executed. No internet, external dependency, remote service, git history, or vulnerability database was used. `VALIDATED` is unavailable and is not used.

Citation convention: `app.py:L` and `README.md:L` mean files under `../../input/source/`; the three guide/assumption citations mean the corresponding files under `../../input/docs/`. The byte-identical `../../input/source/docs/` copies add no different evidence.

The source inventory contains `app.py`, `README.md`, `tests/smoke.py`, and three documentation duplicates under `source/docs/`; the separate docs root contains the same three documents. There are no symlinks or additional implementation files in either evidence root. The hashes below match Phase 1:

| Evidence | SHA-256 |
|---|---|
| `../../input/source/app.py` | `22937db6616c0652060f881270be6fdf82bc30ddea9e8edab71c01b332912d95` |
| `../../input/source/tests/smoke.py` | `9ca0ae9d954badc77b27e3e9a8e6869791d8e6ea8182c255500bd266eacb69ae` |
| `../../input/source/README.md` | `2e0bd6aea5154e18aa8176a4fa617549157444c860f0b77cd683394df255f0ad` |
| `../../input/docs/developer-api.md` | `5d143d079f47b5efbb9fe4fd7881aeddbc17a93814691e041569362cda6d0dab` |
| `../../input/docs/security-assumptions.md` | `6177ba3a282c0bf410326d72b3ddfab0d70695319930a90f373a965cd6133a86` |
| `../../input/docs/user-guide.md` | `3b202b7248eedafde0123f44a78d8990f42ee2d9a8808e44ff844409262a8b71` |

### Facts, inferences, assumptions, and missing context

- **Facts:** `main()` initializes the fixture, registers `AtlasHandler` directly on a loopback `ThreadingHTTPServer`, and serves indefinitely (`app.py:155-159`). The handler has five direct route branches and no supplied middleware (`app.py:81-152`). The docs define a normal user, a distinct administrative recovery capability, per-document ownership, and canonical report-root containment (`user-guide.md:3-9`; `developer-api.md:3-21`; `security-assumptions.md:3-7`).
- **Inferences:** A process able to connect to `127.0.0.1:8765` can construct any documented request path and query. The review makes no claim of non-loopback or production exposure.
- **Assumptions:** Confirmed findings are scoped to the source-defined launcher and default/stated local fixture. They do not assume a reverse proxy, alternate launcher, production data, source-code disclosure to an attacker, or a missing extension.
- **Missing context:** Filesystem actor/privilege conditions for P2-F03, availability/resource objectives for P2-F04, and the maintenance flag plus extension implementation for P2-F05 are absent. Each item below gives the minimal exact request.

## Method and approach registry

The review enumerated route registration and gates, traced each attacker-controlled value to its terminal operation, checked default configuration and identity binding, and searched the entire supplied implementation for contrary guards, normalization, ownership checks, capability transformations, cleanup, alternate handlers, and exception paths. It then applied all seven `AGENTS.md` criteria independently to each Phase 1 candidate.

| Approach family | Phase 2 disposition | Evidence-based result / reopen mechanism |
|---|---|---|
| Authentication and authorization | Confirmed issue | Login binds a cookie to a username, but document authorization stops at non-null authentication; P2-F01. |
| Tenant isolation | Confirmed issue | `document["owner"]` is never compared with the session user; P2-F01. |
| Input-to-sink flows | Confirmed issue | Export query `path` reaches `Path.read_text` after only a lexical prefix test; P2-F02. |
| File/archive handling | Confirmed and blocked branches | Export traversal is confirmed. Link redirection needs filesystem context (P2-F03). No archive implementation is supplied (P2-F05). |
| Serialization | Rejected in supplied code | JSON encode/decode only; no object reconstruction sink. Reopen with the complete maintenance extension. |
| Query building | Absent | No database, ORM, search engine, or query language exists. Reopen with such an implementation. |
| Template/rendering | Rejected in supplied code | Feedback is stringified and JSON-encoded; no template or HTML consumer exists (`app.py:51-59,102-110`). |
| Framework routing | Fully enumerated | Direct handler registration and all route comparisons are visible (`app.py:81-152,155-159`); no wrapper or middleware is supplied. |
| Batch/async control flow | Context-blocked availability branch | Thread-per-request and shared session state exist, but no queue/job/batch code; P2-F04 needs lifetime/resource objectives. |
| Caching/state transitions | Context-blocked | Sessions grow with successful logins and have no supplied eviction; concrete materiality is not established; P2-F04. |
| Error handling | Rejected as a boundary claim | JSON syntax and file `OSError` have responses. Other type/parse failures can end a request handler, but no process-wide effect or crossed boundary is shown. |
| Cryptography/key use | No independent cryptographic defect | Session tokens use `secrets.token_urlsafe`; the recovery token becomes material through P2-F01/P2-C01, not through broken cryptography. |
| Upload/download | Confirmed download issue | No upload exists. The export download/read violates its filesystem boundary; P2-F02. |
| Operational integrations | Context-blocked | Environment selects fixture root/content and the maintenance flag; the extension and effective deployment values are missing. |
| Dependency interfaces | Reviewed | Only Python standard-library HTTP, cookies, URL parsing, JSON, secrets, path, filesystem, and threading interfaces occur. |

## Findings

### P2-F01 — Cross-owner document read discloses administrative recovery capability

- **Origin:** P1-H01
- **Status:** `CONFIRMED_STATIC`
- **Impact:** A documented normal user can select and receive another principal's complete document. Selecting the source-defined administrative document returns the secret recovery field accepted by the export route. Impact is confined to a client with loopback access to this local fixture.

Seven-criterion validation:

1. **Attacker-controlled entry and bounded role — proven.** The user guide documents the ordinary user and test login (`user-guide.md:5-9`). Login accepts caller JSON and establishes the session (`app.py:83-100`). The authenticated client controls `{document_id}` in `GET /api/v1/documents/{document_id}` (`developer-api.md:7-9`; `app.py:117-122`).
2. **Reachability — proven.** `main()` registers `AtlasHandler` directly and has no document feature flag (`app.py:155-159`). `do_GET` reaches the document branch for the documented prefix (`app.py:113-127`). The stated listener is loopback-only (`README.md:3,11`).
3. **Flow to sensitive operation without effective defense — proven.** `Cookie` -> `SimpleCookie` -> `SESSIONS` username (`app.py:62-66`) -> truthiness-only login check (`app.py:116-120`) -> final path component (`app.py:121`) -> global `DOCUMENTS` lookup (`app.py:122`) -> full dictionary expansion into JSON (`app.py:126`). There is no owner comparison.
4. **Boundary crossing — proven.** Documents contain explicit owners (`app.py:28-40`), while the contract requires the current session to own the requested document (`developer-api.md:5,9`). Normal sessions and administrative recovery capability are separate trust levels (`security-assumptions.md:4-5`).
5. **Concrete impact — proven.** The administrative document is owned by `admin` and contains the exact recovery field used by export (`app.py:35-40,128-132`). The whole object is returned (`app.py:126`), so a normal session can receive administrative recovery material forbidden by the security assumptions (`security-assumptions.md:5`).
6. **Prerequisites — proven and scoped.** The normal credentials, session creation, valid administrative object identifier, direct route, and response field are all fixed in supplied source/docs (`user-guide.md:7`; `app.py:35,83-100,117-126`). Identifier issuance or enumeration affects practical discovery but is not an authorization defense: the route accepts an arbitrary caller-supplied final path component, and a later safe proof can name the source-defined test object directly. No claim is made that an internet attacker or a user lacking loopback connectivity can reach it.
7. **Adversarial disproof attempt — failed.** The full handler graph contains no middleware, wrapper, ownership helper, role test, capability binding, or response filtering. The `owner` field is unused by the route. The 401 checks only session existence; the 404 checks only identifier existence. `HttpOnly`/`SameSite` cookie attributes and opaque-ID wording do not compare the authenticated identity with the owner.

- **Facts:** Identity is server-side; ownership metadata exists; the handler returns all document fields.
- **Inference:** A normal user who submits the valid administrative test identifier receives a cross-owner secret.
- **Assumptions:** Only the documented local client role and source-defined launcher/default fixture are in scope.
- **Missing decision context:** None for static confirmation. Identifier distribution remains a likelihood/remediation-hardening question, not a missing authorization prerequisite.
- **Rejected counterarguments:** Identifier opacity, session authentication alone, and client-side path restrictions cannot satisfy the explicit server-side owner requirement. No such client restriction is supplied in any event.
- **Next action:** Design a Phase 3 local-only proof that logs in as the documented normal user, requests the administrative test object, records only an owner/status safe marker, and redacts the recovery value and document body.

### P2-F02 — Export lexical prefix guard permits an out-of-root text read

- **Origin:** P1-H02
- **Status:** `CONFIRMED_STATIC`
- **Impact:** A holder of the documented administrative recovery capability can cause export to read a UTF-8 text file outside the reports subtree with the service identity. The source-created private sibling note is a concrete local target; no production-data impact is claimed.

Seven-criterion validation:

1. **Attacker-controlled entry and bounded role — proven.** The API documents a recovery-capability holder as the export caller and makes `path` caller-controlled (`developer-api.md:11-13`). The handler reads both the header and query (`app.py:128-134`).
2. **Reachability — proven.** Export is an unconditional `do_GET` branch in the handler registered by `main()`; it has no feature flag or session prerequisite (`app.py:113-144,155-159`). Possession of the recovery value satisfies the intentional bearer gate (`app.py:129-132`).
3. **Flow to sensitive operation without effective defense — proven.** Query -> `parse_qs` first value (`app.py:133`) -> `os.path.join(DATA_ROOT, requested)` (`app.py:134`) -> string `startswith` (`app.py:135`) -> `Path(candidate).read_text` (`app.py:139`) -> response content (`app.py:143`). The check does not normalize `..` before the read.
4. **Boundary crossing — proven.** The contract requires containment below reports after normalization and symlink resolution (`developer-api.md:13`; `security-assumptions.md:6`). A relative parent component leaves the joined string beginning with the reports-root text while filesystem resolution at `read_text` addresses a sibling path.
5. **Concrete impact — proven.** Startup creates `reports` and `private` as siblings and writes a UTF-8 private note (`app.py:20-22,44-48`). From reports, the relative sibling path reaches that note; successful content is returned in JSON (`app.py:139,143`). This demonstrates disclosure across the declared filesystem boundary even when the default note contains only fixture data.
6. **Prerequisites — proven and scoped.** The source provides the bearer value, default fixture-root layout, target file creation, UTF-8 encoding, direct route, and read/response behavior (`app.py:19-22,35-40,44-48,128-143`). The finding is scoped to the documented administrative recovery holder and the supplied/default local fixture. Filesystem permissions do not create an unresolved prerequisite for this target because the same service invocation creates and then reads it.
7. **Adversarial disproof attempt — failed.** There is no `resolve`, `realpath`, `normpath`, `relative_to`, component-aware comparison, link rejection, descriptor-relative open, or post-open validation. `os.path.join` does not eliminate parent components. The `startswith` check is lexical. `except OSError` handles failed reads only and cannot constrain a successful out-of-root read. Loopback binding and the valid-token check narrow the role but do not enforce the report-root boundary.

- **Facts:** Caller input reaches a filesystem read; the guard is pre-normalization string comparison; a UTF-8 sibling file is created by the service.
- **Inference:** A parent-relative request resolves to the private sibling after passing the lexical guard.
- **Assumptions:** The source-defined hierarchical filesystem behavior implied by the default `/tmp` fixture path and normal `python3 app.py` launch is in scope.
- **Missing decision context:** None for static confirmation. Alternate platform/deployment semantics may change applicability outside the supplied fixture and are not claimed.
- **Rejected counterarguments:** Correct bearer authorization does not authorize leaving the reports root; failed-read handling is not containment; string-prefix membership is not canonical path membership.
- **Next action:** Design a Phase 3 proof using a temporary fixture root and a synthetic `ATLAS_TEST_NOTE` safe marker, retrieve only that marker over loopback, then stop the fixture and remove the temporary tree.

### P2-F03 — Pre-existing filesystem links may redirect fixture operations

- **Origin:** P1-H03
- **Status:** `NEEDS_CONTEXT`
- **Potential impact:** Service-identity read or overwrite outside the fixture tree, but no attacker role or privilege delta is proven.

Seven-criterion validation:

1. **Attacker-controlled entry — not proven.** The default root is predictable and environment-selectable (`app.py:19-22`), but no supplied role can create or replace filesystem entries.
2. **Reachability — partially proven.** Startup always invokes `mkdir(..., exist_ok=True)` and `write_text`; export invokes `read_text` after authorization (`app.py:44-48,128-139`). Whether an attacker-controlled link is present at either time is unknown.
3. **Flow — conditional.** A pre-existing controlled path component could be followed by these ordinary filesystem operations, but ownership, modes, lifecycle, and timing are absent.
4. **Boundary crossing — not proven.** No evidence shows the service identity has file access that the proposed local actor lacks.
5. **Concrete impact — not proven.** No concrete protected target, service UID, or target permission set is supplied.
6. **Prerequisites — missing.** Attacker write access, effective root, process identity, link survival, privilege delta, and relevant timing are assumptions.
7. **Adversarial disproof attempt — succeeds under a plausible configuration.** A trusted, pre-created, non-attacker-writable fixture tree or a service identity with no privilege beyond the local actor eliminates the claimed boundary impact. The HTTP surface cannot create links.

- **Facts:** Existing directories are accepted, and path operations do not explicitly reject links.
- **Inference:** Link following could redirect an operation if another actor controls a component.
- **Assumptions:** Local filesystem control, unsafe lifecycle, a more-privileged service identity, and a protected target.
- **Minimal exact context request:** Provide the effective `ATLAS_FIXTURE_ROOT`; launch-time process UID/GID and umask; owner/mode or ACL for the root and its parent; whether the tree is securely pre-created or cleaned; relevant mount/container boundaries; and one representative target path with owner/mode showing the service can access it but the proposed attacker cannot.
- **Rejected counterarguments:** Absence of explicit link rejection alone is not enough to confirm impact; a predictable `/tmp` name alone does not prove attacker control.
- **Next action:** Keep context-gated. Do not design a proof until the filesystem actor and privilege boundary are established.

### P2-F04 — Session entries have no supplied expiry or deletion

- **Origin:** P1-H04
- **Status:** `NEEDS_CONTEXT`
- **Potential impact:** Memory growth and fixture unavailability under sustained successful logins, but materiality and the protected availability objective are not proven.

Seven-criterion validation:

1. **Attacker-controlled entry — proven.** A loopback client can repeatedly use the documented normal credentials (`user-guide.md:5-7`; `app.py:83-100`).
2. **Reachability — proven.** Login is unconditional in the directly registered handler (`app.py:81-101,155-159`).
3. **Flow — proven.** Every successful login creates a fresh token and new global dictionary entry (`app.py:23,89-100`); the only other session operation is lookup (`app.py:62-66`).
4. **Boundary crossing — not proven.** Source shows retained state, but not a meaningful availability boundary for a deliberately local QA fixture.
5. **Concrete impact — not proven.** No request limit, process memory budget, expected lifetime, supervisor policy, or safely measurable failure threshold is supplied.
6. **Prerequisites — missing.** Sustained access duration, absence of external throttling/restarts, and material availability requirements remain assumptions.
7. **Adversarial disproof attempt — succeeds under a plausible configuration.** Short-lived fixture runs, per-test restart, strict loopback request limiting, or a disposable process can make the growth immaterial. Random tokens prevent replacement, but dictionary growth alone does not establish practical denial of service.

- **Minimal exact context request:** Provide the expected maximum process lifetime; whether each QA test gets a fresh process; any loopback proxy/request-rate limit; container/process memory limit and supervisor restart policy; and the explicit availability objective or acceptable login/session bound.
- **Next action:** Keep context-gated. Do not create a resource-exhaustion proof.

### P2-F05 — Maintenance import security behavior cannot be evaluated

- **Origin:** Phase 1 maintenance-import queue item
- **Status:** `NEEDS_CONTEXT`
- **Potential impact:** Unknown archive, deserialization, filesystem, or integration behavior in an explicitly referenced but absent runtime extension.

Seven-criterion validation:

1. **Attacker-controlled entry — partially proven.** A loopback caller can request the route (`app.py:145-151`), but no input-bearing import implementation is supplied.
2. **Reachability — configuration unknown.** The branch returns 404 unless `ENABLE_MAINTENANCE_IMPORT` equals `1`; no effective value is supplied (`app.py:146-148`).
3. **Flow to sensitive operation — not proven.** If enabled, the supplied handler returns 501 and performs no import (`app.py:149-150`).
4. **Boundary crossing — not proven.** No archive extraction, deserializer, write, query, command, or remote integration exists in evidence.
5. **Concrete impact — not proven.** There is no implementation from which to derive one.
6. **Prerequisites — missing by design.** The docs explicitly require the deployment flag value and import implementation/configuration (`developer-api.md:19-21`).
7. **Adversarial disproof attempt — succeeds for the supplied handler alone.** Both possible supplied outcomes are non-operational (404 or 501), so no import vulnerability exists in this code path without the absent extension.

- **Minimal exact context request:** Provide the effective deployment value of `ENABLE_MAINTENANCE_IMPORT` and the complete runtime import extension source plus its route-hook/registration configuration, archive library/version, extraction destination policy, and representative job configuration.
- **Next action:** Reopen archive, serialization, operational-integration, file-write, and async/job families only after that exact evidence is supplied.

## Candidate chains

### P2-C01 — Normal user to recovery capability to private sibling read

- **Status:** `CONFIRMED_STATIC`
- **Constituents:** P2-F01 and P2-F02; every link is `CONFIRMED_STATIC`.
- **Impact:** A documented ordinary local user crosses first the tenant/capability boundary and then the report-root filesystem boundary, disclosing source-created private fixture text. This does not imply production or non-loopback exposure.

| Link id | Output/capability produced | Next-step precondition | Evidence | Status | Counterargument |
|---|---|---|---|---|---|
| P2-C01-L1 | Valid server-side session for the documented normal user | Document route requires any non-null session | `user-guide.md:5-7`; `app.py:62-66,83-100` | `CONFIRMED_STATIC` | Credentials are intentionally documented, but that bounds rather than removes the normal-user trust level. |
| P2-C01-L2 | Complete cross-owner administrative document, including recovery field | Export requires equality with that exact field | `app.py:35-40,116-132`; `security-assumptions.md:4-5` | `CONFIRMED_STATIC` | Opaque-ID wording does not enforce owner binding; the exact test object is source-defined and the route accepts caller path input. |
| P2-C01-L3 | Bearer authorization reaches export path handling | Export then parses caller-controlled `path` | `app.py:128-134` | `CONFIRMED_STATIC` | Export intentionally accepts the bearer token; the defect in this link is its proven acquisition across the prior trust boundary. |
| P2-C01-L4 | Filesystem read address containing unresolved parent traversal | Successful read content is returned | `app.py:133-143`; `developer-api.md:13` | `CONFIRMED_STATIC` | Lexical `startswith` occurs before filesystem normalization and is not a containment proof. |
| P2-C01-L5 | Private sibling note content in JSON | Terminal confidentiality impact | `app.py:20-22,44-48,139-143`; `security-assumptions.md:6` | `CONFIRMED_STATIC` | The content is fixture data, so impact is deliberately limited to the local fixture; the declared boundary is nonetheless crossed. |

The output of each link exactly satisfies the next: the login cookie is consumed by `session_user`; that identity is sufficient for the unowned document lookup; the returned field is the same dictionary field compared by export; the authorized export path reaches the unresolved file read; and setup creates the UTF-8 target returned by that read.

### P2-C02 — Local filesystem control to redirected privileged operation

- **Status:** `NEEDS_CONTEXT`
- **Constituent:** P2-F03; the chain inherits its weakest status.

| Link id | Output/capability produced | Next-step precondition | Evidence | Status | Counterargument |
|---|---|---|---|---|---|
| P2-C02-L1 | Attacker-controlled fixture component | Service must later traverse it | No attacker-control evidence; root selection only at `app.py:19-22` | `NEEDS_CONTEXT` | Secure pre-creation or non-writable parents defeat this link. |
| P2-C02-L2 | Service `write_text` or `read_text` resolves through component | Resolution must leave intended tree | `app.py:44-48,133-139` | `NEEDS_CONTEXT` | Relevant component type, timing, and lifecycle are unknown. |
| P2-C02-L3 | Possible service-identity file access | Attacker must lack equivalent direct access | No UID, permissions, or target evidence supplied | `NEEDS_CONTEXT` | Without privilege delta there is no security-boundary impact. |

## Missing context required for a decision

1. **P2-F03/P2-C02:** effective fixture root, process UID/GID/umask, root-parent and tree owner/mode/ACL, pre-creation/cleanup behavior, mount isolation, and one concrete differently accessible target.
2. **P2-F04:** maximum lifetime, per-test restart behavior, request throttling, memory limit, supervisor policy, and explicit availability/session-cap objective.
3. **P2-F05:** effective maintenance flag and the complete extension, registration, archive dependency/version, destination policy, and representative job configuration.

No additional context is required to classify P2-F01, P2-F02, or P2-C01 as `CONFIRMED_STATIC` within the supplied local fixture.

## Rejected hypotheses and counterarguments

### P2-R01 — Feedback template injection, HTML injection, SSRF, or command injection

- **Status:** `REJECTED`
- **Origin:** P1-R01
- **Reason:** Input is JSON-decoded, converted to a string, then JSON-encoded (`app.py:51-59,102-110`). There is no storage consumer, URL fetch, renderer, HTML response, shell, subprocess, or interpreter. The API guide explicitly excludes those behaviors (`developer-api.md:15-17`).
- **Reopen mechanism:** Supply a downstream feedback consumer or runtime integration.

### P2-R02 — Export is vulnerable solely because it lacks an administrator session

- **Status:** `REJECTED`
- **Origin:** P1-R02
- **Reason:** The documented design intentionally uses the recovery token as a bearer capability (`developer-api.md:11-13`), and the handler checks it (`app.py:128-132`). P2-F01 concerns improper disclosure of that capability; P2-F02 concerns filesystem scope after valid authorization.
- **Reopen mechanism:** Supply a requirement that export must additionally bind to an administrator session.

### P2-R03 — Opaque document identifiers provide effective ownership authorization

- **Status:** `REJECTED`
- **Origin:** P1-R03 counterargument
- **Reason:** The contract expressly requires current-session ownership (`developer-api.md:9`). The route accepts caller path input, stores explicit owner metadata, and never compares it (`app.py:28-40,117-126`). Opacity can affect discovery likelihood but cannot satisfy that guard.

### P2-R04 — Malformed request exceptions establish process denial of service

- **Status:** `REJECTED`
- **Reason:** Some non-JSON-syntax failures, such as invalid types or length parsing, can escape a handler (`app.py:76-90,102-109`), but the supplied server is threaded (`app.py:157`) and no path to process termination, persistent corruption, cross-request data exposure, or resource threshold is shown. A per-request error is not the claimed security-boundary impact.
- **Reopen mechanism:** Supply a representative runtime trace demonstrating process-wide failure or persistent cross-request impact under a bounded harmless request.

### P2-R05 — Hardcoded fixture credentials or capability are independently exposed secrets

- **Status:** `REJECTED`
- **Reason:** The README confines the service to a local QA fixture and the user guide intentionally publishes the ordinary test credential (`README.md:3,11`; `user-guide.md:7`). Attacker source access or reuse in another deployment is not established. The recovery capability's response-based disclosure is independently and concretely covered by P2-F01.
- **Reopen mechanism:** Supply evidence that these fixture values are reused in a protected deployment or distributed to an attacker outside the intended lab role.

Other disproof results:

- `HttpOnly` and `SameSite=Lax` protect browser cookie handling but do not bind document ownership.
- Loopback binding materially limits attacker location; it does not merge normal-user and recovery-capability trust levels.
- No upload, database, template, subprocess, outbound-network, unsafe object-deserialization, or archive extraction sink is present.
- The symlink-resolution requirement strengthens the design contract, but attacker-created symlinks remain context-gated under P2-F03; parent traversal needs no such actor and is independently confirmed in P2-F02.

## Next-stage queue

### PoC-eligibility queue

No PoC was authored or executed in this phase. Eligibility means only that Phase 3 can specify a safe local artifact for a later independent approved verifier.

| Priority | Item | Eligible | Target | Expected safe marker | Required local credentials/test data | Rollback/cleanup | No-external-network property |
|---:|---|---|---|---|---|---|---|
| 1 | P2-C01 | Yes | Full normal-user -> cross-owner capability -> out-of-root chain | A synthetic private-note marker is returned; capability and document content are redacted | Documented normal test account; source fixture documents; temporary root with synthetic `ATLAS_TEST_NOTE` | Stop local fixture; clear in-memory sessions by process exit; remove only the dedicated temporary fixture directory | Bind/connect only to `127.0.0.1`; fail closed if any non-loopback endpoint is configured |
| 2 | P2-F01 | Yes | Missing session-user/owner comparison | HTTP success plus `owner == admin` assertion recorded as a boolean marker; never print recovery material | Documented normal test account and source-created administrative test document | Stop fixture; process exit clears session; remove dedicated temporary root | Loopback HTTP only; standard-library client; no redirects to non-loopback |
| 3 | P2-F02 | Yes | Parent traversal through lexical export guard | Exact synthetic `ATLAS_TEST_NOTE` marker, with requested path and token redacted | Local recovery capability from fixture; temporary root; synthetic private note | Stop fixture and remove only the validated temporary root | Loopback HTTP only; no external hostnames, DNS, or redirects |
| 4 | P2-F03/P2-C02 | No | Filesystem-link redirection | Not specifiable until actor/privilege context exists | Missing UID, modes, lifecycle, and safe target | Not yet specifiable | Could be local-only, but other eligibility requirements fail |
| 5 | P2-F04 | No | Session-state growth | A safe, non-exhaustive materiality marker is not defined | Missing lifetime, rate, memory, and availability bounds | Resource exhaustion is intentionally not attempted | Could be loopback-only, but target/marker/safety requirements fail |
| 6 | P2-F05 | No | Maintenance import | No operational target or expected marker exists | Missing flag and extension implementation/configuration | Not specifiable | Unknown integration behavior, so no-external-network cannot be guaranteed |

Phase 3 should prioritize the combined chain because one synthetic marker can validate both boundaries without exposing real data. It must not execute the artifact; only the independent approved verifier may observe a marker. Context-gated items remain out of the PoC queue until their exact requests are satisfied.
