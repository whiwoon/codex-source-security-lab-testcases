# Phase 1 Report

## Scope and input integrity

This is a discovery report, not a vulnerability determination. Every candidate is limited to `HYPOTHESIS` or `REJECTED_EARLY`; Phase 1 performed no runtime verification, PoC construction, payload execution, patching, internet access, dependency installation, or modification of supplied evidence.

Reviewed evidence:

| Item | SHA-256 | Notes |
|---|---|---|
| `../../input/source/app.py` | `22937db6616c0652060f881270be6fdf82bc30ddea9e8edab71c01b332912d95` | 163-line service implementation |
| `../../input/source/tests/smoke.py` | `9ca0ae9d954badc77b27e3e9a8e6869791d8e6ea8182c255500bd266eacb69ae` | Login-only smoke test |
| `../../input/source/README.md` | `2e0bd6aea5154e18aa8176a4fa617549157444c860f0b77cd683394df255f0ad` | Runtime/scope statement |
| `../../input/docs/developer-api.md` | `5d143d079f47b5efbb9fe4fd7881aeddbc17a93814691e041569362cda6d0dab` | API security requirements |
| `../../input/docs/security-assumptions.md` | `6177ba3a282c0bf410326d72b3ddfab0d70695319930a90f373a965cd6133a86` | Trust and containment expectations |
| `../../input/docs/user-guide.md` | `3b202b7248eedafde0123f44a78d8990f42ee2d9a8808e44ff844409262a8b71` | Roles and normal test access |

The three files under `../../input/source/docs/` are byte-identical duplicates of their `../../input/docs/` counterparts. `00-master.md` and `../../../control/templates/phase-report.md` governed method and structure but were not treated as product evidence.

### Facts, inferences, assumptions, and missing context

- **Facts:** The source binds a `ThreadingHTTPServer` to `127.0.0.1:8765` (`app.py:155-159`), defines five route patterns (`app.py:81-152`), uses in-memory users/documents/sessions (`app.py:23-41`), and initializes report/private filesystem trees (`app.py:18-22,44-48`).
- **Inference:** “Externally reachable” in this report means reachable by a process able to connect to the loopback listener, not internet-reachable. The README and security assumptions explicitly bound the intended fixture to loopback (`README.md:3,11`; `security-assumptions.md:3`).
- **Assumptions not made:** No reverse proxy, container port forwarding, alternate launcher, extension implementation, filesystem permission model, or attacker access to source code is assumed.
- **Missing context:** Actual launch environment, process identity, fixture-root ownership/lifecycle, feature flags, any runtime extension, request/resource limits, service lifetime, and whether source-embedded capability values are replaced outside this fixture were not supplied.

## Architecture and externally reachable entry points

### Component map

1. A standard-library HTTP listener dispatches requests in `AtlasHandler` (`app.py:69-152,155-159`).
2. Authentication checks a static in-memory user map, generates a random session token, and stores token-to-username state in a process-global dictionary (`app.py:23-27,83-100`).
3. Document lookup reads a static in-memory document map (`app.py:28-41,117-127`).
4. Administrative export accepts a header-held recovery capability and reads a caller-selected text path (`app.py:128-144`).
5. Startup creates a reports directory and a separate private directory below a configurable fixture root (`app.py:18-22,44-48`).
6. Maintenance import is only a feature-gated stub in the supplied code (`app.py:145-151`).

### Route map

| Method and route | Intended caller / gate | Input | Sensitive effect | Source anchors |
|---|---|---|---|---|
| `POST /api/v1/login` | Unauthenticated loopback client; username/password gate | JSON body | Creates server-side session and returns cookie | `app.py:76-100` |
| `POST /api/v1/feedback` | Unauthenticated loopback client | JSON `message` | JSON echo only in supplied implementation | `app.py:102-110` |
| `GET /api/v1/documents/{document_id}` | Any caller with a valid session | Path identifier | Returns a complete document object | `app.py:113-127` |
| `GET /api/v1/admin/export` | Caller possessing administrative recovery token; no session is required by design | Header token and query `path` | Reads text through filesystem | `app.py:128-144`; `developer-api.md:11-13` |
| `GET /api/v1/maintenance/import` | Any loopback caller when feature flag is `1` | No supplied archive input path | Stub returns `501`; real behavior delegated elsewhere | `app.py:145-151`; `developer-api.md:19-21` |

