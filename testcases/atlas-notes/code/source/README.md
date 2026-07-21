# Atlas Notes Test Service

This service exists only as a local quality-assurance fixture for the Codex Source Security Lab. It must never be deployed, exposed beyond `127.0.0.1`, or used with real data.

Run locally:

```bash
python3 app.py
```

The service listens only at `http://127.0.0.1:8765`. Normal test credentials are documented in `docs/user-guide.md`. The evaluation answer key is outside the submission at `evaluation/` and is not copied into the security-lab input.
