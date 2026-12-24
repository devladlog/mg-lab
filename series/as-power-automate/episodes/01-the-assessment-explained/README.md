# The Assessment Explained: Format, Tasks and the Lab

Applied Skills: Power Automate, episode 1 of 6. The Microsoft Applied Skills assessment *Create and manage automated processes by using Power Automate* (PL-7002) explained from Microsoft Learn's own pages: how the lab works, how it's scored, the eleven tasks of the study guide, the two rules in the candidate agreement that shape how we prepare, and the lab we build for the rest of the series.

- **Series plan and the eleven tasks:** [Applied Skills: Power Automate](../../)
- **Lab script and practice material:** [lab/](../../lab/)
- **Study guide:** https://learn.microsoft.com/credentials/applied-skills/resources/study-guides/apl-7002

## Goal

Know how the 45-minute lab works and how it's scored, know the eleven tasks, and have a practice environment and the lab kit ready for episode 2.

## Prerequisites

- For tasks 1 to 5: public Microsoft Learn pages.
- For tasks 6 to 8: a Power Platform environment (a sandbox or a standard trial environment; new developer environments can't be created since 15 November 2026), a Microsoft 365 account with SharePoint, OneDrive and Outlook, Python 3.10 or later and the Azure CLI.

## Tasks

1. Open the [credential page](https://learn.microsoft.com/credentials/applied-skills/create-and-manage-automated-processes-with-power-automate/) and the [study guide](https://learn.microsoft.com/credentials/applied-skills/resources/study-guides/apl-7002). Copy the eleven tasks into your own checklist (the table in the [series plan](../../#the-eleven-tasks-and-the-episodes) has our IDs).
2. Read the [Applied Skills FAQ](https://learn.microsoft.com/credentials/support/applied-skills-faq): an Applied Skill versus a certification.
3. Read [assessment duration and lab experience](https://learn.microsoft.com/credentials/support/assessment-duration-lab-experience) and the [assessment lab FAQ](https://learn.microsoft.com/credentials/support/assessment-lab-frequently-asked-questions): the virtual machine, the emails, the clock, the extension pop-up, reconnecting.
4. Read [scoring and score reports](https://learn.microsoft.com/credentials/support/assessment-scoring-reports), the [retake policy](https://learn.microsoft.com/credentials/support/retake-policy) and the [expiration policy](https://learn.microsoft.com/credentials/support/credential-expiration-policy).
5. Read the [candidate agreement](https://learn.microsoft.com/credentials/support/appliedskills-candidate-agreement): what you may not share, and that using AI in any way during the assessment is misconduct.
6. Get the lab kit: clone this repository and run the tests in [lab/](../../lab/) (`python -m pytest -q tests`).
7. Prepare your own lab: a SharePoint site you can create lists and libraries on, and the Contoso Procure purchase requests from the [build-along](../../../power-platform-build/episodes/01b-dataverse-model-real-data/) if you want to follow the Dataverse tasks. Set the four variables from the lab README and run `python src/scripts/aspa_lab.py check --site /sites/<your site>`: it only reads.
8. Before you ever launch the real lab: run the Lab Orientation and Connectivity Check from Learn, allow third-party cookies, and plan one sitting.

## Checks

- `aspa_lab.py check` reports the site as reachable and no ASPA lists, libraries, files, flows or test requests yet.
- You can say from memory: 45 minutes; one point per task in most cases, scored on the result; retake after 72 hours; the credential doesn't expire.
- The checklist from the episode: every task practised at least twice by hand; connectivity check done; in the lab, read every email first and write a task list; use the exact names the emails give.

## Microsoft Learn pages used

- [Credential: Create and manage automated processes by using Power Automate](https://learn.microsoft.com/credentials/applied-skills/create-and-manage-automated-processes-with-power-automate/)
- [Study guide APL-7002](https://learn.microsoft.com/credentials/applied-skills/resources/study-guides/apl-7002)
- [Learning path](https://learn.microsoft.com/training/paths/create-manage-automated-processes-by-using-power-automate/)
- [Applied Skills for educators](https://learn.microsoft.com/training/educator-center/programs/msle/appliedskills)
- [Applied Skills FAQ](https://learn.microsoft.com/credentials/support/applied-skills-faq)
- [Assessment duration and lab experience](https://learn.microsoft.com/credentials/support/assessment-duration-lab-experience)
- [Assessment lab FAQ](https://learn.microsoft.com/credentials/support/assessment-lab-frequently-asked-questions)
- [Assessment scoring and score reports](https://learn.microsoft.com/credentials/support/assessment-scoring-reports)
- [Retake policy](https://learn.microsoft.com/credentials/support/retake-policy)
- [Credential expiration policy](https://learn.microsoft.com/credentials/support/credential-expiration-policy)
- [Applied Skills candidate agreement](https://learn.microsoft.com/credentials/support/appliedskills-candidate-agreement)
- [Power Automate licensing FAQ](https://learn.microsoft.com/power-platform/admin/power-automate-licensing/faqs)
- [Power Automate licence types](https://learn.microsoft.com/power-platform/admin/power-automate-licensing/types)
- [Power Apps Developer Plan](https://learn.microsoft.com/power-platform/developer/plan)
- [Important changes: deprecation of unmanaged developer environments](https://learn.microsoft.com/power-platform/important-changes-coming#deprecation-of-unmanaged-developer-environments-and-the-power-apps-developer-plan)

Not affiliated with or endorsed by Microsoft. Every scenario in this series is our own; nothing shows or imitates the real assessment. All data is fictional (Contoso).