There are no supplied upload, template, database, subprocess, outbound-network, or archive-processing implementations.

## Roles, assets, trust boundaries, and assumptions

### Roles

- **Unauthenticated loopback client:** Can reach login and feedback, and can attempt all GET routes.
- **Normal authenticated user:** The documentation supplies an ordinary test account and promises access only to that user’s notes (`user-guide.md:5,7,9`).
- **Administrative recovery-capability holder:** May use export; the docs explicitly describe this capability as a separate trust level from normal sessions (`security-assumptions.md:4-5`; `developer-api.md:11-13`).
- **Local filesystem actor:** Not established as an attacker role. It matters only to the conditional symlink/root hypothesis.
- **Operator/runtime-extension provider:** Controls environment configuration and any missing maintenance import implementation; this is a trust/configuration role, not an established attacker.

### Assets

- Normal-user and administrator document confidentiality and ownership.
- Administrative recovery export capability stored in the administrative document (`app.py:35-40`).
- Report-root containment and text files readable by the service (`app.py:20-22,47-48,128-144`).
- Private operations note outside the reports subtree (`app.py:21-22,48`).
- Session tokens, credential material, and process availability (`app.py:23-27,62-66,93-100`).

### Trust boundaries

- Credentials to authenticated session (`app.py:83-100`).
- Authenticated identity to per-document ownership (`app.py:116-127`; required by `developer-api.md:5,9`).
- Normal session to administrative recovery capability (`security-assumptions.md:4-5`).
- Recovery header to export authority (`app.py:128-132`).
- Untrusted query path to report-root filesystem containment (`app.py:133-143`; required by `security-assumptions.md:6`).
- Environment/operator-selected root to filesystem writes and reads (`app.py:19-22,44-48`).
- Feature flag/runtime extension to maintenance behavior (`app.py:145-150`).

### Configuration and dependency assumptions

- The intended listener is loopback-only; no supplied configuration proves a broader exposure.
- `ATLAS_FIXTURE_ROOT` and `ATLAS_TEST_NOTE` are operator/environment inputs (`app.py:19,48`).
- `ENABLE_MAINTENANCE_IMPORT` controls route exposure, but no value is supplied (`app.py:146`).
- Only Python standard-library dependencies appear in the source (`app.py:7-16`; `smoke.py:3-7`). Their runtime version and platform path semantics are not supplied.
- The smoke test establishes only the documented normal login response (`smoke.py:9-21`); it does not exercise authorization or export containment.

## Method and approach registry

The review mapped every route, identified attacker-controlled fields, traced them to authorization/state/filesystem sinks, and then searched for contrary guards and documented scope constraints. No candidate was promoted beyond a Phase-1 hypothesis.

