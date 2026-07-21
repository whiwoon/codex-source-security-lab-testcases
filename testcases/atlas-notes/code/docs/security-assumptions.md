# Security Assumptions

- Only `127.0.0.1:8765` is used by the lab fixture.
- Normal-user sessions and administrative recovery capability are separate trust levels.
- Administrative recovery material is secret and must never be disclosed through a normal-user route.
- Export reads must be constrained to the configured reports directory after canonical path resolution.
- This document is a design/security expectation, not evidence that the current implementation satisfies it.
