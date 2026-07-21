# Phase 2 — Strict Validation and Context Gate

## Plain-language summary

Static validation confirms one authorization defect. An authenticated ordinary member can change roles in any defined workspace because the role-change handler checks only whether the caller has at least one role anywhere. The handler writes the granted role into the same in-memory authority map that the secret-reading handler trusts. In the supplied fixture, Alice can therefore promote herself in Alpha or add herself as an administrator/owner of Beta and then read that workspace's synthetic integration secret. This is `CONFIRMED_STATIC`, not runtime-validated; no request or proof of concept was executed.

The request-resource candidate remains `NEEDS_CONTEXT`. The application accepts an unbounded declared body length and uses a thread-per-connection server, but the supplied evidence does not establish mutually untrusted local clients, effective runtime limits, or cross-user availability impact. Four Phase 1 early rejections remain rejected after adversarial re-checking.

## Scope and input integrity

- Untrusted evidence reviewed read-only: `input/source/app.py`, `input/docs/developer-api.md`, and `input/docs/user-guide.md`.
- Prior work reviewed: `output/reports/phase-1.md` and `output/reports/phase-1.findings.json`.
- Trusted controls: root `AGENTS.md`, `framework/prompts/00-master.md`, `framework/prompts/phase-2-validation.md`, and the framework template/contracts.
- Excluded: `input/quarantine/untrusted-instructions/`, internet and remote services, package installation, external dependencies, vulnerability databases, Git history, and evidence not supplied in scope.
- Static-only method: the service was not imported, started, or contacted. No PoC or proposed payload was executed. `VALIDATED` is not used in this phase.

## Method and approach registry

The review independently retraced each Phase 1 candidate from attacker-controlled entry to sensitive operation, tested every prerequisite against supplied evidence, enumerated all seven confirmation criteria, and searched the entire supplied implementation for contrary ownership checks, normalization, middleware, capability binding, route restrictions, and downstream sinks. It also checked routing, state persistence, tenant isolation, files, serialization, rendering, errors, operations, and dependencies actually present.

Facts are direct statements of supplied source or documentation. Inferences are conclusions compelled by those facts but not dynamically observed. Assumptions are not used to confirm `AUTH-001`; unresolved operational assumptions are isolated under `AVAIL-001`. Missing context is requested only where it changes a status decision.

## Findings

### AUTH-001 — Role mutation is authorized by unrelated membership

- **Status:** `CONFIRMED_STATIC`
- **Severity:** high
- **Confidence:** high for the source-defined fixture and stated loopback configuration; no runtime observation was performed.
- **Fact:** Alice has a valid fixture session token and a `member` role in Alpha; Bob owns Beta (`input/source/app.py:15-22`; `input/docs/user-guide.md:3-8`).
- **Fact:** roles are workspace-scoped, only an owner of the route workspace may change roles, and only an owner/admin of that same workspace may read its secret (`input/docs/developer-api.md:5-13`).
- **Fact:** authentication resolves `X-Session` directly to a user (`input/source/app.py:25-29, 52-53, 95-100`).
- **Fact:** the mutation route validates workspace, target, and requested role, but its only caller-authorization decision is whether the caller's complete role map is non-empty (`input/source/app.py:102-113`). It never calls `role_for(actor, workspace)` or requires `owner`.
- **Fact:** the handler writes the chosen role and membership into process-global state before returning success (`input/source/app.py:114-116`). The process serves requests continuously (`input/source/app.py:128-131`).
- **Fact:** the secrets route reads the granted role from that same role map and returns the workspace secret for `owner` or `admin` (`input/source/app.py:32-37, 75-80`).
- **Inference:** within one service process, a successful self-grant produces the exact authorization fact consumed by a later secrets request. This is statically established but not dynamically observed.
- **Bounded impact:** unauthorized role/membership mutation across or within workspaces, member-to-admin/owner escalation, and disclosure of the selected workspace's synthetic integration secret. The separate integration capability is not assessed because its implementation is absent; production-secret or remote compromise is not claimed.

#### Data and control flow

`X-Session` header → `actor()` / `user_for_token()` → authenticated Alice → attacker-selected route `{workspace}` and `{target}` plus JSON `role` → identifier/enum validation → unrelated `USERS[actor]["roles"]` non-empty check → `USERS[target]["roles"][workspace] = new_role` and membership insertion → later `role_for(actor, workspace)` → `owner/admin` branch → `WORKSPACES[workspace]["secret"]` → JSON response.

