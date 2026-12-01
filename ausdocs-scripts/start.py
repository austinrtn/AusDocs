import subprocess
import sys
import questionary

def main():
    while True:
        cls()
        new_branch = input("Create new branch?[y/n]").lower()
        if new_branch != "y" and new_branch != "n":
            continue
        else:
            break

    selected_branch = None
    if new_branch == "y":
        cls()
        selected_branch = input("Enter Branch Name: ")
    elif new_branch == "n":
        while True:
            cls()
            print("Select Branch: ")
            branches = subprocess.run(
                ["git", "branch", "-l"],
                check=True,
                text=True,
                capture_output=True,
            ).stdout.splitlines()

            for i, branch in enumerate(branches):
                print(f"[{i}] {branch}")

            try:
                idx = int(input())
                selected_branch = branches[idx]
                break
            except ValueError:
                print("Invalid Input, expecting integer...")
                input()
                continue


def mainn():
    cls()
    form = questionary.form(
        session_name=questionary.text("Session: "),
        desc=questionary.text("Description: "),
        type=questionary.select(
            "Issue Type:",
            ('Task', 'Bug', 'Feature'),
        )
    ).ask()

    if form is None:
        print("Invalid input.  Try again...")
        sys.exit(1)

    issues = subprocess.run(
        ["gh", "issue", "list"],
        check=True,
        capture_output=True,
        text=True
    ).stdout.splitlines()

    cls()
    issue_option = input(prompt =
        "[0] New Issue\n[1] Enter issue\n[2] Find Issue"
    )

    cls()
    if issue_option == "0":
        print("Issue Name: ")

    sys.exit(0)

    impl_steps=[]

    while True:
        cls()
        print("Add implementation steps (Enter q when finished):")
        step = input().capitalize()
        if step is None:
            continue
        if step == "Q":
            break
        else:
            impl_steps.append(step)

    form["desc"] += ("\n\n")
    form["desc"] += "\n".join(f"- [ ] {step}" for step in impl_steps)

    print("Creating Branch..")
    subprocess.run(
        ["git", "branch", "-c", form["session_name"]],
        check=True,
    )

    subprocess.run(
        [
            "gh", "issue", "create",
            "--title", form["session_name"],
            "--body", form["desc"],
            "--type", form["type"]
        ],
        check=True,
    )

def cls():
    subprocess.run(['clear'], check=False)

main()
