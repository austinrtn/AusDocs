from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
import subprocess

@dataclass
class Issue:
    date_created: str = ""
    last_updated: str | None = None
    date_closed: str | None = None
    id: int = -1
    url: str = ""
    title: str = ""
    branch: str = ""
    label: str = ""
    objectives: list[str] = field(default_factory=list)
    impl_steps: list[str] = field(default_factory=list)
    created_files: list[str]= field(default_factory=list)
    changed_files: list[str] = field(default_factory=list)
    deleted_files: list[str] = field(default_factory=list)
    notes: str = ""

    def create_git_issue(self, new_branch: bool, new_label: bool):
        # Create a new issue
        res = subprocess.run(
            [
                "gh", "issue", "create",
                "--title", self.title,
                "--body", "",
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        if(res.returncode != 0):
            print(res.stderr)
            res.check_returncode()

        # Get the url of new issue
        self.url = res.stdout.strip()
        self.id = int(self.url.rsplit("/", 1)[-1])
        self.date_created = date.today().isoformat()

        # Link selected branch to issue, create new branch if necessary
        res = subprocess.run(
            [
                "gh", "issue", "develop",
                f"{self.id}", "--name",
                self.branch, "--checkout"
            ],
            check=False,
        )
        if(res.returncode != 0):
            print(res.stderr)
            res.check_returncode()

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
            md += "## Objectives\n"
            for obj in self.objectives:
                md += f"- {obj}\n"
            md += "\n"

        if self.impl_steps:
            md += "## Implementation Steps\n"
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
