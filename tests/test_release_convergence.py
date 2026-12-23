"""Tests of the release report over a recorded part of the release projects."""

import contextlib
import copy
import io
import json
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import release_convergence  # noqa: E402
from release_convergence import build_report, parse_item  # noqa: E402

SNAPSHOT = json.loads((ROOT / "tests/fixtures/release_convergence_snapshot.json").read_text())


def reference(raw):
    return parse_item(raw).reference


def set_value(raw, name, value):
    entry = next(entry for entry in raw["fields"] if entry["name"] == name)
    entry["value"] = {"name": {"raw": value}}


class ReleaseReport(unittest.TestCase):
    def setUp(self):
        self.snapshot = copy.deepcopy(SNAPSHOT)
        self.items = self.snapshot["projects"]["2"]

    def item(self, name):
        return next(raw for raw in self.items if reference(raw) == name)

    def converge(self, *still_open):
        for raw in self.items:
            if reference(raw) not in still_open and parse_item(raw).release == "0.7":
                set_value(raw, "Status", "Done")
                raw["content"]["state"] = "closed"
        self.snapshot["security"]["policy"] = True

    def open_references(self):
        return [item.reference for item in build_report(self.snapshot).open_items]

    def test_recorded_state_lists_every_open_item_of_the_release(self):
        self.assertEqual(
            sorted(self.open_references()),
            [
                ".github#24",
                "developer-workspace#14",
                "helianthus-gateway#1099",
                "helianthus-gateway#991",
                "helianthus-matterreg#24",
                "helianthus-vrc-explorer#328",
            ],
        )

    def test_release_with_every_item_done_has_no_open_point(self):
        self.converge()
        report = build_report(self.snapshot)
        self.assertEqual(report.open_points, 0)
        self.assertTrue(report.text().startswith("Release 0.7: converged\n"))

    def test_one_open_item_blocks_the_release(self):
        for name in (
            ".github#24",
            "helianthus-matterreg#24",  # Matter bench work outside the add-on
            "helianthus-gateway#1099",  # hardware session
            "helianthus-vrc-explorer#328",  # Explorer run inside that session
            "developer-workspace#14",  # workspace close-out
        ):
            with self.subTest(name):
                self.setUp()
                self.converge(name)
                self.assertEqual(self.open_references(), [name])
                self.assertEqual(build_report(self.snapshot).open_points, 1)

    def test_only_last_review_and_publication_are_exempt(self):
        self.converge(".github#31", ".github#32")
        self.assertEqual(build_report(self.snapshot).open_points, 0)
        self.assertEqual(
            [item.reference for item in build_report(self.snapshot, exempt=()).open_items],
            [".github#31", ".github#32"],
        )

    def test_item_without_a_status_blocks_the_release(self):
        self.converge()
        self.item(".github#24")["fields"] = [
            entry for entry in self.item(".github#24")["fields"] if entry["name"] != "Status"
        ]
        self.assertEqual(self.open_references(), [".github#24"])

    def test_open_audit_issue_blocks_although_the_project_says_done(self):
        self.converge()
        self.item(".github#22")["content"]["state"] = "open"
        report = build_report(self.snapshot)
        self.assertEqual([item.intake for item in report.unprocessed_intake], ["F35"])
        self.assertEqual(report.open_points, 1)

    def test_audit_issue_is_recognized_by_its_source_line_only(self):
        self.converge()
        content = self.item(".github#22")["content"]
        content["state"] = "open"
        content["labels"] = [{"name": "audit"}]
        content["body"] = "2026-11-08 0.7 audit, intake F35.\n"
        self.assertEqual(build_report(self.snapshot).open_points, 0)
        content["labels"] = []
        content["body"] = "Text.\n\n## Source\n\n2026-11-08 0.7 audit, intake F35.\n"
        self.assertEqual(build_report(self.snapshot).open_points, 1)

    def test_deferred_audit_issue_counts_only_after_it_moves_to_the_release(self):
        self.converge()
        self.assertEqual(parse_item(self.item("helianthus-matterreg#104")).release, "Deferred")
        self.assertEqual(build_report(self.snapshot).open_points, 0)
        set_value(self.item("helianthus-matterreg#104"), "Release", "0.7")
        self.assertEqual(self.open_references(), ["helianthus-matterreg#104"])

    def test_items_of_another_project_never_count(self):
        self.converge()
        other = self.snapshot["projects"]["4"][0]
        self.assertEqual(reference(other), "helianthus-matterreg#103")
        self.assertEqual(build_report(self.snapshot).open_points, 0)
        set_value(other, "Release", "0.7")
        self.assertEqual(build_report(self.snapshot).open_points, 0)

    def test_items_without_a_release_are_shown_but_not_counted(self):
        self.converge()
        report = build_report(self.snapshot)
        self.assertEqual(
            [item.reference for item in report.without_release], ["helianthus-vrc-explorer#280"]
        )
        self.assertIn("items without a release: 1", report.text())
        self.assertEqual(report.open_points, 0)

    def test_items_that_wait_for_the_owner_are_repeated_but_counted_once(self):
        self.converge("helianthus-gateway#991")
        report = build_report(self.snapshot)
        self.assertIn("Of these, waiting for the owner: 1\n- helianthus-gateway#991", report.text())
        self.assertEqual(report.open_points, 1)

    def test_missing_security_route_blocks_the_release(self):
        self.converge()
        self.snapshot["security"]["policy"] = False
        self.snapshot["security"]["private_reporting"]["helianthus-gateway"] = False
        self.assertEqual(
            build_report(self.snapshot).security,
            [".github has no SECURITY.md", "helianthus-gateway: private reporting is off"],
        )

    def test_title_of_a_private_repository_is_not_printed(self):
        text = build_report(self.snapshot).text()
        self.assertIn("- developer-workspace#14 (Todo, audit intake F38)\n", text)
        self.assertNotIn("A title from a private repository", text)

    def test_unreadable_item_is_listed(self):
        self.converge()
        hidden = {"content": None, "fields": copy.deepcopy(self.item(".github#24")["fields"])}
        self.items.append(hidden)
        set_value(hidden, "Status", "Todo")
        set_value(hidden, "Release", "0.7")
        self.assertEqual(self.open_references(), ["item that this account cannot read"])