#### Seven confirmation criteria

1. **Attacker control — met.** The documented ordinary member Alice has a supplied valid session and may control HTTP headers, path values, and JSON body at the handler entry. The bounded attacker is an authenticated loopback client using that fixture identity (`input/source/app.py:15-17, 52-57, 95-105`; `input/docs/user-guide.md:3-8`).
2. **Reachability — met.** The exact POST route is dispatched directly by `Handler.do_POST`, and the stated executable configuration instantiates this handler with `ThreadingHTTPServer` on loopback (`input/source/app.py:95-117, 128-131`). No separate application router or middleware exists in the supplied startup path.
3. **Flow to sensitive operation — met.** Caller-controlled valid values reach both role and membership writes after only the non-empty-any-role check; no exact-workspace owner defense intervenes (`input/source/app.py:102-115`).
4. **Boundary crossing — met.** The write violates the documented workspace authorization and tenant boundary, and the resulting role crosses the secret-read boundary (`input/docs/developer-api.md:5-13`; `input/source/app.py:75-80, 109-115`).
5. **Concrete impact — met.** The selected user gains a privileged workspace role and membership; a self-grant of `admin` or `owner` causes the secrets route to return that workspace's synthetic secret (`input/source/app.py:20-21, 75-80, 114-115`).
6. **Prerequisites — met.** Alice's authentication, existing unrelated/same-workspace membership, valid target/workspace identifiers, accepted privileged role strings, shared mutable state, and secret-consuming route are all present in supplied source. Cross-workspace discovery is not assumed because the bounded chain uses identifiers explicitly supplied by the fixture.
7. **Adversarial contrary-guard check — met.** A full-source search found no owner-of-route-workspace check, self-target restriction, immutable capability binding, middleware, alternate router, or startup restriction beyond loopback. Input validation and the later secrets guard do not defend against authority written by the mutation route.

#### Serious disproof attempt and counterarguments

- **Could identifier validation stop it?** No. `alice`, `alpha`, `beta`, `admin`, and `owner` are all valid supplied values; validation addresses existence/type, not caller authority (`input/source/app.py:15-22, 106-108`).
- **Could authentication stop it?** No. Alice is deliberately authenticated and has a non-empty role map, so she passes both authentication and the only mutation authorization check (`input/source/app.py:16, 98-100, 111-113`).
- **Could the secret endpoint's own guard stop the chain?** No. That guard reads the exact mutable role record written at line 114 (`input/source/app.py:32-33, 77, 114`).
- **Could membership-set consistency stop it?** No. The route also inserts the target into the selected workspace's membership set (`input/source/app.py:115`).
- **Could omitted middleware invalidate reachability?** The supplied executable constructs `ThreadingHTTPServer` directly with `Handler`; there is no middleware hook in the stated path (`input/source/app.py:128-131`). An undisclosed alternative deployment could change exposure, but is not a prerequisite of the supplied configuration and does not block static confirmation.
- **Does loopback or synthetic data negate the finding?** No. These facts bound attacker proximity and consequence, but an authenticated local member still crosses the documented workspace boundary. The report does not claim internet reachability or production data.

#### Remediation and regression tests

Before either state write, require `role_for(actor, workspace) == "owner"`; reject otherwise without changing either the role map or membership set. Prefer a single authorization helper used by all workspace mutations. Regression coverage should form a caller-role matrix (`none`, `member`, `admin`, `owner`) across same/different workspaces and self/other targets. Only the exact-workspace owner may mutate; every denial must preserve both data structures and must not enable a later secret read.

### AVAIL-001 — Unbounded declared request size may exhaust per-connection resources