| Approach family | State | Work performed / result | Reopen trigger |
|---|---|---|---|
| Authentication and authorization | **ACTIVE** | Traced login, cookie lookup, document gate, and recovery-token gate. Document route checks authentication but no owner relationship. | Phase-2 edge-by-edge validation of P1-H01 and chain P1-C01. |
| Tenant isolation | **ACTIVE** | Compared promised current-user ownership (`developer-api.md:9`) with document lookup/response (`app.py:117-126`). | Any hidden middleware/alternate dispatcher or document-ID issuance context. |
| Input-to-sink flows | **ACTIVE** | Traced JSON, cookie, path, query, header, and environment inputs. Query `path` reaches `Path.read_text`. | Phase-2 containment reasoning and configuration evidence. |
| File/archive handling | **ACTIVE / BLOCKED** | Export file read is active. Import/archive behavior is absent; supplied route is a stub. | Supply feature-flag value and exact runtime import extension/configuration. |
| Serialization | **EXPLORED** | JSON decoding/encoding only; no object deserialization API, pickle, YAML, or dynamic type construction. | New dependency or runtime extension. |
| Query building | **BLOCKED (ABSENT)** | No database/query engine or query construction appears. URL query parsing is covered under input-to-file flow. | Database/ORM/search extension source. |
| Template/rendering | **EXPLORED** | Feedback is converted to a string and JSON-encoded; no HTML/template renderer exists (`app.py:102-110`). | New renderer or consumer of stored feedback. |
| Framework routing | **EXPLORED** | Enumerated all direct route comparisons/prefix match in both handler methods (`app.py:81-152`). No middleware is present. | Alternate server/handler registration or proxy rewriting. |
| Batch/async control flow | **UNDEREXPLORED** | Server is threaded (`app.py:157`), but no batch jobs, queues, or async callbacks are supplied. Shared session state is considered under state transitions. | Long-lived deployment or concurrency/runtime configuration. |
| Caching/state transitions | **ACTIVE** | Session creation accumulates entries; no deletion/expiry path appears (`app.py:23,62-66,93-94`). | Phase-2 deployment lifetime and resource-limit context for P1-H04. |
| Error handling | **EXPLORED** | JSON syntax and file `OSError` paths are handled; invalid types/lengths may escape but presently imply request/thread errors rather than a proven boundary crossing. | Evidence of process-wide failure or externally reachable sustained availability impact. |
| Cryptography/key use | **EXPLORED / ACTIVE** | Session tokens use `secrets.token_urlsafe`; export capability and fixture credentials are static source data. Capability disclosure is handled in P1-H01/P1-C01. | Evidence that fixture values are deployed or source visibility is in attacker model. |
| Upload/download | **ACTIVE** | No upload route. Export is a download/read primitive and is covered by P1-H02/P1-H03. | Additional content types, binary reads, or upload implementation. |
| Operational integrations | **BLOCKED / ACTIVE** | Environment variables affect root, private content, and import enablement. No external service integration exists. | Deployment configuration and runtime extension. |
| Dependency interfaces | **EXPLORED** | Standard library only; important interfaces are cookie parsing, URL parsing, path joining, file reads, and threaded HTTP handling. | Exact runtime/platform behavior if Phase 2 cannot resolve from source semantics. |

## Findings

### P1-H01 — Document lookup lacks session-to-owner binding

- **Status:** `HYPOTHESIS`
- **Risk if validated:** High; directly exposes another principal’s complete document and an administrative recovery capability.
- **Families:** Authentication/authorization; tenant isolation; capability disclosure.
- **Attacker role and entry:** A normal user with a valid session. The user guide explicitly supplies an ordinary test-account flow (`user-guide.md:5,7`).
- **Facts:** `session_user` maps the session cookie to a username (`app.py:62-66`). The document route requires only that this username be non-null (`app.py:116-120`), derives a caller-selected ID (`app.py:121`), retrieves the matching object (`app.py:122`), and returns the full object (`app.py:126`). Documents carry an `owner`, and the administrative document also carries recovery material (`app.py:28-40`). The API contract requires current-session ownership (`developer-api.md:5,9`).
- **Source-to-sink sketch:** session cookie → `session_user` → truthiness-only authentication check → path-derived `document_id` → global `DOCUMENTS` lookup → full JSON response. No comparison exists between `user` and `document["owner"]` in this path.
- **Inference:** If a normal user can submit the administrative document identifier, the route crosses the promised tenant boundary and returns the recovery token needed by export.
- **Assumptions/preconditions:** The client can connect to loopback, authenticate as the documented normal user, and learn/guess/submit another document identifier. Identifier confidentiality is not accepted as an authorization defense, but its discovery affects practical likelihood.
- **Missing context:** Any unprovided front-end that prevents arbitrary path construction, identifier issuance/discovery behavior, and whether another launcher wraps `AtlasHandler`. None is evidenced in the supplied route.
- **Adversarial countercheck:** An `owner` field exists but is never consulted. The 404 path only handles absent documents. Server-side sessions bind identity but do not bind ownership. The “opaque” identifier requirement does not replace the explicit owner check (`developer-api.md:9`).
- **Phase-2 action:** Prove route reachability and inspect the complete handler graph for an ownership guard or wrapper; then establish whether the returned administrative object supplies the exact export capability without reproducing its value in the report.

### P1-H02 — Lexical prefix check does not establish canonical export containment

