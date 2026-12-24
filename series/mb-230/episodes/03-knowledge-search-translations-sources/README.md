# Knowledge Management: Search, Translations, Sources

MB-230 Exam Prep, episode 3 of 12. This episode covers sub-skills 1.2.1 to 1.2.5 (create and administer knowledge management). You configure knowledge search, its filters and the record types it works on, and add a category and an article template. You take an article from draft to published and publish a Portuguese (Portugal) translation. Then you add SharePoint as an external source and let Copilot draft a new article from a resolved case.

- **Series plan, episode list and coverage table:** [MB-230 Exam Prep](../../)
- **Lab kit (seed data and `kb-check`):** [`lab/`](../../lab/)
- **Official study guide:** https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-230

## What is here

| Path | What |
|---|---|
| `src/knowledge/template.html` | The content of the article template *Contoso troubleshooting*: Issue, Cause and Resolution, plus a safety line |
| `src/knowledge/brake-squeal-fix.txt` | The final line that replaces the reviewer note in the draft *Brake squeal in wet weather* |
| `src/knowledge/battery-pt-PT.md` | The Portuguese (Portugal) title, keywords, description and content for the translation of *Battery won't charge after a firmware update* |
| `src/knowledge/bulletins/` | Four fictional Contoso Bikes service bulletins for the SharePoint library |

## Goal

Make sure a representative finds the right article, in the right language, next to the case: from Dataverse and from SharePoint. Then turn a resolved case into a reviewed article, and know exactly which articles Copilot can use.

## Prerequisites

- Your Customer Service trial environment from [episode 2](../02-email-to-case-rules-resolution-roles-timeline/). Learn's prerequisites for knowledge management: System Administrator or System Customizer, and you must also be a Microsoft 365 tenant administrator.
- The lab data: run the [lab kit](../../lab/) (`seed --apply`, then `check` must say `Lab ready.`). It publishes 12 English articles and 3 Portuguese (Portugal) translations, and creates the draft and the open cases.
- Dataverse search turned on for the environment. Search filters and Copilot over the knowledge base both depend on it.
- A SharePoint site in the same Microsoft 365 organization, with a document library (for example *Service bulletins*). Upload the four files from `src/knowledge/bulletins/` a day before task 11, so Microsoft Search has time to index them.
- For Copilot knowledge creation (task 14, preview): the System Administrator role and knowledge management configured. In Europe, an admin must also allow data movement across regions for Copilot.
- For task 18: Python 3.9 or later and the Azure CLI, signed in with your account.

Security note from Learn: the security boundary for knowledge articles is the environment, not individual users, so you shape access with table privileges in security roles. Don't store secrets or regulated personal data in draft or internal articles.

## Tasks

All settings are in the **Copilot Service admin center** > **Support experience** > **Knowledge**. Its sections are record types, general settings, categories, filters, portals, templates, search providers, and two Copilot sections (tasks 14 and 17).