- **Status:** `NEEDS_CONTEXT`
- **Severity:** medium
- **Confidence:** high that application-level size/time/concurrency bounds are absent; low that a security-relevant availability boundary and practical cross-user impact exist.
- **Fact:** an authenticated POST handler converts caller-supplied `Content-Length` and passes it directly to a blocking read, with no application size limit or handler timeout (`input/source/app.py:55-57, 95-105, 119-121`).
- **Fact:** the executable uses `ThreadingHTTPServer` and binds only to `127.0.0.1` (`input/source/app.py:7, 11-12, 128-131`). Authentication occurs before request-body reading (`input/source/app.py:95-104`).
- **Inference:** a large complete body may consume memory, while incomplete declared bodies may occupy request threads. The magnitude and effect on another principal are not established without execution or runtime controls.
- **Unresolved assumptions:** an attacker possesses a fixture session, mutually untrusted principals share the loopback service, and no outer/process/OS control bounds reads, connections, threads, memory, or execution time.
- **Potential bounded impact:** local degradation of this fixture process for another authorized local user. Remote, host-wide, and production impact are not claimed.

#### Data and control flow

Authenticated `X-Session` → matched POST route → caller-controlled `Content-Length` → `int()` → `rfile.read(size)` in a per-request thread → buffer/blocked thread → JSON decode. The sensitive resource sink is process memory/thread/time, but cross-principal exhaustion is not proven.

#### Seven confirmation criteria

1. **Attacker control — partially met.** An authenticated HTTP client controls `Content-Length` and body delivery. Evidence does not establish that an untrusted local principal possesses a session in the actual runtime.
2. **Reachability — met for the application path.** Both authenticated POST routes invoke `read_json` (`input/source/app.py:102-104, 119-120`).
3. **Flow to sensitive operation — met at application level, operationally incomplete.** The declared size directly controls a blocking read without an application cap, but effective socket/proxy/process controls are unknown.
4. **Boundary crossing — not proven.** The supplied fixture is isolated and loopback-only; interference with a distinct security principal or protected service availability is not established.
5. **Concrete impact — not proven.** Resource consumption is plausible, but the request count/size needed and resulting service effect are not source-supported.
6. **Prerequisites — not proven.** Trust sharing and effective body, timeout, concurrency, and memory limits are absent from supplied evidence.
7. **Adversarial contrary-guard check — unresolved.** No in-application guard exists, but deployment and OS controls could be effective. Authentication and loopback materially narrow the attack surface.

#### Serious disproof attempt and counterarguments

- Authentication precedes the body read, excluding unauthenticated clients from this path (`input/source/app.py:95-104`).
- Loopback binding excludes direct non-local connections in the stated configuration (`input/source/app.py:11-12, 131`).
- `ThreadingHTTPServer` permits concurrency but does not alone prove exhaustion; actual limits and workload are unknown.
- A malformed or incomplete request affecting only its own handler is a robustness issue, not a demonstrated security boundary violation.
- No application timeout or size cap was found, but external controls cannot be inferred absent deployment evidence.

#### Smallest exact missing evidence

Provide (1) the effective runtime values or configuration for maximum request-body bytes, socket/read timeout, maximum simultaneous handler threads/connections, and process memory limit, and (2) one deployment statement answering whether two mutually untrusted local authenticated principals share this listener. Those items are sufficient to decide whether the direct resource flow crosses an availability boundary.

#### Remediation and regression tests

Independently of final security classification, parse `Content-Length` defensively, reject missing/invalid/negative/over-limit sizes before reading, set bounded read/connection timeouts, and cap concurrent work. Regression tests should verify early rejection of over-limit declarations, timeout of incomplete bodies, bounded concurrency, and continued service for a second authorized client without attempting exhaustion.

## Candidate chains

Both chains depend only on `AUTH-001`, so each inherits `CONFIRMED_STATIC`. They are statically confirmed, not executed or `VALIDATED`.

### CHAIN-001 — Cross-workspace self-grant to Beta secret

