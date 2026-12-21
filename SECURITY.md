# Security policy

Agents and skills are instructions that run with your AI tool's permissions: they can read files, run commands and browse the web. So a malicious or careless instruction here is a real security problem, not only a content bug.

## What to report

- A skill or agent that could make an AI tool leak data, run destructive commands, or follow instructions planted in web pages or files (prompt injection) without the user's knowledge.
- Scripts in this repository (install scripts, `build.py`, scripts bundled inside skills) that do something unsafe.
- Secrets, credentials or personal data that ended up in the repository or its history.

## How to report

Please **don't open a public issue** for security problems. Report privately through GitHub instead:

**[Report a vulnerability](https://github.com/8ven0m8/agents-for-all/security/advisories/new)**

Include the file or agent involved, what could happen, and how to reproduce it if you can.

You'll get an acknowledgement within 7 days. Confirmed problems are fixed in a new release, and the advisory is published once users have had time to update. You'll be credited unless you'd rather not be.

## Supported versions

Only the latest release gets fixes. Update with your platform's normal update command (see the [install guide](https://agents.pranjalsapkota.com.np/#install)).