class Command(unittest.TestCase):
    def run_main(self, **patch):
        out, err = io.StringIO(), io.StringIO()
        with mock.patch.object(release_convergence, "read_snapshot", **patch):
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                return release_convergence.main([]), out.getvalue(), err.getvalue()

    def test_exit_status_tells_open_from_converged(self):
        self.assertEqual(self.run_main(return_value=copy.deepcopy(SNAPSHOT))[0], 1)
        empty = {
            "projects": {"2": []},
            "security": {"policy": True, "private_reporting": {}},
        }
        self.assertEqual(self.run_main(return_value=empty)[0], 0)

    def test_failed_read_is_no_result(self):
        status, out, err = self.run_main(side_effect=release_convergence.ReadError("no answer"))
        self.assertEqual((status, out), (2, ""))
        self.assertIn("no answer", err)

    def test_every_request_is_a_read(self):
        answers = {
            "fields": [[{"id": 7, "name": "Status"}, {"id": 8, "name": "Release"}]],
            "items": [SNAPSHOT["projects"]["2"]],
            "repos": [[{"name": "helianthus-gateway", "archived": False}]],
            "private-vulnerability-reporting": {"enabled": True},
            "SECURITY.md": {"name": "SECURITY.md"},
        }

        def answer(command, **_):
            self.assertEqual(command[:4], ["gh", "api", "--method", "GET"])
            body = json.dumps(answers[command[4].rsplit("/", 1)[-1]])
            return subprocess.CompletedProcess(command, 0, body, "")

        with mock.patch.object(subprocess, "run", side_effect=answer) as run:
            snapshot = release_convergence.read_snapshot(2, "0.7")
        self.assertEqual(len(snapshot["projects"]["2"]), len(SNAPSHOT["projects"]["2"]))
        self.assertEqual(
            snapshot["security"],
            {"policy": True, "private_reporting": {"helianthus-gateway": True}},
        )
        queries = [part for call in run.call_args_list for part in call.args[0] if part[:2] == "q="]
        self.assertIn('q=release:"0.7" -status:Done', queries)


if __name__ == "__main__":
    unittest.main()
