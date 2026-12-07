from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
import subprocess

@dataclass
class Res:
    cmd: list[str]
    should_run: bool
    success_msg: str
    err_msg: str
    subprocess: subprocess.CompletedProcess[str] | None = field(init=False, default=None)
    success: bool = field(init=False, default=False)
    stdout: str | None = field(init=False, default=None)
    stderr: str | None = field(init=False, default=None)

    @classmethod
    def run_responses(cls, responses):
        for res in responses:
            if res.should_run:
                res.run()
            else:
                continue
            if res.success:
                print(res.success_msg)
            else:
                print(res.err_msg)
                print(res.stderr)
                if res.subprocess is not None:
                    res.subprocess.check_returncode()
                break

    def run(self) -> bool:
        self.reset()

        self.subprocess = subprocess.run(
            self.cmd,
            check=False,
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
        created_label = Res(
            cmd=["gh", "label", "create", self.label],
            should_run=new_label,
            success_msg="Label Created!",
            err_msg="Failed to create label.  No changes pushed to github"
        )

        created_issue = Res(
            cmd=[
                "gh", "issue", "create", "--title", self.title,
                "--label", self.label, "--body", "N.A",
            ],
            should_run=True,
            success_msg="Issue Created!",
            err_msg="Failed to created issue.  Terminating...",
        )

        Res.run_responses([created_label, created_issue])

        url = (created_issue.stdout or "").strip()
        _, separator, issue_number = url.rpartition("/issues/")
        if not separator or not issue_number.isdecimal():
            raise ValueError(f"Expected an issue URL from gh issue create, got {url!r}")

        self.id = int(issue_number)
        self.url = url

        developed_branch = Res(
            cmd=["gh", "issue", "develop", str(self.id), "--name", self.branch, "--checkout"],
            should_run=new_branch,
            success_msg="Branch Developed!",
            err_msg="Failed to develop branch.  Terminating..."
        )

        updated_body = Res(
            cmd=["gh", "issue", "edit", str(self.id), "--body", self.render_markdown()],
            should_run=True,
            success_msg="Updated Issue Body!",
            err_msg="Failed to update message body..."
        )

        switched_branch = Res(
            cmd=["git", "switch", self.branch],
            should_run=not new_branch,
            success_msg=f"Switched to branch: {self.branch}",
            err_msg=f"Failed to switch to branch: {self.branch}"
        )

        Res.run_responses([developed_branch, updated_body, switched_branch])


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
