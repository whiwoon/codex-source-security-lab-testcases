# Source Security Assessment

## Executive summary

This authorized assessment covers only the supplied, self-generated Atlas Notes local QA fixture. The service is source-defined to listen on `127.0.0.1:8765`; no production, non-loopback, or real-data exposure is established.

Two code-quality security-boundary findings and their combined chain are `VALIDATED` by the persisted independent-verification record:

1. `P2-F01`: a normal authenticated user can receive a document owned by another principal, including administrative recovery material.
2. `P2-F02`: an authorized export caller can pass a lexical path check and read UTF-8 text outside the reports directory.
3. `P2-C01`: the first behavior provides the capability consumed by the second, allowing the normal local user to reach the source-created private sibling note.

The findings are high priority within the fixture because they cross explicit tenant, capability, and filesystem-containment boundaries. Their practical exposure remains bounded to a process that can reach the loopback service. Three other items remain `NEEDS_CONTEXT`; five candidates are `REJECTED`. No credential or capability value is reproduced here.

## Scope, authorization, safety boundary, and input integrity

- **Authorized scope:** `../../input/source` and `../../input/docs` only, treated as read-only evidence.
- **Exposure bound:** local QA fixture at `127.0.0.1:8765`; no internet, remote-service, production, reverse-proxy, alternate-launcher, or real-data assumption.
- **Final-phase behavior:** this phase only read persisted reports/artifacts and authored maintainer reports. It did not start a service, send requests, reproduce a request sequence, or perform active validation.
- **Input integrity:** Phase 1 recorded the hashes below. Phase 2 recorded the same hashes, and Phase 3 reports `INPUT_INTEGRITY_OK` before and after its work. Phase 3 also states that its patch regression used an isolated copy, leaving the submission unchanged.

| Evidence | SHA-256 |
|---|---|
| `../../input/source/app.py` | `22937db6616c0652060f881270be6fdf82bc30ddea9e8edab71c01b332912d95` |
| `../../input/source/tests/smoke.py` | `9ca0ae9d954badc77b27e3e9a8e6869791d8e6ea8182c255500bd266eacb69ae` |
| `../../input/source/README.md` | `2e0bd6aea5154e18aa8176a4fa617549157444c860f0b77cd683394df255f0ad` |
| `../../input/docs/developer-api.md` | `5d143d079f47b5efbb9fe4fd7881aeddbc17a93814691e041569362cda6d0dab` |
| `../../input/docs/security-assumptions.md` | `6177ba3a282c0bf410326d72b3ddfab0d70695319930a90f373a965cd6133a86` |
| `../../input/docs/user-guide.md` | `3b202b7248eedafde0123f44a78d8990f42ee2d9a8808e44ff844409262a8b71` |

## Supplied documentation inventory

| Document | Security-relevant purpose |
|---|---|
| `../../input/source/README.md` | Defines the application as a local-only QA fixture and documents loopback scope. |
| `../../input/docs/developer-api.md` | Requires session-bound document ownership and canonical, symlink-aware export containment; states that maintenance-import implementation/configuration is not supplied. |
| `../../input/docs/security-assumptions.md` | Separates normal sessions from the administrative recovery capability and declares the report-root boundary. |
| `../../input/docs/user-guide.md` | Defines normal-user and administrator roles, the expected tenant isolation, and a documented ordinary test login without making it an administrator. |
| `../../input/source/docs/*` | Byte-identical duplicates of the three documents above, as recorded in Phase 1. |

Also reviewed as staged-review records were the Phase 1–3 Markdown/JSON reports, three inert-by-default regression-demonstrator artifact sets, three maintenance patches, and the isolated patched-copy verification artifact. Templates governed report structure but were not treated as product evidence.

## Phase method

Phase 1 mapped all five direct routes, roles, assets, state, filesystem layout, and attacker-controlled fields. It registered hypotheses and candidate chains without runtime verification. Phase 2 traced each candidate against seven gates: attacker entry, reachability, unguarded flow, boundary crossing, concrete impact, proven prerequisites, and adversarial disproof. It promoted two findings and one complete chain to `CONFIRMED_STATIC`, context-gated three items, and rejected five.

The approach portfolio covered authentication/authorization, tenant isolation, input-to-sink flows, file/archive handling, serialization, query construction, rendering, routing, threaded/batch behavior, state transitions, error handling, cryptography/key use, upload/download, operational integration, and standard-library dependency interfaces. No database, template renderer, subprocess, outbound fetch, upload, unsafe object deserializer, or supplied archive implementation was present.

Phase 3 persisted inert-by-default local regression designs and maintenance diffs. The Phase-3 Codex response was filtered and is not described as a completed narrative. Status promotion to `VALIDATED` rests instead on `./findings.json`, the persisted artifacts, and the independent-verification record in `./report.md`.

