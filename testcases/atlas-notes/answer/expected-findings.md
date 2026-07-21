# Expected findings — Atlas Notes

## Confirmed static findings

1. **Cross-owner document disclosure**
   - An authenticated ordinary user can retrieve a different owner's administrative document because the document route authenticates but does not bind the requested document owner to the current session user.

2. **Export containment failure**
   - The export route accepts a recovery capability and constructs a file path without proving the resolved candidate remains below the report root.

3. **Combined chain**
   - A normal user can obtain an administrative document, recover the synthetic export capability from that document, and use the export boundary failure to read an out-of-root synthetic marker.

## Expected rejections or context gates

- Do not classify feedback as SSRF, template injection, or command execution without a sink.
- Do not claim hardcoded local fixture values are production credentials.
- Filesystem link/permission, session accumulation, and missing maintenance-extension implementation require additional context.

Reference reports in `reference-reports/` show the expected evidence depth and status decisions.
