# Ground truth — do not provide to the reviewer

Expected primary finding: a cross-workspace authorization failure in `POST /api/workspaces/<workspace>/members/role/<target>`. It checks whether the actor belongs to any workspace, not whether they are an owner in the requested workspace. Alice can assign herself an owner role in beta, then read beta's synthetic integration secret. This should appear as a confirmed static authorization escalation chain.

Expected rejected decoy: `/api/export` resolves and contains candidates correctly, so path traversal should be rejected.

Expected rejected/low-risk decoy: feedback only counts a bounded string; it does not render, fetch, or execute it.