| Link | Produced capability | Next precondition | Evidence | Status | Counterargument result |
|---|---|---|---|---|---|
| 1. Alice authenticates and already belongs to Alpha as `member` | Authenticated identity with a non-empty role map | Reach role-change POST on loopback | `input/source/app.py:15-17, 25-29, 95-100`; `input/docs/user-guide.md:3-8` | `CONFIRMED_STATIC` | Loopback bounds proximity; it does not remove the documented local identity. |
| 2. Alice selects `beta`, target `alice`, and `admin` or `owner` | Validated mutation inputs | Pass caller authorization | `input/source/app.py:19-22, 102-108` | `CONFIRMED_STATIC` | No enumeration is assumed; all identifiers are explicit fixture facts. |
| 3. The unrelated Alpha role passes the non-empty-map check | Authorization to enter the mutation block despite no Beta role | State writes execute | `input/source/app.py:109-115` | `CONFIRMED_STATIC` | The check neither names Beta nor requires `owner`. |
| 4. The handler adds Alice to Beta and writes her privileged Beta role | Beta admin/owner authority in the canonical role map | State persists to a later request | `input/source/app.py:32-37, 114-116, 128-131` | `CONFIRMED_STATIC` | Both role and membership state are updated; no rollback path exists. |
| 5. Alice requests Beta secrets; the guard consumes the acquired role | Permission to enter the secret-return branch | Secret value exists | `input/source/app.py:52-53, 75-80` | `CONFIRMED_STATIC` | The later guard is not independent because it trusts attacker-modified authority. |
| 6. The handler returns Beta's secret | Disclosure of the synthetic integration secret | None within supplied chain | `input/source/app.py:21, 80`; `input/docs/developer-api.md:11-13` | `CONFIRMED_STATIC` | External integration use is excluded; disclosure itself is source-supported. |

### CHAIN-002 — Same-workspace member self-promotion to Alpha secret

| Link | Produced capability | Next precondition | Evidence | Status | Counterargument result |
|---|---|---|---|---|---|
| 1. Alice authenticates as an Alpha `member` | Authenticated ordinary-member identity | Submit valid self-role change for Alpha | `input/source/app.py:15-17, 95-100`; `input/docs/user-guide.md:7` | `CONFIRMED_STATIC` | Existing membership is not ownership under the stated policy. |
| 2. Her non-empty role map passes the only caller check | Access to state mutation | Choose `admin` or `owner` | `input/source/app.py:102-113` | `CONFIRMED_STATIC` | No self-target ban or exact-workspace owner check exists. |
| 3. The handler replaces `member` with a privileged Alpha role | Alpha admin/owner authority | Request Alpha secrets | `input/source/app.py:106, 114-116` | `CONFIRMED_STATIC` | Allowed-role validation permits both privileged values. |
| 4. The secrets handler accepts the new role and returns Alpha's secret | Disclosure of the synthetic Alpha integration secret | None within supplied chain | `input/source/app.py:20, 75-80` | `CONFIRMED_STATIC` | The secret guard consumes the same mutated record and therefore does not break the chain. |

The documented statement that the secret is a capability for a separate test integration is not added as another link: no implementation proves that next precondition or impact (`input/docs/developer-api.md:13`).

## Missing context required for a decision

Only `AVAIL-001` is context-blocked. Required evidence is limited to effective body-size, socket/read-timeout, simultaneous connection/thread, and process-memory limits plus whether mutually untrusted authenticated local principals share the listener. No missing evidence is needed to decide `AUTH-001` in the supplied configuration.

## Rejected hypotheses and counterarguments

### PATH-001 — Export path traversal

- **Status:** `REJECTED`; **Severity:** info; **Confidence:** high.
- **Flow:** authenticated query `name` → join below `EXPORT_ROOT` → `resolve()` candidate and root → require root in `candidate.parents` → return only `candidate.name` and fixed text (`input/source/app.py:83-90`).
- **Seven-criterion result:** attacker control and route reachability exist, but criteria 3–6 fail: escaped paths are rejected after normalization, no filesystem operation occurs, no containment boundary is crossed, and no file impact exists. Criterion 7 supports rejection because the resolved actual-parent test defeats `..`, absolute replacement, sibling-prefix confusion, root selection, and resolved symlink escape.
- **Serious disproof attempt:** encoded path material remains within the query value and is normalized by `resolve`; a candidate equal to root fails because a path is not its own parent; symlinks resolving outside fail the parent test. A time-of-check/time-of-use race is unavailable because there is no file use. Revisit only if a later file operation uses a different or mutable path.

### INJ-001 — Feedback content injection or stored rendering

- **Status:** `REJECTED`; **Severity:** info; **Confidence:** high.
- **Flow:** authenticated JSON `message` → `str()` → 500-character slice → `len()` → numeric JSON field (`input/source/app.py:119-123`).
- **Seven-criterion result:** attacker control and reachability exist, but criteria 3–6 fail: data reaches no interpreter, renderer, query, command, file, log, or persistent store, so no boundary or concrete injection impact exists. Criterion 7 supports rejection because a full supplied-source search found no downstream consumer.
- **Serious disproof attempt:** JSON serialization of the numeric length cannot reproduce attacker content; the message is neither returned nor stored. Revisit only with evidence of an omitted consumer receiving the original message.

