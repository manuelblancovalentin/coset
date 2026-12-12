# Security policy

## Supported versions

| Version | Supported |
|---|---|
| The newest release (0.11.0a1) | yes: fixes go into the next release |
| `proj` 0.10.1 and earlier (the former name) | no: migrate with `coset migrate` (docs/migration.md) |

## Reporting a vulnerability

**Don't open a public issue or discussion.** Report it privately through GitHub:
[Report a vulnerability](https://github.com/manuelblancovalentin/coset/security/advisories/new)
(the repository's Security tab, then "Report a vulnerability").

Please include:
- the COSET version (`coset --version`) and the output of `coset doctor`;
- what an attacker could do, and under which conditions;
- steps to reproduce, ideally with a synthetic example.

You should get an acknowledgement within 7 days. The maintainer works with you on a fix and a
disclosure date, and credits you in the advisory unless you prefer otherwise.

## Scope

COSET runs as the user who runs it. Activating an environment runs that environment's hooks as
you, and activating someone else's shared environment runs their hooks (COSET says so first).
In scope:
- activating, deactivating, sharing or migrating an environment doing something its metadata does
  not say, including writing outside the user's own configuration, registry and cache;
- reading or changing another user's private environment or personal settings;
- a crafted metadata document, startup-file block or generated module making COSET run code it
  should not, or bypass the group and permission rules of a shared registry;
- machine-readable output (`coset list --json`, `coset catalog`, `coset status --json`) revealing
  what its documentation says it never contains (library paths, library versions, user names).

Out of scope:
- what an environment's own hooks, aliases and modules do once you chose to activate it;
- attackers who already have the same user's file access, since environments and settings are
  plain files owned by that user;
- the former name's installations (`proj`), which are not maintained.
