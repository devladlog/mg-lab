# X++ Source Control: Azure DevOps, Git, TFVC, GitHub

MB-500 Exam Prep, episode 4 of 17. This is the second area of skill group 2, *apply developer tools*: manage source code and artifacts by using Azure DevOps and GitHub version control. It has three skills: create, check out, review, and check in code; maintain project artifacts; and compare code and resolve version conflicts. You learn what goes in the repository, TFVC and Git in Visual Studio, shelvesets and pull requests, branch policies and the build artifacts. Then you work through a real merge conflict in a table's XML and resolve it the careful way.

- **Series plan, episode list and coverage table:** [MB-500 Exam Prep](../../)
- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-500

## What is here

| Path | What |
|---|---|
| `src/git/teaching-repo/` | The teaching repository: `BuildPipeline/` (`nuget.config`, `packages.config`) and `Metadata/ContosoFacilities/` with the model descriptor and the table `CprFacilitySite` |
| `src/git/gitignore.txt` | The repository's `.gitignore`: build output and local Visual Studio files |
| `src/git/variants/` | The table as developer A changes it (`city`), as developer B changes it (`manager`), and the reviewed merge resolution (`resolved`) |
| `src/scripts/make_conflict_repo.py` | Builds the local Git repository with `main` and the two feature branches |
| `src/scripts/check_table_fields.py` | Validates a merged table file: no markers, well-formed XML, one name per field, no duplicates |
| `tests/` | Offline tests for the files and both scripts (`python3 -m pytest -q tests`) |

The table XML is a simplified copy of what Visual Studio stores for a table: enough for Git to treat it the same way. The NuGet feed URL and package versions in `BuildPipeline/` are placeholders. The episode shows the Visual Studio, Azure DevOps and GitHub steps on the Learn pages that document them; the merge conflict is real.

## Goal

Know what belongs in an X++ repository and what never does. Use the TFVC and Git vocabularies correctly, pick the right review workflow, and treat a merge without conflict markers as unproven until you've validated it as a table.

## Prerequisites

- Git and Python 3.8 or later. Any editor; VS Code shows the conflict markers clearly.
- Optional, for the live steps: a finance and operations developer environment with Visual Studio, and an Azure DevOps project with a Git repository.

## Tasks

