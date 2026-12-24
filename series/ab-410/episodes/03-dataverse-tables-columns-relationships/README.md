# Dataverse Tables, Columns and Relationships

AB-410 Exam Prep, episode 3. The first five skills of *Build data models*:

- create and edit tables in the data workspace;
- create and modify standard tables;
- configure table properties;
- create and modify columns;
- configure table relationships.

The episode builds the supplier onboarding model of Contoso Facilities Group. The gotcha: a parental relationship deletes the children with the parent, and nobody is asked a second question.

- **Series plan and episode list:** [AB-410 Exam Prep](../../)
- **Lab script:** [AB-410 lab](../../lab/)
- **Previous episode:** [Design solutions with AI tools](../02-design-solutions-ai-tools/)

## Goal

Build four custom tables, a change to the standard Contact table, a global choice, an autonumber, an alternate key, a parental, a restrict-delete and a many-to-many relationship. Load the fictional data, and see a cascade delete and a restricted delete side by side.

## Prerequisites

- A Dataverse environment where you have the System Administrator role, and the empty solution **AB410 Lab** with your publisher (episode 1).
- Python 3.10 or later and the Azure CLI for the [lab script](../../lab/). Set `LAB_PREFIX` to your publisher prefix.

## Decision tables

### What the data workspace can't do

| Limit | Use instead |
|---|---|
| Rich text, customer, autonumber and formula columns | The table designer |
| Many-to-many relationships | The table's relationships area |
| A relationship between two existing tables | The relationships area |
| Existing table to new table | One-to-many only (new to new works both ways) |

### Decided once, at creation

| Fixed after save | Can change any time |
|---|---|
| Schema name and logical names, publisher prefix included | Display name, plural name, description |
| Record ownership (user or team, or organization) and table type | Image, colour, attachments, auditing, change tracking, quick create, search |
| The primary column's display name and description | A text column can still become an autonumber |
| A column's data type | |

### Relationship behaviour

| Behaviour | Use it when | In this lab |
|---|---|---|
| Parental (cascade all) | The children mean nothing without the parent | Supplier document → Supplier application |
| Referential, restrict delete | People and reference data that others point to | Supplier application → Contact |
| Referential, remove link | Children should survive with an empty lookup | — |
| Many-to-many | Many on both sides, no data about the link | Supplier application ↔ Supplier category |

Business required is enforced by the apps, not the API: a row saved through the web services only needs the system required columns.

## Tasks

### The data workspace

1. In **AB410 Lab**, create a table from blank. This opens the data workspace. Set it up as follows:
   - name it **Supplier application**, with a description that says what a row is;
   - rename the primary column to **Company name** *before the first save*;
   - keep ownership as **user or team**.
   
   Learn's pages are [create and edit tables](https://learn.microsoft.com/power-apps/maker/data-platform/create-edit-entities-portal) and [table types](https://learn.microsoft.com/power-apps/maker/data-platform/types-of-entities).
2. Add these columns on the card:

   | Column | Type |
   |---|---|
   | Country | Text |
   | Description | Multiple lines of text, plain |
   | Estimated annual spend | Currency |
   | Stage | Choice: Submitted (default), Document check, Risk review, Approved, Rejected |
   | Submitted on | Date only |
   | Registration number | Text |
   | Bank account number | Text |

   Learn's page is [columns](https://learn.microsoft.com/power-apps/maker/data-platform/create-edit-field-portal).
3. Create the table **Supplier document** with these columns:
   - *Document name* as the primary column;
   - *Document type*, a choice with exactly these labels: Certificate of insurance, Tax certificate, Bank letter, ISO certificate, Signed NDA;
   - *Expiry date*, date only;
   - *Received*, Yes/No.
4. **Two relationships.**
   1. Drag from Supplier application onto Supplier document and choose one-to-many. The lookup goes on the document, the many side.
   2. Add the existing **Contact** table to the canvas.
   3. Drag from Contact onto Supplier application, again one-to-many.
5. **Rows.** In **View data**, add the application *Northwind Laundry Central* (Portugal, 12,000, Submitted) and two documents for it, an insurance certificate and a tax certificate. Save and exit.

### Standard table and properties

6. **Contact.** Add the existing Contact table to the solution **without** all objects or table metadata.
   1. Add the column **Met at event** (text). Its logical name carries your prefix.
   2. Use **Update forms and views** to place it on the *Contact* main form and the *Active Contacts* view in one step.
7. **Properties.** In Supplier application's properties, turn on attachments and auditing and pick a colour. Read which properties are fixed: the schema name, the ownership and the type.
8. **Organization-owned tables.** With the classic *Set advanced properties* panel, create:
   - **Supplier policy**, with *Policy name* and *Policy text*;
   - **Supplier category**, with *Category name*.

   Both are **organization** owned.

### Columns

9. **A global choice.**
   1. On Supplier application, add **Risk level**, synced to a new global choice **Contoso risk level**: Low, Medium, High.
   2. On Supplier policy, add **Applies to risk level**, synced to the same global choice.
10. **Autonumber.** Add **Application number**: string-prefixed, prefix `SA`, seed 1000. The seed doesn't travel with the solution, and numbers can have gaps. Learn's page is [autonumber columns](https://learn.microsoft.com/power-apps/maker/data-platform/autonumber-fields).
11. **Requirement levels and a key.**
    1. Set Stage and Contact to **business required**.
    2. Add an **alternate key** on Registration number. It shows *pending* until the index is built, then *active*. Learn's page is [alternate keys](https://learn.microsoft.com/power-apps/maker/data-platform/define-alternate-keys-portal).

### Relationships

12. **Behaviours.**
    - On Supplier document, set the many-to-one to Supplier application to **parental**.
    - On Supplier application, set the many-to-one to Contact to **referential, restrict delete**.

    Learn's pages are [relationships](https://learn.microsoft.com/power-apps/maker/data-platform/create-edit-entity-relationships) and [lookups](https://learn.microsoft.com/power-apps/maker/data-platform/data-platform-entity-lookup).
13. **Many-to-many.** In Supplier application's relationships, choose **New relationship > Many-to-many** with Supplier category, keeping the proposed names. There's no lookup column afterwards.
14. **Seed.** From the series [lab folder](../../lab/), run `python src/scripts/ab410_lab.py seed`, then check it with `python src/scripts/ab410_lab.py check --episode 3`. Every seeded application gets its SA number from the autonumber.
15. **The gotcha.** Delete *Northwind Laundry Central*: its two documents are gone too. Then try to delete a contact who has applications: Dataverse refuses.

## Checks

- AB410 Lab holds the four custom tables, Contact with only *Met at event*, and the global choice Contoso risk level.
- `check --episode 3` reports the four tables with rows: 60 applications, 150 documents, 12 policies and 8 categories after the seed.
- The alternate key is active, and seeded applications have SA numbers.
- The cascade delete and the restricted delete behave as in task 15.
- You can say how **Update forms and views** puts a new column on a standard table's form and view in one step ([update forms and views](https://learn.microsoft.com/power-apps/maker/data-platform/update-forms-and-views)).

## Microsoft Learn pages used

All the pages linked in the tasks. Facts checked on 24 December 2026.

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
