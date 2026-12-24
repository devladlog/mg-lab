# Dataverse: Tables, Relationships, Forms, Logic

PL-900 Exam Prep, episode 3 of 11. This is the Dataverse half of skill area 2, *Manage the Microsoft Power Platform environment* (20–25%), and covers five skills:

- traditional databases versus Dataverse;
- tables, columns and relationships;
- forms and views;
- business logic, including Power Fx;
- using AI to create and edit tables.

The gotcha: one relationship has two names. It's many-to-one from the table with the lookup and one-to-many from the other table.

- **Series plan, episode list and coverage table:** [PL-900 Exam Prep](../../)
- **Previous episode:** [The business value of Power Platform](../02-business-value-power-platform/)

## Goal

Build the data layer of the Contoso Facilities help desk in a solution. It has three tables, a lookup and a many-to-many relationship, 51 imported rows, a main form, a quick create form, a public view, a business rule, a Power Fx formula column and a table drafted by Copilot. You should be able to answer the exam's Dataverse questions from what you built.

## Prerequisites

- An environment with Dataverse where you have the System Administrator or System Customizer role, and a publisher of your own.
- The fictional data in [`src/data`](src/data/):
  - `buildings.csv`: 5 buildings;
  - `technicians.csv`: 6 technicians;
  - `facility-requests.csv`: 40 requests, whose *Building* column holds building names that the lookup resolves.

## Decision tables

### What Dataverse adds to a database

| A traditional database | Dataverse |
|---|---|
| You design the schema and write the security and the API | Tables with metadata, relationships and logic built in |
| Security in custom code | Role, row and column security without code |
| An API layer for every app | Low-code apps, flows and agents on the same data |
| Your own table definitions | The Common Data Model's shared definitions |

### One relationship, two names

| Seen from | Name |
|---|---|
| The table with the lookup column (Facility request) | Many-to-one (N:1) |
| The related table (Building) | One-to-many (1:N) |
| Many on both sides (Technician and Building) | Many-to-many (N:N), with a hidden intersect table and no lookup column |

### Four places for business logic

| Option | Use it for |
|---|---|
| Business rule | No-code conditions and actions on a table, in every app that uses it |
| Power Fx | Formula columns, and Dataverse functions (preview) |
| Power Automate | Logic that crosses apps and services |
| Plug-ins | Code, for developers |

## Tasks

1. Create the solution **PL-900 Lab** with your publisher. Its prefix goes in front of every table and column you create.
2. **Building.** In the solution, choose **New > Table** and create **Building**: primary column *Name*, plus *Site* (text), *City* (text), *Floors* (whole number) and *Photo* (image). Learn's page is [create and edit tables](https://learn.microsoft.com/power-apps/maker/data-platform/create-edit-entities-portal).
3. **Technician.** Create **Technician** with these columns:
   - *Name* as the primary column;
   - *Speciality*, a choice: Electrical, Plumbing, HVAC, General;
   - *Mobile phone*, text in phone format;
   - *Active*, Yes/No with default Yes.
4. **Facility request.** If you followed another series of ours, add your existing table with **Add existing**; otherwise create it with a *Title* primary column and *Priority* (Low, Medium, High, Critical). Then add these columns:
   - *Category*, a choice: Electrical, Plumbing, HVAC, Cleaning, Other;
   - *Status*, a choice with default New: New, Assigned, In progress, Done;
   - *Contact phone*, phone format;
   - *Requested on*, date only;
   - *Estimated cost*, currency.
5. **The lookup.** On Facility request, add the column **Building** (lookup to Building). Open the relationships of both tables: the same relationship is listed as many-to-one on one side and one-to-many on the other. Learn's pages are [relationships](https://learn.microsoft.com/power-apps/maker/data-platform/create-edit-entity-relationships) and [lookup columns](https://learn.microsoft.com/power-apps/maker/data-platform/data-platform-entity-lookup).
6. **Many-to-many.** On Technician, choose **Relationships > New relationship > Many-to-many** to Building, and call it *Technician coverage*. The visual table designer doesn't create many-to-many relationships yet.
7. **Import.** In the tables area, choose **Import > Import data from Excel**, which also takes CSV files. Import the buildings, then the technicians, then the requests. The request file's building names resolve through the lookup. Learn's page is [import and export](https://learn.microsoft.com/power-apps/maker/data-platform/data-platform-import-export).
8. **Main form.** Add Building, Category, Priority, Status, Contact phone, Requested on and Estimated cost, then save and publish. Until you publish, apps show the previous form.
9. **Quick create form.** Create one with Title, Building, Category, Priority and Contact phone. Then turn on the table property **Leverage quick create form if available**.
10. **View.** Create the public view **Open high-priority requests**:
    - columns: title, building, category, priority, status, requested on, estimated cost;
    - filter: status isn't Done, and priority is High or Critical;
    - sort: requested on, oldest first.
11. **Business rule.** Create *Electrical needs a contact phone*:
    - condition: Category equals Electrical;
    - true: set Contact phone to business required;
    - false: set it back to not required;
    - scope: **Entity**.

    Validate, save and **activate**. Learn's page is [business rules](https://learn.microsoft.com/power-apps/maker/data-platform/data-platform-create-business-rule).
12. **Formula column.** Add **Days open**, data type *Formula*, with `DateDiff('Requested on', UTCToday(), TimeUnit.Days)`. Add it to the view, but don't sort by it. Learn's page is [formula columns](https://learn.microsoft.com/power-apps/maker/data-platform/formula-columns), and [low-code plug-ins](https://learn.microsoft.com/power-apps/maker/data-platform/low-code-plug-ins) covers Dataverse functions.
13. Open the **table hub** of Facility request: schema (columns, relationships, keys), data experiences (forms, views), customizations (business rules) and data.
14. **Copilot.**
    1. Choose **New table > Start with Copilot** and describe a preventive maintenance table: task name, how often it repeats, next due date, notes.
    2. Add Building as an existing table and ask Copilot to relate them, one building to many tasks.
    3. Ask it to add a column for the estimated hours.
    4. Review the names, data types and choice values before you save, then add the table to the solution.

    Some Copilot features depend on your region. Learn's pages are [create tables with Copilot](https://learn.microsoft.com/power-apps/maker/canvas-apps/ai-conversations-create-app) and [geographic availability](https://learn.microsoft.com/power-platform/admin/geographical-availability-copilot).

## Checks

- The solution holds Building, Technician, Facility request and the Copilot table.
- The imports report 5, 6 and 40 rows, and every request shows its building.
- The quick create form is published, and **Leverage quick create form if available** is on; episode 5 uses it in the model-driven app.
- The view lists open High and Critical requests, oldest first, with Days open filled in.
- With Category Electrical, Contact phone is required; with another category, it isn't.
- You can answer the three quick checks:
  - The lookup goes on the request, the many side.
  - Scope *Entity* makes a rule apply on the server.
  - A model-driven view can't sort on Days open, because the formula uses a time-bound function.

## Microsoft Learn pages used

All the pages linked in the tasks, plus:

- the [PL-900 study guide](https://learn.microsoft.com/credentials/certifications/resources/study-guides/pl-900);
- the training units [traditional databases and Dataverse](https://learn.microsoft.com/training/modules/describe-microsoft-dataverse/2-describe-differences-between-traditional-databases-microsoft-dataverse) and [business logic options](https://learn.microsoft.com/training/modules/describe-microsoft-dataverse/4-describe-options-business-logic-microsoft-dataverse).

Facts checked on 24 December 2026.

Not affiliated with or endorsed by Microsoft. The practice questions in this series are our own, not exam content. All lab data is fictional (Contoso).
