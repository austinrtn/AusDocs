from pathlib import Path
import json
import re
import subprocess
import time
from Issue import Issue, Res

from rich import print
import questionary
from questionary import Choice

class CanceledProgram(Exception):
    pass

def main():
    cls()
    issue = Issue()

    fetch_origin = Res(
        cmd=["git", "fetch", "origin"],
        should_run=True,
        success_msg="Fetched Origin!",
        err_msg="Failed to fetch orgin.  Aborting program...",
    )
    Res.run_responses([fetch_origin])
    time.sleep(1)

    ## Select Branch
    cls()
    branch = select_branch()
    issue.branch = branch["name"]
    new_branch = branch["new_branch"]
    cls()

    ## Select Title
    issue.title = chk(questionary.text("Issue Name:").ask())
    cls()

    ## Select Label:
    label = select_label()
    issue.label = label["name"]
    new_label = label["new_label"]
    cls()

    ## Add Objectives (Optional)
    user_objectives: str | None = questionary.text(
        "Issue Objectives: ",
        multiline=True,
    ).ask()

    if user_objectives is not None:
        issue.objectives = [
            line for line in user_objectives.splitlines()
            if line.strip()
        ]
    cls()

    ## Add Implementation Steps (Optional)
    impl_steps: str | None = questionary.text(
        "Implementation Steps",
        multiline=True,
    ).ask()

    if impl_steps is not None:
        issue.impl_steps = impl_steps.splitlines()

    ## Create New Issue with user input
    cls()
    print(f"[bold]Title:[/bold] {issue.title}")
    print(f"[bold]Branch:[/bold] {issue.branch}")
    print(f"[bold]Label:[/bold] {issue.label}")

    for heading, items in (("Objectives", issue.objectives), ("Steps", issue.impl_steps)):
        print()
        print(f"[bold]{heading}:[/bold]")
        if items:
            for item in items:
                print(f"  • {item}")
        else:
            print("  N/A")

    print()
    if prompt("Create Issue? "):
        cls()
        issue.create_git_issue(new_branch, new_label)

def select_branch() -> dict:
    cls()
    branch = ""
    new_branch = prompt("Create new branch? ")

    if new_branch:
        cls()
        branch = questionary.text("Branch Name:", validate=validate_branch_name).ask()

    else:
        while True:
            cls()
            print("Select Branch: ")
            branches = subprocess.run(
                ["git", "branch", "--format=%(refname:lstrip=2)"],
                check=True,
                text=True,
                capture_output=True,
            ).stdout.splitlines()

            branch = load_page(branches)
            break
    cls()
    _ = chk(branch)
    return { "name": branch, "new_branch": new_branch }

def validate_branch_name(name: str) -> bool | str:
    result = subprocess.run(
        ["git", "check-ref-format", "--branch", name],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode == 0 and result.stdout == f"{name}\n":
        return True
    return "Enter a valid Git branch name, such as hopefully-the-last-time."

def select_label():
    label_output = subprocess.run(
        ["gh", "label", "list", "--json", "name"],
        check=True,
        capture_output=True,
        text=True
    ).stdout

    labels_json = json.loads(label_output)
    labels = [label["name"] for label in labels_json]

    print("Select Label: \n")
    labels.append(Choice("Add New Label", value="new"))
    sel_label = load_page(labels, page_len=15)

    new_label = False

    if sel_label == "new":
        cls()
        new_label = True
        sel_label = chk(questionary.text("New Label Name: ").ask())

    return {"name": sel_label, "new_label": new_label}

def chk(input: str) -> str:
    if input == None:
        raise CanceledProgram
    return input

def prompt(msg) -> bool:
    while True:
        answer = questionary.text(msg + "[y/n]").ask()
        if answer != None:
            answer = answer.lower()
        else:
            raise CanceledProgram

        if answer == "y" :
            return True
        elif answer == "n":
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

try:
    main()
except CanceledProgram, KeyboardInterrupt:
    print("Program exited without making any changes.")
