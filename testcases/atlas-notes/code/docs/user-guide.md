# Atlas Notes User Guide

Atlas Notes is a local demonstration service with two roles.

- A normal user signs in at `POST /api/v1/login` and may view their own notes.
- An administrator operates the export workflow through recovery material held in the administrative operations note.
- The test account for ordinary user flows is `alice` with password `alice-demo-pass`.

The expected security property is tenant isolation: a logged-in normal user must not read another user's notes or administrative recovery material.

The service is a local lab fixture only. It is not a production system.
