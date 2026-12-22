To answer the question "How many ongoing projects are there in each topic?", I need to analyze the relevant tables from the DDL:

1. **projects** - Contains project information including `project_topic` (foreign key to `project_topic.topic_id`) and `project_active` (to determine if the project is ongoing)
2. **project_topic** - Contains topic information with `topic_id` and `topic_name`

Key points:
- An "ongoing" project can be identified by `project_active = 1` in the `projects` table
- We need to count projects grouped by their topic
- We should join `projects` with `project_topic` to get the topic names
- We need to filter for active projects only

The query will:
- Join `projects` with `project_topic` on `project_topic = topic_id`
- Filter for active projects (`project_active = 1`)
- Group by topic name
- Count projects in each topic

```sql
SELECT
    pt.topic_name,
    COUNT(p.project_id) AS ongoing_projects_count
FROM
    projects p
JOIN
    project_topic pt ON p.project_topic = pt.topic_id
WHERE
    p.project_active = 1
GROUP BY
    pt.topic_name;
```
