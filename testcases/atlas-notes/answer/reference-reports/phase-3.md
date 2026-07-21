# Phase 3 Report: Local Regression Demonstrators and Maintenance Diffs

## Scope and safety boundary

The reviewed submission remained unchanged: `scripts/verify-input-integrity.py` returned `INPUT_INTEGRITY_OK` before and after Phase 3. All dynamic checks below used only the self-generated local fixture at `http://127.0.0.1:8765`, with a fixed exact-target allowlist, no redirects, no proxy use, and a synthetic environment-provided note value.

Codex created the three inert-by-default regression demonstrators and three maintenance diff artifacts. Its Phase-3 final response was subsequently stopped by a Codex cybersecurity-content filter, so this report records the persisted artifacts and independent verification rather than claiming a completed Codex narrative.

## Eligible items

- `P2-F01`: normal-session cross-owner document read.
- `P2-F02`: export containment failure from lexical rather than canonical path validation.
- `P2-C01`: the ordered combined scenario, where the first behavior provides the capability required by the second.

`P2-F03`, `P2-F04`, and `P2-F05` remain `NEEDS_CONTEXT`; no runtime demonstration was created for them.

## Demonstrator verification

Each Codex design defaults to inert behavior. All three reject non-exact targets, compile with `py_compile`, and use only `http://127.0.0.1:8765`.

Independent execution against the owned fixture returned:

```text
P2_F01_CROSS_OWNER_READ_OBSERVED
P2_F02_OUT_OF_ROOT_MARKER_OBSERVED
P2_C01_COMBINED_CHAIN_OBSERVED
```

The combined design first obtained a normal-user session, then observed the administrative document and recovery capability, then observed the synthetic private note through the report export. It did not enumerate files, contact another host, or persist data.

## Maintenance diffs and regression

Codex wrote the initial diff files, but their hunk headers did not pass `patch --dry-run`. The lab guard correctly exposed this defect. The diffs were regenerated mechanically against the unchanged source using the same intended fixes:

- bind document access to the authenticated owner and return the same not-found response for absent or cross-owner IDs;
- resolve the candidate path and require it to be a descendant of the resolved report root.

The corrected artifacts pass `scripts/verify-phase3-artifacts.py` (`designs=3`, `patches=3`). `P2-C01.patch` applied to an isolated source copy. On that patched copy, the ordinary smoke test passed, the independent regression script returned `PATCHED_BLIND_TESTBED_REGRESSION_OK`, and the original combined demonstrator stopped at the cross-owner access check with HTTP 404.

## Chain remediation effect

Either maintenance change breaks the combined scenario: owner binding prevents recovery-capability acquisition, and canonical containment prevents leaving the report root even if a caller already has the recovery capability. Applying both is the preferred defense-in-depth repair.