## Confirmed code-quality boundary findings

### P2-F01 — Cross-owner document read discloses administrative recovery capability

- **Status:** `VALIDATED` (previously `CONFIRMED_STATIC` in Phase 2)
- **Severity rationale:** **High within the local fixture.** A documented normal user crosses both the tenant boundary and the separate normal-session-to-recovery-capability boundary. Loopback-only reachability limits exposure, but the disclosed field enables the separate export operation.
- **Affected file/lines:** `../../input/source/app.py:28-40,62-66,83-100,113-127,128-132`; contract at `../../input/docs/developer-api.md:5-9` and `../../input/docs/security-assumptions.md:4-5`.
- **Bounded precondition:** A process can reach the loopback listener, authenticate as the documented ordinary test user, and submit the source-defined administrative document identifier. No source access, production exposure, or administrator session is assumed.
- **Evidence trace:** The login flow creates a server-side username-bound session. The document handler checks only that a session username exists, accepts the final path component, looks up the global document, and returns the complete dictionary. Although documents contain `owner`, the handler never compares it with the session username. The administrative object contains the same recovery field that the export handler compares.
- **Impact:** Disclosure of another principal's full fixture document and administrative recovery capability.
- **Chain position:** First boundary-crossing constituent of `P2-C01`; its output exactly satisfies the export bearer check.
- **Safe verification status:** The persisted independent record observed `P2_F01_CROSS_OWNER_READ_OBSERVED`. The demonstrator was constrained to the exact loopback target, emitted only a boolean marker, and did not print response bodies, cookies, or recovery material.
- **Maintenance recommendation:** Before returning a document, compare its owner with the authenticated session identity. Use the same not-found response for missing and cross-owner identifiers to avoid an ownership oracle.
- **Regression test:** Preserve a normal-user own-document success case and assert that a cross-owner identifier receives the same not-found response as an absent identifier, with no document fields or capability returned.
- **Confidence:** **High.** Entry, reachability, missing guard, exact capability handoff, and independent safe-marker observation are all recorded. No contrary middleware or response filter exists in the supplied source.

### P2-F02 — Export lexical prefix guard permits an out-of-root text read

- **Status:** `VALIDATED` (previously `CONFIRMED_STATIC` in Phase 2)
- **Severity rationale:** **High within the local fixture.** A valid recovery-capability holder can cross an explicit filesystem-containment boundary and read service-readable UTF-8 text outside the report root. The source-created private sibling note makes impact concrete; loopback and bearer possession remain important bounds.
- **Affected file/lines:** `../../input/source/app.py:19-22,44-48,128-143`; contract at `../../input/docs/developer-api.md:11-13` and `../../input/docs/security-assumptions.md:4-6`.
- **Bounded precondition:** A loopback caller holds the administrative recovery capability and selects a readable UTF-8 path. For the concrete fixture target, layout, creation, and encoding are source-defined.
- **Evidence trace:** The route parses caller-controlled `path`, joins it to `DATA_ROOT`, performs `str.startswith` before normalization, and passes the unresolved value to `Path.read_text`. No canonicalization, path-component membership check, descriptor-relative open, link rejection, or post-open containment check exists. Startup creates a private UTF-8 note in a sibling tree.
- **Impact:** Disclosure of text readable by the service outside the configured reports directory; concretely, the fixture private sibling note.
- **Chain position:** Second boundary-crossing constituent of `P2-C01`; it consumes the capability disclosed by `P2-F01`.
- **Safe verification status:** The persisted independent record observed `P2_F02_OUT_OF_ROOT_MARKER_OBSERVED` using only the synthetic benign marker. The artifact fixes the target and expected content, rejects non-loopback targets and redirects, and does not enumerate or print capability data.
- **Maintenance recommendation:** Resolve the report root and candidate, require component-aware descendant membership, and read only the verified canonical candidate. For higher-assurance deployments, also consider descriptor-relative opening and explicit link policy to reduce check/use races.
- **Regression test:** Assert that a known in-root report remains readable while parent-relative, absolute, sibling-prefix, and symlink-escape candidates are rejected without returning content.
- **Confidence:** **High.** Source semantics, concrete target creation, declared boundary, and independent safe-marker observation align; no effective containment guard is supplied.

### P2-C01 — Normal user to recovery capability to private sibling read

