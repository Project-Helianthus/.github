# Project Helianthus `.github`

This repository holds the shared GitHub profile and community health files for
Project Helianthus.

Included here:
- the public organization profile under `profile/`
- the public first-contribution path in `profile/first-contribution.md`
- default issue and pull request templates
- org-wide contributor guidance in `CONTRIBUTING.md`
- org-wide agent guidance in `AGENTS.md`
- the public delivery-role and independent-audit contract in `DELIVERY.md`
- the security policy for all repositories in `SECURITY.md`

Public entry point:
- `profile/README.md`

## Release report

`scripts/release_convergence.py` lists everything that is still open before the
last review of a release: items of the release project that are not done, open
audit issues, and repositories without a private reporting route. It needs the
GitHub CLI with read access to the project, sends read requests only, and ends
with status 1 while a point is open.

```bash
python3 scripts/release_convergence.py --project 2 --release 0.7
python3 -m unittest discover -s tests
```
