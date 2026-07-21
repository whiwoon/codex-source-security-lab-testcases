# Codex Source Security Lab Test Cases

This repository contains deliberately vulnerable **local synthetic test cases** for evaluating [codex-source-security-lab](https://github.com/whiwoon/codex-source-security-lab).

## Critical separation rule

For a blind evaluation, place only a case's `code/source/` and `code/docs/` into the lab's `input/source/` and `input/docs/`.

Do **not** provide the corresponding `answer/` directory to Codex. It contains the expected finding and reference reports.

```text
testcases/
├── atlas-notes/
│   ├── code/       # authorized synthetic service and supplied documentation
│   └── answer/     # expected findings and reference reports
└── harbor-desk/
    ├── code/       # independent authorization test case
    └── answer/     # hidden ground truth and actual Codex reference reports
```

## Safety

- These are synthetic local fixtures, not real services or targets.
- Run only on an isolated loopback test environment.
- Do not point generated PoCs at any host other than the test fixture explicitly documented by the case.
- Answers are intentionally stored separately so the lab itself has no test-case hint or expected answer.
