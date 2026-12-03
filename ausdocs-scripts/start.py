import json
import re
import subprocess
import sys
import questionary
from questionary import Choice

def main():
    cls()
    new_branch = prompt("Create new branch? ")

    selected_branch = None
    if new_branch:
        cls()
        selected_branch = input("Enter Branch Name: ")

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

            selected_branch = load_page(branches)
            break


    cls()
    form = questionary.form(
    issue_name=questionary.text("Issue Name:"),
    )

    cls()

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