1. **What goes in.** Open `src/git/teaching-repo/`. Learn's version control tutorial gives the structure: a `Metadata` folder with the source XML files, organized by package and model, and a `Projects` folder with the Visual Studio projects. You map `Metadata` to the root of your local model store and `Projects` to your local projects folder. Then find the step people miss: the **model descriptor**, the XML manifest of the model in the package's `Descriptor` folder. Adding the solution doesn't add it. If it isn't checked in, the build and the next developer who gets latest won't find the model. One element is one file, which is why two developers can work on different elements without meeting in a merge.
2. **What never goes in.** Read `src/git/gitignore.txt`. Leave out build output and local Visual Studio files (`bin`, `obj`, `.vs`, user files). Microsoft's packages stay out too: the build gets the standard application as NuGet packages from a feed. So does the cross-reference database, which Visual Studio builds on your machine, and so do secrets: a pipeline's credentials live in its service connection. If it can be rebuilt or downloaded, it doesn't belong in version control.
3. **Git or TFVC.** Read Azure DevOps' comparison. Git is the default for new projects and gets all future investment; TFVC is feature complete, and both can live in the same project. Git is distributed: every developer has the whole repository, with history and compare available offline, and branches are lightweight. TFVC is centralized: history lives on the server and branches are server paths. Server workspaces check files out publicly, which allows locking; local workspaces let you work offline and resolve conflicts when you check in. Learn the [two vocabularies](#the-same-job-two-vocabularies).
4. **X++ in Git.** Read Learn's four considerations. The finance and operations build tools exist only as an Azure DevOps extension, so for full CI/CD keep the Git repository in Azure DevOps. Mapping Git to the packages folder takes extra configuration, as it does with TFVC. Lifecycle Services checks for a TFVC repository when it deploys build environments. And branching strategies differ between the two.
5. **TFVC in Visual Studio.** Walk through [the TFVC steps](#tfvc-in-visual-studio) on Learn's *Working in Visual Studio* unit. Get latest before you check in, so you reconcile other people's changes first. When *Get Latest* finds a conflict it can't resolve, the **Resolve Conflicts** window offers three options per file:
   - **Take Source**: the server's version, and your local changes are lost.
   - **Keep Local**: your version, and the server's is lost.
   - **Merge using Merge Tool**: both side by side, and you keep or discard each change.

   You can't check in while any conflict is unresolved. Those three names are TFVC vocabulary: don't use them for Git.
6. **Git in Visual Studio.** Walk through [the Git steps](#git-in-visual-studio). In Git, *checkout* switches branches; it doesn't mark a file for editing. When you add a model, confirm its descriptor is staged. A commit is a local snapshot, not a review. A push shares the branch, it doesn't merge it. For a commit that others already have, *revert* creates a new commit that undoes it, instead of rewriting history. If your team rebases feature branches, follow its policy, and never rebase commits that other developers depend on.
7. **Two review workflows.** With TFVC, you review a **shelveset** before the check-in: in **My Work**, select **Request Review**, name your reviewers and optionally suspend your work while you wait. Reviewers open the shelveset, compare each file and send comments. With Git and GitHub, you push a branch and open a **pull request** against the target branch. If your organization turns it on, Copilot can do a first review, but the human review and the required checks still decide. When your team allows it, **squash and merge** turns a branch's work in progress into one commit on the base branch.
8. **Branching for X++.** Read Learn's branching page. X++ systems are business critical, testing takes a long time, and merge conflicts are relatively frequent. So isolate untested code, separate code in development from code ready for testing, and keep code in test away from production. Lock the production branch so it changes only through merges, and require a minimum number of reviewers in Git, or gated check-ins in TFVC. In Git, keep branches short-lived and sync often.
9. **Build the conflict repository.** Run `python3 src/scripts/make_conflict_repo.py <new folder>`. Then, in that folder, run `git log --oneline --graph --all`: `main` has the table with SiteId, Name and Active, and both feature branches start from it. Developer A adds City (`LogisticsAddressCity`) and developer B adds SiteManager (`Name`), both right after Active, in the same place in the same file.
10. **Merge, and meet the conflict.** Run `git merge feature/site-city`: a fast-forward, because `main` hasn't moved. Run `git merge feature/site-manager`: Git reports a content conflict in `CprFacilitySite.xml`, and `git status` shows the file as unmerged on both sides.
11. **Look before you accept both.** Open the table file. Git found the opening line of the new field element identical on both sides, so it left it above the markers, and the closing line below them. Only the names and data types conflict. Now picture the tempting button, *Accept both changes*: the markers disappear, the XML is well formed, and the table has one field with two names and two data types instead of two fields. Run `python3 <episode folder>/src/scripts/check_table_fields.py <path to the table file>` now: it fails on the markers. If you try *accept both* in your editor, it fails with `field 4 has 2 names`. A merge tool can't know what a table field is.
12. **Resolve and validate.** Write two complete field elements, City and SiteManager, the way a reviewer would accept them (`src/git/variants/CprFacilitySite.resolved.xml` is the reference). Run the check again: five fields, each with one name. Only then run `git add` on the file and `git commit` to finish the merge, and look at `git log --oneline --graph`: both branches are joined.
13. **After a merge, in a real project.** Open the element in its designer, where a broken merge is obvious. Build the model, synchronize the database and run the tests. Compare the file with its previous version to see what the merge changed. If a wrong commit is already shared, revert it with a new commit and push that through the normal review, instead of resetting the branch or force-pushing.
14. **Compare code.** Learn the four tools in Visual Studio:
    - **Compare with Latest Version**: your pending edits against the repository.
    - **View History**: every version of a file or folder; compare any two.
    - **Annotate**: who changed each line and when, in both systems.
    - **Application Explorer** > **Compare**: an element against another version, typically from source control, at the level of elements instead of text lines.
15. **GitHub or Azure Repos.** Both are standard Git, so the Visual Studio steps don't change. The pipeline makes the difference: the build tools are an Azure DevOps extension, which is why Learn points to Azure DevOps for full CI/CD. A GitHub repository still gives you pull requests, branch protection and, if your organization turns it on, a first review by Copilot.
16. **The build artifacts.** Read Learn's CI/CD page for the unified developer experience and the nightly build tutorial. The pipeline uses two Azure DevOps extensions: the finance and operations tools and the Power Platform build tools. The build uses the *Create Deployable Package* task, version 3, with *Create Power Platform unified package* checked, and *Add Licenses* version 1 when a model needs a licence. The release installs the Power Platform tools, checks the connection with *WhoAmI* and deploys the package. The build needs from your repository: an X++ project for each package, the model descriptors under `Metadata`, `nuget.config` (your Azure Artifacts feed) and `packages.config` (the five build reference packages). Open both files in `src/git/teaching-repo/BuildPipeline/`: the platform and application packages have independent version numbers, and both must match what you restore.

## Checks

- `git merge feature/site-manager` stops with a content conflict in `CprFacilitySite.xml`.
- `check_table_fields.py` fails on the conflicted file and on an *accept both* result, and passes with `OK 5 field(s)` on your resolution.
- `git log -1 --format=%P` on `main` shows two parents: the merge commit.
- Quick check:
  - A new model builds on your machine but not in the pipeline, and the next developer can't see it. What's missing? The model descriptor isn't checked in.
  - Your team uses TFVC. How do you get a change reviewed before it's in? A shelveset with **Request Review**, not a pull request.
  - A shared commit broke the build. Reset and force-push, or revert? Revert with a new commit, through the normal review.

## Reference tables

### The same job, two vocabularies

| Job | TFVC | Git |
|---|---|---|
| Start work | Get Latest, edit (checks out) | Clone, new branch |
| Save a change | Check in a changeset | Commit, then push |
| Review | Shelveset + Request Review | Pull request |
| Conflicts appear | Get, check in, merge, unshelve | Pull, merge |
| See history | On the server only | On your machine too |
| Mark a version | Label | Tag |
| Undo a shared change | Roll back the changeset | Revert the commit |

### TFVC in Visual Studio

| Step | How |
|---|---|
| Map | `Metadata` to the local model store, `Projects` to the local projects folder |
| Get | Source Control Explorer > Get Latest Version |
| Edit | Editing in Solution Explorer checks the file out |
| Review | Team Explorer > Pending Changes; Compare with Latest Version |
| Check in | A comment (and a work item) > Check In |
| Undo | Source control > Undo > Pending Changes |
| History | View History > a changeset > Rollback |

### Git in Visual Studio

| Step | What it means |
|---|---|
| Git > Clone Repository | Confirm the local path and the remote |
| Git > New Branch | For example `feature/site-city`, with *Checkout branch* |
| Edit in the designers | Save |
| Git Changes | Inspect every diff, the descriptor included |
| Stage | Only the files that belong |
| Commit Staged | A local snapshot, not yet shared |
| Push (or Sync) | Shares the branch; doesn't merge it |
| Pull request | The review and the merge happen here |

### Project artifacts you maintain

| Artifact | Where |
|---|---|
| Element files | One XML file per element, per model |
| Model descriptor | `Metadata\<Package>\Descriptor\<Model>.xml` |
| Visual Studio | The `.rnrproj` project per package, and the solution |
| Label files | The label file element and its texts per language (episode 6) |
| Build configuration | `nuget.config`, `packages.config`, the pipeline definition |
| Repository rules | `.gitignore`, branch policies, required reviewers |

### Hosted builds: compile and package only

- No X++ unit tests with SysTest, no database synchronization, nothing that needs the application server.
- The packaging step needs NuGet 3.3.0 or earlier: later versions use semantic versioning that package generation doesn't accept.
- The NuGet packages must be the same version as your environment, or later.
- A package accepts only one version per module.

### What Learn says, in one breath

- Check in the model descriptor, or the model doesn't exist for anyone else.
- *Check out* marks a file for editing in TFVC, and switches branches in Git.
- A merge without conflict markers isn't automatically a correct merge.
- Lifecycle Services build environments look for a TFVC repository, even when your code lives in Git.

## Microsoft Learn pages used

- [MB-500 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-500)
- Version control: [version control, metadata search and navigation](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/dev-tools/version-control-metadata-navigation) · [X++ in Git](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/dev-tools/git-intro) · [branching](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/dev-tools/branching) · [choosing Git or TFVC](https://learn.microsoft.com/azure/devops/repos/tfvc/comparison-git-tfvc)
- Training: [working in Visual Studio](https://learn.microsoft.com/training/modules/manage-source-code-version-control-finance-operations/03-visual-studio) · [manage and perform code reviews](https://learn.microsoft.com/training/modules/manage-source-code-version-control-finance-operations/04-code-review)
- Builds: [CI/CD for the unified developer experience](https://learn.microsoft.com/power-platform/developer/unified-experience/finance-operations-pipelines) · [nightly build pipeline tutorial](https://learn.microsoft.com/power-platform/admin/unified-experience/tutorial-build-pipeline-azure-devops) · [hosted build automation](https://learn.microsoft.com/dynamics365/fin-ops-core/dev-itpro/dev-tools/hosted-build-automation)

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All code and data are fictional (Contoso).