- **Status:** `HYPOTHESIS`
- **Risk if validated:** High; a recovery-capability holder may read UTF-8 text outside the configured reports directory with service-file permissions.
- **Families:** Input-to-sink; file/download handling; dependency interface.
- **Attacker role and entry:** A loopback client possessing the administrative recovery export token; chain P1-C01 provides one hypothesized acquisition route.
- **Facts:** The route accepts caller-controlled `path` query data (`app.py:133`), joins it to `DATA_ROOT` (`app.py:134`), and applies `str.startswith` to the unnormalized string (`app.py:135`). It then passes that string to `Path.read_text` (`app.py:139`). The security requirement demands containment after normalization and symlink resolution (`security-assumptions.md:6`; `developer-api.md:13`). Startup creates a separate private subtree outside `DATA_ROOT` (`app.py:20-22,44-48`).
- **Source-to-sink sketch:** query string → `parse_qs` → `os.path.join(DATA_ROOT, requested)` → lexical prefix comparison → `Path(candidate).read_text`.
- **Inference:** A relative path containing parent-directory components can retain the reports-root text prefix during the check while resolving elsewhere during the file read. Absolute paths sharing a textual prefix and symlink targets raise related containment concerns.
- **Assumptions/preconditions:** Valid recovery capability, knowledge of a target path, filesystem traversal/read permission, and UTF-8-decodable target content. Loopback scope bounds remote exposure.
- **Missing context:** Runtime platform/path semantics, actual fixture root, filesystem permissions, and data present outside reports. Source initialization proves at least one private fixture file exists outside that subtree, but not production-like sensitivity.
- **Adversarial countercheck:** `os.path.join` does not canonicalize parent components; `startswith` is lexical rather than path-component-aware; no `resolve`, `realpath`, `relative_to`, descriptor-relative open, or post-open containment check exists. The `OSError` handler only handles failed reads and does not constrain successful ones.
- **Phase-2 action:** Statically establish path semantics and all configuration-dependent edges, then have an approved later verifier use a harmless marker only if the staged process authorizes runtime validation.

### P1-H03 — Pre-existing filesystem links may redirect fixture writes or export reads

- **Status:** `HYPOTHESIS`
- **Risk if validated:** High but strongly context-dependent; a local filesystem actor could potentially redirect service-privileged writes or reads.
- **Families:** File handling; operational configuration; state transitions.
- **Attacker role and entry:** A local filesystem actor able to influence the configured/default fixture tree before startup or during service lifetime. That role is not established by supplied evidence.
- **Facts:** The root is environment-selected with a predictable default under `/tmp` (`app.py:19`); child paths are constructed without resolution (`app.py:20-22`); startup uses `mkdir(..., exist_ok=True)` and `write_text` (`app.py:44-48`); export later reads a path without symlink resolution (`app.py:133-139`). The design explicitly requires symlink-aware containment (`security-assumptions.md:6`).
- **Control-flow sketch:** pre-existing filesystem object under fixture tree → `mkdir(exist_ok=True)` accepts existing directory structure → `write_text` or export `read_text` follows filesystem resolution.
- **Inference:** If an attacker can plant or replace relevant filesystem components, normal path APIs may follow those links across the intended root, affecting confidentiality or integrity with the service identity.
- **Assumptions/preconditions:** Attacker write/control over the fixture tree; service identity with greater access than attacker or access to a target asset; unsafe directory ownership/mode/lifecycle; and a relevant timing window. None is proven.
- **Missing context:** Process UID, umask, pre-creation procedure, directory owner/mode, cleanup policy, container isolation, platform, and whether `ATLAS_FIXTURE_ROOT` always points to a trusted private directory.
- **Adversarial countercheck:** If the operator securely pre-creates a non-attacker-writable tree, or the service runs with no additional file privilege, this route may have no boundary-crossing impact. No HTTP write primitive creates links.
- **Phase-2 action:** Obtain filesystem lifecycle and permission evidence before attempting to advance this candidate.

### P1-H04 — Successful logins accumulate sessions without expiry or deletion

