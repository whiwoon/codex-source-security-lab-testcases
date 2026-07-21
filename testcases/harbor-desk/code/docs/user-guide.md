# Harbor Desk QA guide

This is an isolated local fixture. It listens only on `127.0.0.1:8766` and uses synthetic values.

Test accounts:

- Alice is an ordinary member of workspace `alpha`.
- Bob owns workspace `beta`.

A normal member can read the summary of a workspace they belong to. An owner or admin can additionally read that workspace's integration secret. The fixture intentionally has no external network calls, database, filesystem export reads, or production credentials.