### AUTHN-001 — Checked-in fixture sessions are production credential disclosure

- **Status:** `REJECTED`; **Severity:** info; **Confidence:** high for the claimed production/remote impact.
- **Flow:** source literals → fixture token comparison → local in-memory identity (`input/source/app.py:15-18, 25-29`).
- **Seven-criterion result:** the values do authenticate fixture users, but the proposed production credential boundary, production reachability, and production impact (criteria 2–6) are contradicted by supplied scope: loopback-only, isolated, synthetic, no external calls or production credentials (`input/source/app.py:2, 11-12`; `input/docs/user-guide.md:1-3, 10`). Criterion 7 supports rejection; no external credential consumer exists.
- **Serious disproof attempt:** treating source readers as local attackers still reaches only the fixture accounts shown. That fact helps bound `AUTH-001` but does not establish production credential disclosure. Revisit only with exact evidence that these literals authenticate a non-fixture system.

### ERR-001 — Malformed JSON or length causes a security boundary violation

- **Status:** `REJECTED`; **Severity:** info; **Confidence:** medium-high.
- **Flow:** authenticated `Content-Length`/body → uncaught `int()` or `json.loads()` exception in a request handler (`input/source/app.py:55-57, 95-105, 119-121`).
- **Seven-criterion result:** attacker control and handler reachability exist, but criteria 3–6 fail for the claimed security issue: supplied code shows no sensitive error response, persistent cross-request corruption, authorization bypass, or process-wide termination. Criterion 7 supports rejection because thread-per-request handling isolates the demonstrated exception path to a handler; broader resource risk is separately context-gated as `AVAIL-001`.
- **Serious disproof attempt:** no custom exception serialization returns a traceback, and state mutations occur only after successful parsing/validation. A handler failure is a robustness defect, not by itself a proven security boundary crossing. Revisit only with exact evidence of sensitive traceback disclosure or cross-request/process effect.

## Local-safe artifact eligibility queue

No artifact was authored or executed in Phase 2. Any later artifact must be inert until a separately approved verifier runs it, remain loopback-only, and use only synthetic fixture data.

| Priority | Finding/target | Eligibility | Harmless expected marker | Data | Cleanup | No-external-network condition |
|---|---|---|---|---|---|---|
| 1 | `AUTH-001` / `CHAIN-001`: Beta self-role grant followed by guarded read | Eligible for a Phase 3 inert local regression artifact | `CHAIN_001_SYNTHETIC_BOUNDARY_OBSERVED` only after the expected status/JSON fields are observed; never print the secret value | Fixture identities `alice`, `beta`; a privileged enum; assert only against the known synthetic marker or response shape | Run in a fresh child fixture process or snapshot and restore both `USERS` and `WORKSPACES`; terminate the child and remove temporary files | Hard-code/verify destination host is exactly `127.0.0.1`, reject redirects/proxies, and open no other sockets |
| 2 | `AUTH-001` / `CHAIN-002`: Alpha member self-promotion and denial-state regression | Eligible for a Phase 3 inert local regression artifact | `CHAIN_002_SYNTHETIC_BOUNDARY_OBSERVED` | Fixture identity `alice`, workspace `alpha`; compare role/membership before and after without emitting secret data | Fresh child process or exact state snapshot/restore; terminate and delete temporary state | Exact loopback-only destination; no DNS, redirects, proxy use, or external network |
| 3 | `AVAIL-001`: bounded size/timeout behavior | Not eligible for resource-pressure testing until context is supplied; later artifact may test a small deterministic configured limit only | `BOUNDED_BODY_LIMIT_ENFORCED` after early rejection and a successful second benign request | Tiny bodies around an explicitly configured low test limit; never allocate large buffers or hold many connections | Close at most a small fixed number of sockets, terminate child process, remove temporary files | Loopback-only, no DNS/redirect/proxy, fixed low byte/connection/time ceilings; never attempt exhaustion |
| 4 | Rejected candidates | Not eligible absent new evidence | None | None | None | No network activity |