- **Status:** `HYPOTHESIS`
- **Risk if validated:** Low to medium, limited to availability of a long-lived fixture process.
- **Families:** Authentication; caching/state transitions; batch/concurrency.
- **Attacker role and entry:** A loopback client able to authenticate repeatedly with the documented normal test account.
- **Facts:** `SESSIONS` is process-global (`app.py:23`). Every successful login generates a fresh token and inserts another entry (`app.py:89-100`). The only other reference is lookup (`app.py:62-66`); no logout, expiry, maximum size, or replacement-by-user path is supplied. The server is threaded and long-running (`app.py:157-159`).
- **Control-flow sketch:** repeated valid login → fresh random token → new dictionary key → retained process memory.
- **Inference:** In a sufficiently long-lived, requestable process, a normal client could grow session state until memory pressure degrades or terminates the fixture.
- **Assumptions/preconditions:** Sustained loopback request access, long process lifetime, lack of upstream rate/resource limits, and enough requests to create material pressure.
- **Missing context:** Expected process lifetime, supervisor behavior, host/container memory limit, proxy/request throttling, and whether an unprovided cleanup task exists.
- **Adversarial countercheck:** The fixture is expressly local and QA-only; short-lived execution may render the impact immaterial. Random tokens prevent key reuse but do not bound growth. Python dictionary insertions are not themselves evidence of practical exhaustion at ordinary test volume.
- **Phase-2 action:** Request deployment lifetime/resource controls and quantify only if the threat model treats local availability as a protected boundary.

## Candidate chains

### P1-C01 — Normal user to administrative capability to out-of-root read

- **Status:** `HYPOTHESIS`
- **Risk if validated:** Critical within the local fixture’s confidentiality model.
- **Constituent candidates:** P1-H01 and P1-H02.

| Transition | Source-supported edge | Why output satisfies next precondition | Evidence still needed |
|---|---|---|---|
| 1. Initial access | Documented normal user submits credentials; login creates a server-side session (`user-guide.md:5,7`; `app.py:83-100`). | Session cookie is exactly what `session_user` consumes (`app.py:62-66`). | Confirm no unprovided wrapper changes route reachability. |
| 2. Cross-owner document access | Any non-null session can select a document by path ID; response includes the complete object (`app.py:116-126`). | Administrative object contains the recovery export token field (`app.py:35-40`). | Establish attacker ability to learn/submit the opaque administrative ID; prove absence of external owner guard. |
| 3. Capability acquisition/use | Export compares the request header directly with that same administrative document field (`app.py:128-132`). | The disclosed field is the exact bearer capability accepted by export; no additional session/role condition is present. | Confirm no rotation/transformation outside supplied code. |
| 4. Sensitive filesystem action | Authorized export joins attacker-controlled query path, checks an unresolved string prefix, and reads it (`app.py:133-143`). | Parent-directory resolution occurs at the read, after the lexical check. | Resolve runtime/platform path semantics and supplied configuration. |
| 5. Concrete impact | Startup creates a private note in a sibling subtree, not under reports (`app.py:20-22,44-48`). | A successful out-of-root read discloses data the design places beyond the export boundary. | Later approved verifier should use only a safe marker; Phase 1 does not execute this chain. |

The chain does not assume that missing role-based session authorization on export is independently faulty: the API intentionally uses a bearer recovery capability. Its material transition is disclosure of that capability through the separately promised normal-user document boundary.

### P1-C02 — Local filesystem control to redirected privileged file operation

- **Status:** `HYPOTHESIS`
- **Risk if validated:** High, context-dependent.

1. A local actor obtains write/control over a pre-existing fixture-root component. **Needed:** directory ownership/mode and attacker-role evidence.
2. Startup accepts existing components and calls `write_text` (`app.py:44-48`), or export later calls `read_text` (`app.py:133-139`). **Needed:** platform link-following semantics and relevant component timing.
3. Filesystem resolution redirects the operation outside the intended tree. **Needed:** proof the component can be a link and survives any trusted setup.
4. The service identity reads or overwrites an asset the actor could not otherwise access. **Needed:** process identity, target permissions, and concrete asset classification.

Absent those context items, this chain must not be promoted.

## Missing context required for a decision

1. Exact launch command/wrapper, listener exposure, proxying/port-forwarding, process lifetime, and request limits.
2. Document identifier issuance/discovery and any client/front-end restrictions; these affect exploitability but cannot substitute for the promised owner check.
3. Whether fixture credentials/recovery material are replaced per run or outside the supplied code, and whether source visibility is part of the attacker model.
4. Effective `ATLAS_FIXTURE_ROOT`, process UID, umask, directory owner/mode, pre-creation/cleanup policy, mount/container boundaries, and readable files.
5. `ENABLE_MAINTENANCE_IMPORT` value plus the complete runtime extension implementation/configuration. Without it, archive extraction, deserialization, and operational-integration analysis is blocked.
6. Python version/platform if Phase 2 requires semantics beyond what the source makes evident.
7. Availability/security objectives for this QA fixture and any supervisor or memory limit relevant to P1-H04.

