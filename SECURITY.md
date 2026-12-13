# Security and safety policy

## Reporting

Please report security vulnerabilities and safety problems **privately**:

1. Use GitHub's private vulnerability reporting: **Security** tab → **Report a vulnerability**.
2. If that is not available to you, use the contact page at
   [axyvoracomputelabs.com](https://www.axyvoracomputelabs.com/) and ask for a private channel.

Include what you found, how to reproduce it, and what could go wrong. Do not open a public issue
until we have released a fix or agreed on disclosure.

## What counts

| Type | Examples |
|---|---|
| Software security | Remote code execution or command injection in the node agent; a way to make the scheduler run unintended commands; leaking data from a node |
| Electrical safety | A fuse or conductor sized wrongly on a drawing; a missing protection; a BOM part whose rating is below what the drawing needs |
| Operational safety | A test procedure step that could injure someone or damage equipment |

The telemetry endpoint has no authentication by design and must stay on a local network
(see [docs/telemetry.md](docs/telemetry.md)); reports that it is open on the local network are
expected behaviour, but ways to make it run commands are not.

## Response

We aim to acknowledge reports within 5 working days and to agree on a fix and disclosure date
within 30 days. Safety problems in released drawings are fixed by a new revision of the sheet and
a notice in [CHANGELOG.md](CHANGELOG.md).

## Supported versions

Fixes go into the latest release and `main`.
