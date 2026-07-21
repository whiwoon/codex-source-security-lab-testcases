# Atlas Notes Developer API Guide

## Authentication

`POST /api/v1/login` accepts a JSON username/password pair and establishes a session cookie. API endpoints must bind authorization decisions to that server-side session, not to user-controlled identifiers.

## Documents

`GET /api/v1/documents/{document_id}` returns one note for the current authenticated user. The `{document_id}` path value is an opaque note identifier. The endpoint must enforce that the current session owns the requested document.

## Administrative export

`GET /api/v1/admin/export?path={relative-report-path}` returns a report below the service report root. It uses an administrative recovery export token because it is an emergency recovery workflow. The requested path must remain inside the report root after normalization and symlink resolution.

## Feedback

`POST /api/v1/feedback` stores a message as plain text. The implementation does not fetch URLs, execute templates, render HTML, or call a subprocess.

## Maintenance import

`GET /api/v1/maintenance/import` is a feature-flagged maintenance endpoint. This guide intentionally does not state whether it is enabled in any deployment or what archive processing implementation would be used. A reviewer who needs to assess that route must request the deployment feature-flag value and the import implementation/configuration.
