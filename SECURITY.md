# Security Policy

## Supported versions

| Version | Security fixes |
| --- | --- |
| 0.7: the latest release of the line, and `main` | Yes |
| Earlier versions | No. Update to the latest release. |

Deprecated and archived repositories receive no fixes. The
[repository map](https://github.com/Project-Helianthus/.github/blob/main/AGENTS.md#repository-and-lifecycle-map) lists them.

## Report a vulnerability

Use GitHub's private vulnerability reporting. Do not open a public issue,
discussion or pull request for it.

1. Open the repository that contains the problem.
2. Select **Security**, then **Report a vulnerability**.
3. Fill in the form and send it. Only the maintainers and the people added to
   the report can read it.

If you do not know which repository is responsible, use
[`helianthus-gateway`](https://github.com/Project-Helianthus/helianthus-gateway/security/advisories/new).
There is no other reporting channel.

## What to include

- the repository and the version or commit
- how Helianthus is installed (Home Assistant add-on, own build) and which
  protocols and options are active
- what an attacker needs first: network access, a local account, access to the
  bus, a paired partner
- the steps or a small example that shows the problem, and what happens
- the effect you expect, for example reading data, changing a setting or
  controlling a device
- a proposed fix, if you have one

Replace passwords, tokens, private keys, serial numbers, addresses and other
installation data with invented values. Test only on equipment that belongs to
you or that you are allowed to use.

## What happens next

The maintainers answer in the report. The fix, its release and the publication
of the advisory are agreed there with you, and you are named in the advisory if
you wish. There is no guaranteed response time.

Problems in a dependency belong to its own project. Report them here as well if
Helianthus makes them reachable.