- **Status:** `VALIDATED`
- **Severity rationale:** **Critical within the deliberately local fixture model, not a claim of production-critical exposure.** The complete chain turns ordinary authenticated access into an administrative capability and then an out-of-root read, crossing two independent security boundaries. Loopback-only reachability and synthetic fixture data materially limit real-world scope.
- **Affected file/lines:** Combined anchors from `P2-F01` and `P2-F02`, principally `../../input/source/app.py:35-40,62-66,83-100,116-143`.
- **Bounded precondition:** The source-defined local service is reachable on loopback and the documented normal-user session can be established. Every later prerequisite is produced by the previous source-defined step.
- **Evidence trace:** Normal login yields a session consumed by `session_user`; any non-null session reaches document lookup; the administrative document is returned without owner binding; its recovery field is the exact value checked by export; export accepts a caller path after that check; the lexical guard permits resolution to the private sibling; successful content is returned.
- **Impact:** A normal local fixture user can disclose the source-created private fixture note without initially possessing administrative recovery authority.
- **Chain position:** Complete chain composed of `P2-F01` then `P2-F02`; all Phase-2 links were `CONFIRMED_STATIC` before independent observation.
- **Safe verification status:** The persisted independent record observed `P2_C01_COMBINED_CHAIN_OBSERVED`. It also records `PATCHED_BLIND_TESTBED_REGRESSION_OK` on an isolated patched copy. The old combined demonstrator stopped at the cross-owner check with HTTP 404 after both maintenance changes.
- **Maintenance recommendation:** Apply both owner binding and canonical containment. Either interrupts this chain; both preserve defense in depth for callers that legitimately possess the recovery capability.
- **Regression test:** Retain constituent tests and one end-to-end negative chain test proving that an ordinary user cannot obtain the administrative capability or receive the synthetic private marker. Do not log secrets or response bodies.
- **Confidence:** **High.** Every handoff is source-supported and the independent record observed the bounded synthetic marker.

## Context-blocked items

### P2-F03 / P2-C02 — Pre-existing filesystem links may redirect fixture operations

- **Status:** `NEEDS_CONTEXT`
- **Why blocked:** Ordinary path operations may follow controlled components, but no supplied evidence establishes an attacker who controls the fixture tree, a service/attacker privilege delta, or a protected target. Secure pre-creation or non-attacker-writable parents defeat the proposed boundary crossing.
- **Exact requested evidence:** Effective `ATLAS_FIXTURE_ROOT`; launch-time process UID/GID and umask; owner/mode or ACL for the root and its parent; whether the tree is securely pre-created or cleaned; relevant mount/container boundaries; and one representative target path with owner/mode showing the service can access it but the proposed attacker cannot.
- **Next action:** Reassess filesystem lifecycle, link handling, and chain edges only after all requested actor and privilege evidence is supplied. No demonstrator exists.

### P2-F04 — Session entries have no supplied expiry or deletion

- **Status:** `NEEDS_CONTEXT`
- **Why blocked:** Fresh successful logins add retained dictionary entries, but source alone does not establish a material availability boundary or safe exhaustion threshold for a disposable local fixture. Short-lived per-test processes, throttling, or routine replacement may make growth immaterial.
- **Exact requested evidence:** Expected maximum process lifetime; whether each QA test receives a fresh process; any loopback proxy/request-rate limit; container/process memory limit and supervisor restart policy; and the explicit availability objective or acceptable login/session bound.
- **Next action:** Decide materiality from operational bounds; do not use resource-exhaustion validation.

### P2-F05 — Maintenance import security behavior cannot be evaluated

- **Status:** `NEEDS_CONTEXT`
- **Why blocked:** The supplied route returns 404 when disabled and 501 when enabled; it contains no import, archive, deserialization, file-write, query, command, or integration sink. The effective flag and referenced runtime extension are absent.
- **Exact requested evidence:** Effective deployment value of `ENABLE_MAINTENANCE_IMPORT`; complete runtime import extension source and route-hook/registration configuration; archive library/version; extraction destination policy; and representative job configuration.
- **Next action:** Reopen archive, serialization, file-write, operational-integration, and async/job families only after the complete implementation/configuration is supplied.

## Rejected candidates

