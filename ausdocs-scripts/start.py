from dataclasses import dataclass, field
from datetime import date
import json
from pathlib import Path
import re
import subprocess
import sys
import questionary
from questionary import Choice

@dataclass
class Issue:
    date_created: str = ""
    last_updated: str | None = None
    date_closed: str | None = None
    id: int = -1
    url: str = ""
    title: str = ""
    branch: str = ""
    objectives: list[str] = field(default_factory=list)
    impl_steps: list[str] = field(default_factory=list)
    created_files: list[str]= field(default_factory=list)
    changed_files: list[str] = field(default_factory=list)
    deleted_files: list[str] = field(default_factory=list)
    notes: str = ""

    def create_git_issue(self):
        res = subprocess.run(
            [
                "gh", "issue", "create",
                "--title", self.title,
                "--body", "",
            ],
            check=True,
            capture_output=True,
            text=True,
        ).stdout

        self.url = res.strip()
        self.id = int(self.url.rsplit("/", 1)[-1])
        self.date_created = date.today().isoformat()

        subprocess.run(
            [
                "gh", "issue", "develop",
                f"{self.id}", "--name",
                self.branch, "--checkout"
            ],
            check=True
        )

        subprocess.run(
            [
                "gh", "issue", "edit", f"{self.id}",
                "body", self.render_markdown(),
            ],
            check=True,
        )

    def render_markdown(self) -> str:
        md: str = ""
        md = f"# Issue: {self.id} | {self.title}\n\n"
        md += f"**Branch:** {self.branch}\n\n"
        md += f"**URL:** {self.url}\n\n"
        md += f"**Date Created:** {self.date_created}\n\n"

        if self.last_updated is not None:
            md += f"**Last Updated:** {self.last_updated}\n\n"

        if self.date_closed is not None:
            md += f"**Date Closed:** {self.date_closed}\n\n"

        if self.objectives:
            md += "## Objectives\n\n"
            for obj in self.objectives:
                md += f"- {obj}\n"
            md += "\n"

        if self.impl_steps:
            md += "## Implementation Steps\n\n"
            for step in self.impl_steps:
                md += f"- [ ] {step}\n"
            md += "\n"

        if self.created_files:
            md += "## Created Files\n\n"
            for file in self.created_files:
                md += f"- {file}\n"
            md += "\n"

        if self.changed_files:
            md += "## Changed Files\n\n"
            for file in self.changed_files:
                md += f"- {file}\n"
            md += "\n"

        if self.deleted_files:
            md += "## Deleted Files\n\n"
            for file in self.deleted_files:
                md += f"- {file}\n"
            md += "\n"

        if self.notes:
            md += f"## Handoff Notes\n\n{self.notes}\n"

        return md

def main():
    cls()
    issue = Issue()
    new_branch = prompt("Create new branch? ")

    if new_branch:
        cls()
        issue.branch = questionary.text("Branch Name:").ask()

    else:
        while True:
            cls()
            print("Select Branch: ")
            branches = subprocess.run(
                ["git", "branch", "-l"],
                check=True,
                text=True,
                capture_output=True,
            ).stdout.splitlines()

            issue.branch = load_page(branches)
            break
    cls()

    issue.title = questionary.text("Issue Name:").ask()
    cls()

    user_objectives: str | None = questionary.text(
        "Issue Objectives: ",
        multiline=True,
    ).ask()

    if user_objectives is not None:
        issue.objectives = user_objectives.splitlines()
    cls()

    impl_steps: str | None = questionary.text(
        "Implementation Steps",
        multiline=True,
    ).ask()

    if impl_steps is not None:
        issue.impl_steps = impl_steps.splitlines()

    if prompt("Create Issue? "):
        issue.create_git_issue()

    Path("Issue_outline.md").write_text(issue.render_markdown(), encoding="utf-8")

def prompt(msg) -> bool:
    while True:
        cls()
        answer = input(msg + "[y/n]").lower()
        if(answer == "y"):
            return True
        elif(answer == "n"):
            return False
        else:
            input("Incorrect input")
            continue

def load_page(options, page_len=10):
    page = 0
    previous_page = object()
    next_page = object()

    while True:
        start = page * page_len
        choices = list(options[start:start + page_len])

        if page > 0:
            choices.append(Choice("<- Previous Page", value=previous_page))
        if start + page_len < len(options):
            choices.append(Choice("Next Page ->", value=next_page))

        result = questionary.select(
            f"page - {page}",
            choices=choices
        ).ask()

        if result is next_page:
            page += 1
            cls()
        elif result is previous_page:
            page -= 1
            cls()
        else:
            return result

def cls():
    subprocess.run(['clear'], check=False)

main()
