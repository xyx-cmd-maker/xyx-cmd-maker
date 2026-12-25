import json
import subprocess
import unittest
from unittest.mock import patch

from scripts.selected_repos import selected_names


def repo(identifier, name, *, topics=(), commits=5, size=1024, **changes):
    return {
        "databaseId": identifier, "name": name,
        "isArchived": False, "isDisabled": False, "isFork": False, "isPrivate": False,
        "isMirror": False, "isTemplate": False, "isEmpty": False,
        "primaryLanguage": {"name": "Python"},
        "repositoryTopics": {"nodes": [{"topic": {"name": t}} for t in topics]},
        "readme": {"__typename": "Blob", "byteSize": size} if size is not None else None,
        "lower": None, "titleCase": None, "upper": None,
        "defaultBranchRef": {"target": {"history": {"totalCount": commits}}},
        **changes,
    }


PROFILE = repo(1508479221, "xyx-cmd-maker")


def page(*nodes, cursor=None, total=None, owner=243991048):
    return {"data": {"user": {"databaseId": owner, "repositories": {
        "nodes": nodes,
        "totalCount": len(nodes) if total is None else total,
        "pageInfo": {"hasNextPage": cursor is not None, "endCursor": cursor},
    }}}}


def response(payload):
    return subprocess.CompletedProcess([], 0, stdout=json.dumps(payload).encode())


@patch("scripts.selected_repos.subprocess.run")
class SelectionTests(unittest.TestCase):
    def test_order_renames_and_pagination(self, run):
        run.side_effect = [
            response(page(
                repo(1, "older"), repo(1429130820, "last"),
                repo(1414011489, "third"), repo(1471932610, "second"),
                cursor="next", total=8,
            )),
            response(page(
                repo(1414208429, "fourth"), PROFILE,
                repo(1502713188, "renamed", commits=1, size=None, primaryLanguage=None),
                repo(2, "newer"), total=8,
            )),
        ]
        self.assertEqual(selected_names(),
                         ["renamed", "second", "third", "fourth", "last", "newer", "older"])
        self.assertIn("endCursor=next", run.call_args.args[0])

    def test_requirements_and_topics(self, run):
        run.return_value = response(page(
            PROFILE, repo(1, "threshold"), repo(2, "short", size=1023),
            repo(3, "young", commits=4), repo(4, "docs", primaryLanguage=None),
            repo(5, "missing", size=None), repo(6, "unborn", defaultBranchRef=None),
            repo(7, "opted-in", topics=["selected-work"], primaryLanguage=None,
                 size=None, commits=1),
            repo(8, "opted-out", topics=["selected-work", "no-showcase"]),
            repo(9, "directory", readme={"__typename": "Tree"}),
            repo(10, "lowercase", size=None, lower={"__typename": "Blob", "byteSize": 1024}),
            repo(1502713188, "curated", topics=["no-showcase"]),
        ))
        self.assertEqual(selected_names(), ["lowercase", "opted-in", "threshold"])

    def test_exclusions_override_priority_and_topic(self, run):
        for flag in ("isArchived", "isDisabled", "isFork", "isPrivate",
                     "isMirror", "isTemplate", "isEmpty"):
            with self.subTest(flag=flag):
                run.return_value = response(page(
                    PROFILE, repo(1502713188, "hidden", topics=["selected-work"], **{flag: True}),
                ))
                self.assertEqual(selected_names(), [])
        run.return_value = response(page(
            PROFILE, repo(1422218653, "publication", topics=["selected-work"]),
            repo(1, ".github"), repo(2, "Anonymous-Example"),
            repo(3, "example-review-artifact", topics=["selected-work"]),
            repo(4, "Example_Anon"), repo(5, "blind-review"),
            repo(6, "project-double-blind"), repo(7, "AnonymousRepo"),
        ))
        self.assertEqual(selected_names(), [])

    def test_invalid_snapshot_cannot_clear_or_replace_existing_work(self, run):
        incomplete = repo(1, "incomplete")
        del incomplete["isPrivate"]
        for payload in (
            page(), page(repo(1, "xyx-cmd-maker")), page(PROFILE, owner=1),
            page(PROFILE, total=2), page(PROFILE, PROFILE), page(PROFILE, None),
            page(PROFILE, incomplete), page(PROFILE, repo(1, "partial", isArchived=None)),
            page(PROFILE, repo(1, "bad-blob", readme={"__typename": "Blob"})),
            page(PROFILE, repo(1, "invalid/name")), page(PROFILE, repo(1, "x" * 101)),
            page(PROFILE) | {"errors": [{"message": "hidden"}]},
        ):
            with self.subTest(payload=payload):
                run.return_value = response(payload)
                with self.assertRaises(RuntimeError) as error:
                    selected_names()
                self.assertNotIn("hidden", str(error.exception))

    def test_inconsistent_pagination(self, run):
        for second in (page(repo(1, "one"), total=3),
                       page(repo(1, "one"), cursor="again", total=2)):
            run.side_effect = [response(page(PROFILE, cursor="again", total=2)), response(second)]
            with self.assertRaises(RuntimeError):
                selected_names()

    def test_cli_failures_are_sanitized(self, run):
        run.side_effect = [subprocess.CalledProcessError(1, "hidden"),
                           subprocess.TimeoutExpired("hidden", 60),
                           subprocess.CompletedProcess([], 0, stdout=b"hidden")]
        for _ in range(3):
            with self.assertRaises(RuntimeError) as error:
                selected_names()
            self.assertNotIn("hidden", str(error.exception))
