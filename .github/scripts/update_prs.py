"""Rewrite the merged pull requests list in README.md using public GitHub data."""
import json
import os
import re
import subprocess

AUTHOR = os.environ.get("PROFILE_USER", "cordeirops")
START = "<!-- MERGED_PRS -->"
END = "<!-- MERGED_PRS_END -->"

# Nicer names for known repositories. Others show up under their repository name.
NAMES = {
    "redhat-developer/lsp4ij": ("LSP4IJ", "LSP and DAP client for IntelliJ, by Red Hat"),
    "kubeflow/kale": ("Kubeflow Kale", "Jupyter notebooks to Kubeflow Pipelines"),
    "kestra-io/kestra": ("Kestra", "workflow orchestration platform"),
    "Rajath2005/SmartCityApp": ("SmartCityApp", "city attractions app"),
}


def fetch():
    out = subprocess.check_output(
        ["gh", "search", "prs", f"--author={AUTHOR}", "--merged", "--visibility", "public",
         "--limit", "1000", "--json", "repository,title,url,closedAt"],
        encoding="utf-8")
    return [p for p in json.loads(out)
            if not p["repository"]["nameWithOwner"].lower().startswith(f"{AUTHOR}/".lower())]


def clean(title):
    title = re.sub(r"^(fix:\s*issue\s*#\d+\s*-\s*|issue-\d+:\s*|fix issue #\d+\s*-\s*)", "",
                   title.strip(), flags=re.IGNORECASE)
    return title.replace("[", "(").replace("]", ")").replace("<", "&lt;")


def render(prs):
    groups = {}
    for pr in sorted(prs, key=lambda p: p["closedAt"], reverse=True):
        groups.setdefault(pr["repository"]["nameWithOwner"], []).append(pr)

    blocks = []
    ordered = sorted(groups.items(), key=lambda g: (-len(g[1]), g[0]))
    for index, (repo, items) in enumerate(ordered):
        name, about = NAMES.get(repo, (repo, ""))
        summary = f"<b>{name}</b> ({len(items)})" + (f": {about}" if about else "")
        links = "\n".join(f"- [{clean(p['title'])}]({p['url']})" for p in items)
        tag = "<details open>" if index == 0 else "<details>"
        blocks.append(f"{tag}\n<summary>{summary}</summary>\n\n{links}\n\n</details>")
    return "\n\n".join(blocks)


def main():
    prs = fetch()
    if not prs:
        raise SystemExit("No pull requests returned, keeping README.md unchanged.")
    with open("README.md", encoding="utf-8") as readme:
        text = readme.read()
    head, rest = text.split(START, 1)
    tail = rest.split(END, 1)[1]
    with open("README.md", "w", encoding="utf-8", newline="\n") as readme:
        readme.write(f"{head}{START}\n{render(prs)}\n{END}{tail}")


if __name__ == "__main__":
    main()