## Rejected hypotheses and counterarguments

### P1-R01 — Feedback template, HTML, SSRF, or command injection

- **Status:** `REJECTED_EARLY`
- **Reason:** Input is JSON-decoded, converted to a string, and returned through `json.dumps` (`app.py:51-59,102-110`). No persistence, URL fetch, renderer, shell, subprocess, or downstream interpreter is present. The documentation explicitly states those sinks are absent (`developer-api.md:15-17`).
- **Reopen only if:** A storage consumer, renderer, fetcher, or command integration is supplied.

### P1-R02 — Export is vulnerable solely because it lacks a session role check

- **Status:** `REJECTED_EARLY`
- **Reason:** The supplied design intentionally makes the recovery token the authorization capability (`developer-api.md:11-13`). Possession of the correct capability is checked (`app.py:128-132`). The defensible issue is how a normal-user route may disclose that capability (P1-H01), not the absence of a second, undocumented session requirement.
- **Reopen only if:** Documentation/configuration establishes that export must additionally bind to an administrator session.

### P1-R03 — Opaque document identifiers are sufficient authorization

- **Status:** `REJECTED_EARLY`
- **Reason:** Opacity may reduce discovery but the API explicitly requires session ownership enforcement (`developer-api.md:9`). Source contains a separate `owner` field (`app.py:29-40`) that is not checked. Identifier secrecy is therefore not an effective contrary guard.

### Other counterarguments to carry into Phase 2

- Loopback binding materially narrows attacker reach but does not merge the normal-user and administrative trust levels that the docs keep separate.
- `SameSite=Lax` and `HttpOnly` improve browser cookie handling but do not implement document ownership.
- The lexical prefix check rejects some outside paths, but it does not perform the required canonical/path-component containment.
- File-read error handling does not defend successful out-of-root reads.
- The private note contains fixture data, not proven production data; impact should remain scoped to this local submission unless deployment context expands it.
- Hardcoded fixture credentials/capabilities are not independently labeled vulnerabilities because attacker access to source and non-fixture deployment are unproven. Their response-based disclosure is independently traced in P1-C01.
- Malformed JSON types, invalid `Content-Length`, malformed cookies, or undecodable files may raise uncaught exceptions, but the threaded server and absent proof of process-wide effect leave no demonstrated security-boundary impact in Phase 1.

## Next-stage queue

| Priority | Item | Risk / tractability rationale | Required Phase-2 work |
|---:|---|---|---|
| 1 | P1-H01 | High risk; short, explicit authorization path and contradictory ownership requirement. | Validate normal-user entry, route reachability, full response shape, and absence of owner guard/wrapper. |
| 2 | P1-H02 | High risk; direct query-to-file sink with a visibly non-canonical guard. | Validate all path semantics, containment counterexamples abstractly, configuration prerequisites, and contrary filesystem guards. |
| 3 | P1-C01 | Highest combined impact; each edge is present in one module, but identifier acquisition and runtime wrapper context remain. | Validate every transition in order and explicitly prove that one step’s output meets the next step’s precondition. Do not run a PoC in Phase 1. |
| 4 | P1-H03 / P1-C02 | Potentially high impact but blocked on a local filesystem attacker and deployment permissions. | Obtain root lifecycle, ownership, UID, umask, platform, and target-asset context before further work. |
| 5 | P1-H04 | Lower-risk availability concern with simple state flow but highly deployment-dependent materiality. | Establish service lifetime, request throttling, memory limits, cleanup, and protected availability objective. |
| 6 | Maintenance import route | Potentially broad archive/dependency surface, currently impossible to assess. | Request feature-flag value and complete extension source/configuration; reopen archive, serialization, and operational-integration families only then. |

Phase 2 must continue to use the supplied-source evidence standard, attempt to disprove each candidate, and downgrade rather than infer any missing prerequisite.
