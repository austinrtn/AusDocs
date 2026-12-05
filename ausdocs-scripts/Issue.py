from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
import subprocess
from typing_extensions import TypedDict

@dataclass
class Res:
    cmd: list[str]
    err_msg: str
    subprocess: subprocess.CompletedProcess[str] | None = None
    success: bool = False
    stdout: str | None = None
    stderr: str | None = None

    def __init__(self, cmd: str, err_msg: str) -> None:
        self.cmd = cmd.split()
        self.err_msg = err_msg

    def run(self) -> bool:
        self.reset()

        self.subprocess = subprocess.run(self.cmd,
            check = False,
            capture_output=True,
            text=True,
        )
        self.success = self.subprocess.returncode == 0

        if self.success:
            self.stdout = self.subprocess.stdout
        else:
            self.stderr = self.subprocess.stderr

        return self.success

    def reset(self) -> None:
        self.success = False
        self.subprocess = None
        self.stdout = None
        self.stderr = None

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
        created_label = Res(cmd=f"gh label create {self.label}")
        created_issue = Res(cmd=f"gh issue create --title {self.title} --label {self.label} --body N.A")
        developed_branch = Res(cmd=f"gh issue develop {self.id} --name {self.branch} --checkout")
        switched_branch = Res(cmd=f"git switch {self.branch}")
        updated_body = Res(cmd=f"gh issue edit {self.id} --body {self.render_markdown()}")
        responses = [
            (created_label, new_label),
            (created_issue, True),
            (developed_branch, new_branch),
            (switched_branch, True),
            (updated_body, True)
        ]

        for res, should_run in responses:
            if should_run:
                res.run()
                if not res.success:
                    break


    def render_markdown(self) -> str:
        md: str = ""
        md = f"# Issue: {self.id} | {self.title}\n\n"
        md = f"# Label: {self.label}\n\n"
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