1. **General settings.** Look at the search results display count (it applies to the side pane and to standalone search), feedback (representatives rate articles) and the authoring language. Under the knowledge search experience, turn on *Suggest as you type* (it matches the phrase against article titles). Leave *Search mode all* off for now. Turn on recently viewed articles and show 5, and turn on knowledge preview from global search. Save.
2. **Record types.** Knowledge management is on by default for two record types: case and conversation. Each has its own side-pane settings. Select **Add** and look at the list of tables: a custom table can get knowledge search too, and Learn says this side-pane control can be configured only here. Cancel: the series' custom table comes in episode 10.
3. **Knowledge on a form.** Read the difference: in multisession apps such as the Copilot Service workspace, knowledge search is the app side pane, configured by record type. For single-session apps, or for automatic search on tabs that aren't the anchor tab, you add the knowledge search component to the form of a table enabled for knowledge. Never both on the same form: the embedded control then shows *Error loading the control*.
4. **Filters.** *Enable search filters* is on by default. Turn on *Allow representatives to personalize*. In the language filter's **…** menu, set **Visibility** to English and Portuguese, and set **Preselects** to English. Add a filter type for **Subject** (a lookup) with the four subjects Warranty, Repairs, E-bike electrical and Orders. Save.
5. **Search mode.** With Dataverse search on, *search mode any* (the default) returns articles with any of the keywords: *battery firmware* finds articles with either word. *Search mode all* returns only the articles with every keyword. Try both, then leave it as you prefer.
6. **Category and template.** Create the category **E-bikes** with the child category **Batteries and charging**. Create the article template **Contoso troubleshooting** in English and paste `src/knowledge/template.html` into its content.
7. **Review and publish a draft.** In the Copilot Service workspace, open **Knowledge articles** and the draft *Brake squeal in wet weather*. Replace the paragraph that starts with *Reviewer note:* with the line in `src/knowledge/brake-squeal-fix.txt`. Save, then **Publish** > **Publish now**. The command bar now offers **Create major version** and **Create minor version**.
8. **Translate.** Open *Battery won't charge after a firmware update* and select **Translate**. Choose Portuguese (Portugal) and a major version, then **Create**. The new article opens with the English content copied in. Paste the title, keywords, description and content from `src/knowledge/battery-pt-PT.md`. Save, then publish now. On the English article's **Summary** tab, **Related translations** lists the Portuguese version.
9. **Search on the case.** Open the case *Battery won't charge after firmware update* and select knowledge search (the book icon) in the side pane. The case title is already the search term. Type a few letters to see the suggest-as-you-type flyout, open the article inline and link it to the case. The filter shows English, preselected.
10. **Search in Portuguese.** Switch the language filter to Portuguese (Portugal) and search for *bateria*. The translation you published in task 8 is there, as its own article. Switch back to English.
11. **Add SharePoint as a search provider.** Under **External search providers**, select **Manage** > **New**. Name it *Contoso service bulletins*, with an owner and a short description. In the details, choose your organization and the search type **SharePoint**, pointing to your site. Save. Learn's note for custom roles: they need read, create, append and append to on the knowledge federated article tables to see these results.
12. **Search SharePoint from the case.** Back on the case, search for *firmware*. The results come in groups: the Dynamics 365 articles, then *Contoso service bulletins*, three of them, with **Show more**. Open one: it opens in SharePoint. Nothing was copied into Dataverse, because the search is federated.
13. **Look at the integrated provider.** Open the integrated search provider wizard and read its steps, then stop: it needs a public website that follows the sitemap protocol. The steps are provider information, then authentication and testing (the root URL, the sitemap URL from the site's robots.txt, and a language filter). After that come the article schema, by field mapping or JSON (it can't be changed later), and the refresh schedule with a lookback period. Learn's rules for the site: a lastmod tag in each URL entry, XML content types and static pages only. If provisioning fails, Learn's fix is to turn on the integrated search API trigger flow.
14. **Let Copilot propose knowledge.** Open **Knowledge creation** (preview). Under case-based knowledge creation, let representatives use Copilot to propose new knowledge from case information, during or after resolution. Keep *Propose a knowledge article* selected by default in the resolution step. The user experience data option records interactions with AI and feedback for usage reports. Save.
15. **Draft an article from a case.** Open the case *Rear hub clicks when pedalling*. Resolve it as *Problem solved* with a one-line resolution (the axle nuts were tightened and the freehub greased), keeping **Propose new knowledge article for this case** selected. In the dialog, choose the template *Contoso troubleshooting* and English, then **Generate draft**. Revise it with an instruction: *Add a safety note about the wheel nuts, and keep it short.* Learn allows up to five revisions. Then **Create proposal**.
16. **Find the proposal.** In **Knowledge articles**, the new article is in the *Proposed* state, in the template's structure, and the record shows it was created by Copilot. Nothing reaches customers or Copilot until a knowledge manager reviews it, edits it and publishes it.
17. **Look at the Customer Knowledge Management Agent.** Read its page and prerequisites, without turning it on. The agent creates and maintains articles from automation plans, and when first turned on it indexes the knowledge base for about fifteen minutes. It needs connection references, Power Automate flows and a Copilot Studio agent to publish. Learn's prerequisites also include pay-as-you-go billing, which can't be linked to a trial environment, so it stays off.
18. **Check the knowledge base.** Set `DATAVERSE_URL` and run `python3 mb230_lab.py kb-check` from the lab kit folder. It prints the state, language, word count and Copilot verdict of every latest-version article.

## Checks

- Search on the battery case returns the English article first, and the Portuguese (Portugal) translation appears under the Portuguese filter.
- The battery article's **Related translations** shows the Portuguese version, and both are *Published*.
- *Brake squeal in wet weather* is *Published* and has no reviewer note.
- A search for *firmware* on the case shows the group *Contoso service bulletins*, and its results open in SharePoint.
- The proposal from task 15 is in the *Proposed* state.
- `kb-check` marks the published English articles *ready*. The Portuguese ones say *language*: knowledge search finds them, but Learn's language table (checked 23 Dec 2026) doesn't list Portuguese (Portugal) for Copilot's *Ask a question*. The proposal says *not used* until someone publishes it.
- Quick check:
  - A representative publishes the English article. Is the Portuguese translation published too? No: a translation is a separate article with its own state, version and publish date.
  - Which record types have knowledge search on by default? Case and conversation.
  - Do SharePoint results get copied into Dataverse? No: external search providers federate the search. Integrated search providers ingest sitemap sites into Dataverse.

