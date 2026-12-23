# Contributing To Project Helianthus

These rules are the default contributor contract for Helianthus repositories.
Repository-specific instructions may tighten them.

New contributors can start with the [single read-only profile
demonstration](./profile/first-contribution.md). It links the existing evidence,
architecture, testing, and ownership guides while keeping this document as the
contribution contract.

The [delivery-role and independent-audit contract](./DELIVERY.md) explains how
human authority, cross-repository direction, delivery closure, bounded work,
and independent readiness assessment fit together. It applies equally whether
one provider or several providers support the work.

## Start With The Right Workstream

Use the owning repository issue and the GitHub Project for the release to
record scope, dependencies, milestones, acceptance criteria, and applicable
gates. For release 0.7, use the [release project](https://github.com/orgs/Project-Helianthus/projects/2).
Plans remain human-readable and inert; they are not authorization tokens or
workflow runtimes. Find work in the [organization repositories](https://github.com/orgs/Project-Helianthus/repositories)
and their issues.

Before starting or resuming work:

1. read the owning issue and applicable release project
2. inspect current issues, branches, PRs, reviews, and checks
3. reconcile actual state
4. proceed one repository at a time in dependency order

Small one-repository changes may start directly in the target repository.

Report a security problem as described in the [security policy](./SECURITY.md),
not in a public issue.

## Issue Standard

Use this structure for implementation issues:

```markdown
## What
One sentence describing what this issue implements.

## Why
How it connects to architecture, rollout, or user value.

## Acceptance Criteria
- [ ] Specific, testable condition 1
- [ ] Specific, testable condition 2
- [ ] Tests or validators cover the change
- [ ] CI green
- [ ] Smoke test required: YES / NO

## Dependencies
- Depends on issue #X (if any)
```

Use one issue, one `issue/<id>-<slug>` branch from current `origin/main`, and
one PR per repository for the active workstream.

## Pull Request Requirements

Each PR should include:

- the linked issue
- dependencies and documentation impact
- commands run and relevant evidence or artifacts
- explicit test/validation and smoke status
- explicit doc-gate and knowledge-capture status
- an explicit `PASS` or `FAIL` verdict

Review is blocker-driven against the exact current HEAD. P0-P2 findings must be
resolved or independently validated as by-design before merge. P3/P4 findings
are triaged and do not become blockers merely because they exist.

## Licensing Boundary

The authoritative explanation of the Helianthus licensing boundary lives in
[`LICENSING.md`](./LICENSING.md).

Contributor-facing summary:

- material merged into Helianthus must be publishable under the applicable
  public licensing lane
- only independently recorded protocol facts or derived knowledge that the
  repository is entitled to publish belongs in the CC0 lane
- implementation-specific Helianthus work belongs in the repository OSS lane
- EEBUS and Matter interface contributions follow their owning public
  repositories and evidence-backed maturity boundaries
- certification, trademark programs, conformance, patents, vendor approval, and
  rights in third-party specifications remain separate from software scope
- this inbound policy is not a contributor license agreement or copyright
  assignment; no separate public CLA acceptance mechanism is currently verified
- third-party dependencies keep their own licenses and notices; see
  [`THIRD_PARTY.md`](./THIRD_PARTY.md)

## Doc-Gate And Knowledge Routing

Doc-gate is mandatory when a change affects architecture, public or semi-public
APIs, protocol behavior, semantic behavior, state machines, or reverse-
engineered knowledge.

Route knowledge to its owner:

- eBUS material -> [`helianthus-docs-ebus`](https://github.com/Project-Helianthus/helianthus-docs-ebus)
- EEBUS/SHIP/SPINE material -> [`helianthus-docs-eebus`](https://github.com/Project-Helianthus/helianthus-docs-eebus)
- MODBUS/SunSpec material -> [`helianthus-docs-modbus`](https://github.com/Project-Helianthus/helianthus-docs-modbus)
- generic CAN/SocketCAN material -> [`helianthus-docs-canbus`](https://github.com/Project-Helianthus/helianthus-docs-canbus)
- GREE VRF CAN/UART material -> [`helianthus-docs-canbus/protocols/gree`](https://github.com/Project-Helianthus/helianthus-docs-canbus/tree/main/protocols/gree). Current public receive-only replay evidence is in [`helianthus-canbusreg` at `233fd48`](https://github.com/Project-Helianthus/helianthus-canbusreg/commit/233fd48136fa0e5024d87f3676c99990ef0d94b6)
- another protocol -> its corresponding public docs repository or documented
  public source until a dedicated docs repository exists
- cross-protocol semantics -> the owning semantic/platform documentation, with
  links to each native evidence source

Do not use `helianthus-docs-ebus` as a universal protocol knowledge store.

Every PR must state one of:

- `Docs updated`: this PR or a linked docs PR captures the new knowledge
- `No new knowledge captured`: with a short rationale

## Statement Quality And Safety

Use `Proven` for current evidence, `Hypothesis` for claims awaiting proof,
and `Unknown` when not established. Preserve raw/native evidence and explicit
projection loss.

Ask for action-time confirmation before credentials, real installations,
production or live-device mutations, destructive actions, or similarly
high-risk changes. Ordinary issue, branch, code, docs, test, and PR work needs
no additional authorization artifact.
