"""Choose public projects for the profile's Selected work animation."""

import json
import re
import subprocess


OWNER_ID = 243991048
PROFILE_ID = 1508479221
PUBLICATION_ID = 1422218653
CURATED = (1502713188, 1471932610, 1414011489, 1414208429, 1429130820)
EXCLUDED_FLAGS = (
    "isArchived", "isDisabled", "isFork", "isPrivate", "isMirror", "isTemplate", "isEmpty",
)
REVIEW_NAME = re.compile(
    r"(?:^|[._-])(?:anon(?:ymous|ymi[sz]ed)?(?:repo(?:sitory)?|code|artifact)?"
    r"|double[._-]?blind(?:[._-]?review)?|blind[._-]?review"
    r"|review[._-]?artifacts?|artifacts?[._-]?(?:for[._-]?)?review)(?:[._-]|$)",
    re.IGNORECASE,
)

QUERY = """
query($endCursor: String) {
  user(login: "xyx-cmd-maker") {
    databaseId
    repositories(first: 50, after: $endCursor, privacy: PUBLIC, ownerAffiliations: [OWNER],
                 orderBy: {field: CREATED_AT, direction: ASC}) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes {
        databaseId name isArchived isDisabled isFork isPrivate isMirror isTemplate isEmpty
        primaryLanguage { name }
        repositoryTopics(first: 25) { nodes { topic { name } } }
        readme: object(expression: "HEAD:README.md") { __typename ... on Blob { byteSize } }
        lower: object(expression: "HEAD:readme.md") { __typename ... on Blob { byteSize } }
        titleCase: object(expression: "HEAD:Readme.md") { __typename ... on Blob { byteSize } }
        upper: object(expression: "HEAD:README.MD") { __typename ... on Blob { byteSize } }
        defaultBranchRef { target { ... on Commit { history(first: 1) { totalCount } } } }
      }
    }
  }
}
"""


def _count(value):
    if type(value) is not int or value < 0:
        raise ValueError
    return value


def _include(repo):
    flags = [repo[key] for key in EXCLUDED_FLAGS]
    if not all(isinstance(flag, bool) for flag in flags):
        raise ValueError
    nodes = repo["repositoryTopics"]["nodes"]
    if not isinstance(nodes, list):
        raise ValueError
    topics = {item["topic"]["name"] for item in nodes}
    if not all(isinstance(topic, str) and topic for topic in topics):
        raise ValueError

    language, branch = repo["primaryLanguage"], repo["defaultBranchRef"]
    if language is not None and not (isinstance(language["name"], str) and language["name"]):
        raise ValueError
    size = 0
    for key in ("readme", "lower", "titleCase", "upper"):
        readme = repo[key]
        if readme is not None and readme["__typename"] != "Tree":
            size = max(size, _count(readme["byteSize"]))
    commits = 0 if branch is None else _count(branch["target"]["history"]["totalCount"])

    identifier, name = repo["databaseId"], repo["name"]
    if (any(flags) or identifier in (PROFILE_ID, PUBLICATION_ID)
            or name.lower() in ("xyx-cmd-maker", ".github") or REVIEW_NAME.search(name)
            or "no-showcase" in topics):
        return False
    return (identifier in CURATED or "selected-work" in topics
            or (language is not None and commits >= 5 and size >= 1024))


def _repositories():
    """Require a consistent set of pages before publishing any names."""
    repos: dict[int, dict] = {}
    names, cursors = set(), set()
    cursor = total = None
    while True:
        command = ["gh", "api", "graphql", "--hostname", "github.com", "-f", f"query={QUERY}"]
        if cursor is not None:
            command.extend(["-f", f"endCursor={cursor}"])
        result = subprocess.run(command, capture_output=True, check=True, timeout=60)
        payload = json.loads(result.stdout)
        if not isinstance(payload, dict) or payload.get("errors"):
            raise ValueError
        user = payload["data"]["user"]
        if _count(user["databaseId"]) != OWNER_ID:
            raise ValueError
        page = user["repositories"]
        count = _count(page["totalCount"])
        if total is not None and count != total:
            raise ValueError
        total = count
        nodes = page["nodes"]
        if not isinstance(nodes, list) or not nodes or len(repos) + len(nodes) > total:
            raise ValueError
        for repo in nodes:
            identifier, name = _count(repo["databaseId"]), repo["name"]
            if not identifier or not re.fullmatch(r"[a-zA-Z0-9._-]{1,100}", name):
                raise ValueError
            if identifier in repos or name.lower() in names:
                raise ValueError
            repos[identifier] = repo
            names.add(name.lower())

        info = page["pageInfo"]
        cursor = info["endCursor"]
        if info["hasNextPage"] is False:
            break
        if (info["hasNextPage"] is not True or len(repos) == total
                or not isinstance(cursor, str) or not cursor or cursor in cursors):
            raise ValueError
        cursors.add(cursor)

    if len(repos) != total or repos[PROFILE_ID]["name"].lower() != "xyx-cmd-maker":
        raise ValueError
    return repos


def selected_names() -> list[str]:
    """Return the curated order, then qualifying additions newest first."""
    try:
        repos = _repositories()
        selected = {key: repo["name"] for key, repo in repos.items() if _include(repo)}
        return ([selected[key] for key in CURATED if key in selected]
                + [selected[key] for key in reversed(selected) if key not in CURATED])
    except (OSError, subprocess.SubprocessError, KeyError, TypeError, ValueError):
        # Never forward CLI diagnostics or partial GraphQL responses to the public log.
        raise RuntimeError("Could not verify the complete public repository list.") from None
