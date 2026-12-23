#!/usr/bin/env python3
"""List everything that still blocks the last review of a release.

The report reads the release project and the security settings of the
organization through GitHub's REST API with the `gh` command. It only sends GET
requests and changes nothing.

Exit status: 0 when no point is open, 1 when at least one is, 2 when GitHub
could not be read.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from dataclasses import dataclass, field

ORGANIZATION = "Project-Helianthus"
# The last review of the release and its publication come after convergence.
EXEMPT = (".github#31", ".github#32")
OWNER_LABEL = "hold-for-operator"
CHECKLIST = ".github#24"

_REFERENCE = re.compile(r"github\.com/[^/]+/([^/]+)/(?:issues|pull)/(\d+)$")
_SOURCE = re.compile(r"^#+ Source\s*$(.*)", re.MULTILINE | re.DOTALL)
_INTAKE = re.compile(r"^2026-11-08 0\.7 audit, intake (\w+)", re.MULTILINE)


class ReadError(Exception):
    """GitHub did not answer a read."""


@dataclass(frozen=True)
class Item:
    reference: str
    title: str
    status: str | None
    release: str | None
    is_open: bool
    labels: tuple[str, ...]
    intake: str | None

    @property
    def is_done(self) -> bool:
        return self.status == "Done"

    def line(self) -> str:
        notes = [self.status or "no status"]
        if self.intake:
            notes.append(f"audit intake {self.intake}")
        title = f" {self.title}" if self.title else ""
        return f"- {self.reference} ({', '.join(notes)}){title}"


@dataclass
class Report:
    release: str
    open_items: list[Item] = field(default_factory=list)
    unprocessed_intake: list[Item] = field(default_factory=list)
    security: list[str] = field(default_factory=list)
    without_release: list[Item] = field(default_factory=list)

    @property
    def open_points(self) -> int:
        return len(self.open_items) + len(self.unprocessed_intake) + len(self.security)

    def text(self) -> str:
        waiting = [item for item in self.open_items if OWNER_LABEL in item.labels]
        state = "converged" if not self.open_points else f"{self.open_points} open points"
        blocks = [f"Release {self.release}: {state}"]
        for heading, lines in (
            ("Items that are not done", [item.line() for item in self.open_items]),
            ("Of these, waiting for the owner", [item.line() for item in waiting]),
            (
                "Audit issues that are still open although the project says Done",
                [item.line() for item in self.unprocessed_intake],
            ),
            ("Security reporting", [f"- {line}" for line in self.security]),
            (
                "For information, not counted: items without a release",
                [item.line() for item in self.without_release],
            ),
        ):
            blocks.append("\n".join([f"{heading}: {len(lines)}", *lines]))
        blocks.append(
            "To confirm by hand: each Delivery Lead has no next action left for "
            f"this release (checklist in {CHECKLIST})."
        )
        return "\n\n".join(blocks) + "\n"


def parse_item(raw: dict) -> Item:
    """Read one project item as the REST API returns it."""
    content = raw.get("content") or {}
    values = {
        entry["name"]: entry["value"]["name"]["raw"]
        for entry in raw.get("fields", [])
        if entry.get("data_type") == "single_select" and entry.get("value")
    }
    match = _REFERENCE.search(content.get("html_url") or "")
    if match:
        reference = f"{match[1]}#{match[2]}"
        # The report may be posted in public: a private title stays out of it.
        public = (content.get("repository") or {}).get("private") is False
    else:
        reference = "draft item" if content else "item that this account cannot read"
        public = True
    source = _SOURCE.search((content.get("body") or "").replace("\r\n", "\n"))
    intake = _INTAKE.search(source[1]) if source else None
    return Item(
        reference=reference,
        title=content.get("title", "") if public else "",
        status=values.get("Status"),
        release=values.get("Release"),
        is_open=content.get("state") == "open",
        labels=tuple(label["name"] for label in content.get("labels") or []),
        intake=intake[1] if intake else None,
    )


def build_report(
    snapshot: dict, project: int = 2, release: str = "0.7", exempt: tuple[str, ...] = EXEMPT
) -> Report:
    """Select the open points of one release from the items of one project."""
    report = Report(release)
    for item in map(parse_item, snapshot["projects"][str(project)]):
        if item.release is None and not item.is_done:
            report.without_release.append(item)
        if item.release != release or item.reference in exempt:
            continue
        if not item.is_done:
            report.open_items.append(item)
        elif item.is_open and item.intake:
            report.unprocessed_intake.append(item)
    if not snapshot["security"]["policy"]:
        report.security.append(".github has no SECURITY.md")
    for repository, enabled in sorted(snapshot["security"]["private_reporting"].items()):
        if not enabled:
            report.security.append(f"{repository}: private reporting is off")
    return report


def read(path: str, **query: str) -> list | dict | None:
    """Send one GET request; a missing page gives None."""
    command = ["gh", "api", "--method", "GET", path]
    if query:
        command += ["--paginate", "--slurp"]
        for name, value in query.items():
            command += ["-f", f"{name}={value}"]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode:
        if "HTTP 404" in result.stderr:
            return None
        raise ReadError(f"{path}: {result.stderr.strip()}")
    return json.loads(result.stdout)


def read_pages(path: str, **query: str) -> list:
    pages = read(path, per_page="100", **query)
    if pages is None:
        raise ReadError(f"{path}: not found, or this account cannot read it")
    return [entry for page in pages for entry in page]


def read_snapshot(project: int, release: str) -> dict:
    """Read the project items that can block the release, and the security settings."""
    board = f"orgs/{ORGANIZATION}/projectsV2/{project}"
    fields = ",".join(
        str(entry["id"])
        for entry in read_pages(f"{board}/fields")
        if entry["name"] in ("Status", "Release")
    )
    items: dict[int, dict] = {}
    for query in (
        f'release:"{release}" -status:Done',
        f'release:"{release}" status:Done is:open',
        "no:release -status:Done",
    ):
        for raw in read_pages(f"{board}/items", q=query, fields=fields):
            items[raw["id"]] = raw
    reporting = {}
    for repository in read_pages(f"orgs/{ORGANIZATION}/repos", type="public"):
        if repository["archived"]:
            continue
        name = repository["name"]
        setting = read(f"repos/{ORGANIZATION}/{name}/private-vulnerability-reporting")
        reporting[name] = bool(setting and setting["enabled"])
    policy = read(f"repos/{ORGANIZATION}/.github/contents/SECURITY.md")
    return {
        "projects": {str(project): list(items.values())},
        "security": {"policy": policy is not None, "private_reporting": reporting},
    }


def main(arguments: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--project", type=int, default=2, help="project number (default: 2)")
    parser.add_argument("--release", default="0.7", help="release value (default: 0.7)")
    options = parser.parse_args(arguments)
    try:
        snapshot = read_snapshot(options.project, options.release)
    except (OSError, ReadError) as error:
        print(f"GitHub could not be read: {error}", file=sys.stderr)
        return 2
    report = build_report(snapshot, options.project, options.release)
    print(report.text(), end="")
    return 1 if report.open_points else 0


if __name__ == "__main__":
    sys.exit(main())
