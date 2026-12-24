#!/usr/bin/env python3
"""Build the episode's local Git repository for the merge conflict (MB-500 Exam Prep, episode 4).

main holds the ContosoFacilities model with the table CprFacilitySite (SiteId, Name, Active). Two feature branches
start from it and add a field in the same place in the same file:

  feature/site-city      developer A adds City (LogisticsAddressCity)
  feature/site-manager   developer B adds SiteManager (Name)

Usage:
  python3 make_conflict_repo.py <new or empty folder>

Then, in that folder:
  git merge feature/site-city       # a fast-forward: main hasn't moved
  git merge feature/site-manager    # stops with a content conflict in CprFacilitySite.xml

The repository is local: no remote, nothing is pushed. Fictional Contoso data. Needs Git and Python 3.8 or later.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "git"
TABLE = Path("Metadata/ContosoFacilities/ContosoFacilities/AxTable/CprFacilitySite.xml")
DEV_A = ("Contoso Developer A", "developer.a@contoso.example")
DEV_B = ("Contoso Developer B", "developer.b@contoso.example")


def git(repo: Path, *args: str, who: tuple[str, str] = DEV_A) -> None:
    cmd = ["git", "-c", f"user.name={who[0]}", "-c", f"user.email={who[1]}", "-c", "commit.gpgsign=false",
           "-C", str(repo), *args]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL)


def build(dest: Path) -> Path:
    if dest.exists() and any(dest.iterdir()):
        raise SystemExit(f"{dest} isn't empty: choose a new folder")
    if shutil.which("git") is None:
        raise SystemExit("Git isn't on PATH")
    dest.mkdir(parents=True, exist_ok=True)
    git(dest, "init", "-q")
    git(dest, "symbolic-ref", "HEAD", "refs/heads/main")
    shutil.copytree(SRC / "teaching-repo", dest, dirs_exist_ok=True)
    shutil.copyfile(SRC / "gitignore.txt", dest / ".gitignore")
    git(dest, "add", "-A")
    git(dest, "commit", "-q", "-m", "Add the ContosoFacilities model and the table CprFacilitySite")

    git(dest, "checkout", "-q", "-b", "feature/site-city")
    shutil.copyfile(SRC / "variants" / "CprFacilitySite.city.xml", dest / TABLE)
    git(dest, "commit", "-q", "-am", "Add City to CprFacilitySite")

    git(dest, "checkout", "-q", "main")
    git(dest, "checkout", "-q", "-b", "feature/site-manager", who=DEV_B)
    shutil.copyfile(SRC / "variants" / "CprFacilitySite.manager.xml", dest / TABLE)
    git(dest, "commit", "-q", "-am", "Add SiteManager to CprFacilitySite", who=DEV_B)

    git(dest, "checkout", "-q", "main")
    return dest


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print(__doc__)
        return 2
    repo = build(Path(argv[0]).expanduser().resolve())
    print(f"Repository ready on main, with feature/site-city and feature/site-manager: {repo}")
    print("Next:  git merge feature/site-city   then   git merge feature/site-manager")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
