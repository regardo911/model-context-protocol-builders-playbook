---
name: weekly-report
description: Write the weekly signup report. Use when someone asks for signup numbers.
---

1. Call `query_database` with this query. `weeks_ago` 0 is the last 7 days.

       SELECT (current_date - created_at::date) / 7 AS weeks_ago, count(*) AS signups
       FROM customers
       WHERE created_at::date > current_date - 14
       GROUP BY weeks_ago ORDER BY weeks_ago

2. Write three sentences: the number, the change from the week before, one action.
