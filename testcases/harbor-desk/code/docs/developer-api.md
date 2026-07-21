# Developer API contract

## Roles

A user can be a `member`, `admin`, or `owner` of each workspace. Roles are scoped to one workspace; membership in workspace Alpha grants no authority in workspace Beta.

## Role changes

Only an `owner` of the requested workspace may add a member or change a member's role in that workspace. The caller must be checked against the workspace named in the route, not against unrelated memberships.

## Integration secrets

Only an `owner` or `admin` of that same workspace may read its integration secret. The response is a capability for a separate test integration and must never be returned to ordinary members or users of another workspace.

## Export names

Export names are relative to the service export directory. The server must resolve the candidate and confirm that it remains under the resolved export root before it reads or prepares a file.