## What Copilot reads from your knowledge

From Learn's Copilot configuration page:

| Rule | What it means |
|---|---|
| Published articles, latest version only | Drafts, proposals and older versions aren't used |
| The Content column only | You can't change that: write the answer in the content |
| Articles in the user interface language | That language must be one Copilot supports |
| Dataverse search must be on | No search, no knowledge answers |

**Gotcha: English isn't Portuguese.** Learn lists the scenario: the interface is in one language, the articles exist only in English, and no response is generated. The fix is a published translation in a language Copilot supports. Today Learn's table has Portuguese (Brazil) but not Portuguese (Portugal), which is why the lab's Portuguese articles serve knowledge search only. When Copilot ignores a good article, check its state, its version and its language.

**AI suggestions today.** The smart assist suggestions of similar cases and knowledge articles are no longer supported since 2 June 2025. Learn recommends making Copilot available to representatives instead. So AI suggestions for knowledge now mean Copilot: it answers from published articles and suggests knowledge-based answers in chats (episode 5), and it drafts new articles from cases (task 15, preview).

## Exam lens

| Topic | Remember |
|---|---|
| Record types | Knowledge is on by default for case and conversation; add other tables on the record types page |
| Filters | Visibility and preselects per filter; representatives can personalize; filters work on option sets, multiselect option sets, lookups, two choices and dates, and custom fields join through the Quick Find view |
| Search mode | *Any* (default) or *all* decides how keywords combine; archived, discarded and expired articles are filtered out |
| Lifecycle | Draft, review, approved, published (now or on a date), expired; a published article is read-only; major version for real changes, minor for small ones; the article public number stays |
| Translation | A separate, linked article, major or minor, that you publish on its own |
| External sources | SharePoint (same organization), cross-organizational search, Microsoft Graph connector (connection ID); each shows three results with **Show more** |
| Integrated sources | Sitemap websites ingested into Dataverse on a schedule |
| Copilot | Answers from published articles; proposes new articles from cases, in preview |

## Microsoft Learn pages used

- [MB-230 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/mb-230)
- Set up knowledge: [knowledge management and embedded search](https://learn.microsoft.com/dynamics365/customer-service/administer/set-up-knowledge-management-embedded-knowledge-search) · [knowledge search in the productivity pane](https://learn.microsoft.com/dynamics365/customer-service/administer/configure-knowledge-search-control-productivity-pane) · [knowledge search control on forms](https://learn.microsoft.com/dynamics365/customer-service/administer/add-knowledge-base-search-control-forms) · [search filters](https://learn.microsoft.com/dynamics365/customer-service/administer/enable-knowledge-article-search-filters) · [work with knowledge articles](https://learn.microsoft.com/dynamics365/customer-service/administer/work-knowledge-articles) · [Dataverse search](https://learn.microsoft.com/power-platform/admin/configure-relevance-search-organization)
- Use knowledge: [filter articles](https://learn.microsoft.com/dynamics365/customer-service/use/filter-articles) · [create and manage articles](https://learn.microsoft.com/dynamics365/customer-service/use/customer-service-hub-user-guide-knowledge-article) · [article versions](https://learn.microsoft.com/dynamics365/customer-service/use/ka-versions) · [translate an article](https://learn.microsoft.com/dynamics365/customer-service/use/translate-ka) · [search articles](https://learn.microsoft.com/dynamics365/customer-service/use/search-knowledge-articles-csh)
- External sources: [search providers](https://learn.microsoft.com/dynamics365/customer-service/administer/set-up-search-providers) · [add an integrated search provider](https://learn.microsoft.com/dynamics365/customer-service/administer/add-search-provider)
- Copilot and AI: [let Copilot suggest knowledge from cases](https://learn.microsoft.com/dynamics365/customer-service/administer/enable-copilot-suggest-knowledge-from-cases) · [use Copilot to create knowledge from cases](https://learn.microsoft.com/dynamics365/customer-service/use/use-copilot-knowledge-from-cases) · [Customer Knowledge Management Agent](https://learn.microsoft.com/dynamics365/customer-service/administer/set-up-customer-knowledge-management-agent) · [Copilot help pane](https://learn.microsoft.com/dynamics365/contact-center/administer/copilot-enable-help-pane) · [deprecations](https://learn.microsoft.com/dynamics365/customer-service/implement/deprecations-customer-service) · [region availability and service limits](https://learn.microsoft.com/dynamics365/customer-service/administer/cs-region-availability-service-limits)

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