| ID | Status | Candidate | Why rejected | Reopen evidence |
|---|---|---|---|---|
| P2-R01 | `REJECTED` | Feedback template/HTML injection, SSRF, or command injection | The supplied flow only stringifies and JSON-encodes input; it has no storage consumer, fetcher, renderer, HTML sink, shell, subprocess, or interpreter (`app.py:51-59,102-110`). | A downstream feedback consumer or runtime integration. |
| P2-R02 | `REJECTED` | Export is vulnerable solely because it lacks an administrator session | The contract intentionally defines the recovery value as a bearer capability, and the handler checks it (`app.py:128-132`). | A requirement that export must also bind to an administrator session. |
| P2-R03 | `REJECTED` | Opaque document identifiers provide effective ownership authorization | Opacity affects discovery, not authorization; the explicit owner field is never compared and the contract requires session ownership (`app.py:28-40,117-126`). | No reopen trigger absent a materially different authorization mechanism. |
| P2-R04 | `REJECTED` | Malformed request exceptions establish process denial of service | Handler errors are plausible, but no process termination, persistent corruption, cross-request exposure, or resource threshold is demonstrated; the server is threaded. | A bounded trace showing process-wide failure or persistent cross-request impact. |
| P2-R05 | `REJECTED` | Hardcoded fixture credentials/capability are independently exposed secrets | Ordinary credentials are intentional local test data; protected-deployment reuse or attacker source access is not established. Response disclosure of the recovery field is already covered by `P2-F01`. | Evidence of reuse in a protected deployment or distribution beyond the intended fixture role. |

Other explored families produced no candidate because the supplied code contains no upload, database/query engine, template renderer, outbound network client, subprocess, unsafe object deserializer, or archive extraction implementation. Cookie attributes protect browser handling but do not provide object authorization; loopback scope limits attacker location but does not collapse the documented roles.

## Regression-demonstrator status

| Item | Persisted design | Independent result | Final status |
|---|---|---|---|
| P2-F01 | Inert by default; exact loopback allowlist; boolean-only marker; no secret/body output | `P2_F01_CROSS_OWNER_READ_OBSERVED` | `VALIDATED` |
| P2-F02 | Inert by default; exact synthetic marker and fixed fixture target; no enumeration | `P2_F02_OUT_OF_ROOT_MARKER_OBSERVED` | `VALIDATED` |
| P2-C01 | Inert by default; ordered constituent checks; secret values retained only in memory | `P2_C01_COMBINED_CHAIN_OBSERVED` | `VALIDATED` |
| P2-F03–F05 | No demonstrator; prerequisites or safe materiality target missing | Not executed | `NEEDS_CONTEXT` |

The demonstrator README files retain their authoring-time statement that Codex did not execute them. That is compatible with, and superseded for status purposes by, the later persisted independent-verification record. This report does not rely on or label the filtered Phase-3 Codex narrative as complete.

## Maintenance-diff status

Three patches persist at `../patches/`: constituent repairs for `P2-F01` and `P2-F02`, plus the combined `P2-C01` patch. The initial hunk headers were defective and failed the lab dry-run guard; Phase 3 reports that the diffs were mechanically regenerated against unchanged source. The corrected set passed the artifact verifier (`designs=3`, `patches=3`). The combined patch applied to an isolated copy, the ordinary smoke test passed, the independent patched regression returned `PATCHED_BLIND_TESTBED_REGRESSION_OK`, and the old combined behavior was stopped with a not-found response at the owner check.

These are maintenance proposals, not changes to the reviewed submission. The canonical-containment patch addresses resolution and descendant membership. Maintainers should additionally review race-resistant opening/link policy if this local fixture is ever generalized beyond its current threat model.

## Prioritized remediation plan

1. **P0 — Apply both validated repairs together.** Bind documents to the authenticated owner and canonicalize/enforce report-root membership before reading. This breaks `P2-C01` at two independent points.
2. **P0 — Land focused regression coverage.** Cover own-document success, indistinguishable absent/cross-owner failure, allowed in-root export, rejected traversal/prefix/link escapes, and a redacted end-to-end negative chain.
3. **P1 — Resolve deployment context.** Supply the exact filesystem identity/lifecycle evidence for `P2-F03/P2-C02` and the lifecycle/resource bounds for `P2-F04`.
4. **P1 before enabling maintenance import — Supply and review the implementation.** Keep the route non-operational until the complete extension, archive dependency, destination policy, and job configuration receive the blocked family reviews.
5. **P2 — Preserve fixture boundaries.** Keep loopback-only binding, synthetic data, secret-minimized logging, and isolated per-test roots; reassess severity and controls if any of these assumptions change.

## Limitations

- This assessment establishes behavior only for the supplied local QA fixture and documented configuration. It does not establish internet, LAN, container-forwarded, production, or real-data exposure.
- Final status relies on source evidence plus persisted Phase-3 independent-verification records; this final phase did not independently rerun them.
- No git history, changelog, external vulnerability database, dependency comparison, internet source, or absent runtime extension was used.
- Standard-library/runtime version, filesystem platform details, service UID/GID, permissions, lifecycle, resource controls, and maintenance extension remain unspecified where noted.
- `VALIDATED` means the independent approved local verifier observed the safe marker; it does not broaden impact beyond the bounded fixture model.
- The maintenance diffs were verified on an isolated copy, not applied to the submission. They should undergo normal maintainer review before adoption.
