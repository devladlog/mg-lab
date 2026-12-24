# Episode 3: the inputs and expressions

Fictional Contoso lab data. Action names in expressions use underscores for spaces, so name each action before another step refers to it.

## The low stock digest (in *ASPA02 Weekday stock check*)

```text
Shape low stock (Select)
  From:  body('Filter_low_stock')
  Map:   SKU = item()?['SKU']        Item = item()?['Item']
         Site = item()?['Site']      On hand = item()?['OnHand']
         Reorder level = item()?['ReorderLevel']
Low stock table (Create HTML table)
  From:  body('Shape_low_stock')     Columns: Automatic
Email low stock digest (Send an email (V2))
  To:         you
  Subject:    ASPA low stock: @{outputs('Low_stock_count')} items below reorder level
  Body:       @{body('Low_stock_table')}
  Importance: High (under Show all)
```

## The submitted requests digest (*ASPA03 Submitted requests digest*)

```text
Recurrence      Repeat every 1 day; time zone Lisbon; start tomorrow 08:00:00; at these hours 8; at these minutes 0
Submitted requests (Dataverse, List rows)
  Table:          Purchase requests
  Select columns: cpr_requestnumber,cpr_title,createdon
  Filter rows:    cpr_status eq 726060001        (use your own choice value for Submitted)
Shape requests (Select)
  From:  body('Submitted_requests')?['value']
  Map:   Request = item()?['cpr_requestnumber']
         Title = item()?['cpr_title']
         Created on = formatDateTime(item()?['createdon'], 'dd MMM yyyy')
Requests table (Create HTML table)
  From:  body('Shape_requests')     Columns: Automatic
Email submitted requests (Send an email (V2))
  Subject: ASPA submitted requests: @{length(body('Shape_requests'))}
  Body:    @{body('Requests_table')}
```

Column names in *Filter rows* are the logical names, in lower case.

## Expressions worth knowing for notifications

```text
// A date people can read, in a subject or a body
formatDateTime(utcNow(), 'dd MMM yyyy')

// A prefix from a choice column, then the title
concat('[', triggerOutputs()?['body/Site/Value'], '] ', triggerOutputs()?['body/Title'])

// A safe default when a value can be empty
coalesce(triggerOutputs()?['body/Quantity'], 0)

// Text and an action's output together (in a field, not in fx)
ASPA low stock: @{outputs('Low_stock_count')} items below reorder level
```
