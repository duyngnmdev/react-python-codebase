---
description: "Query PostgreSQL database via MCP. Use for counts, lists, schema discovery, EXPLAIN, or natural-language SQL generation."
---

Read and follow the using-postgresql-mcp skill.

- **Data questions:** Use `execute_query` with parameterized SQL (`%s` placeholders). Filter by project-specific soft-delete columns (e.g. `is_deleted = false`) if applicable.
- **Schema unknown:** Use `list_schemas`, `list_tables`, `list_columns`, or `get_schema` to discover structure.
- **Objects / constraints:** Use `list_objects` (tables, views, sequences) or `get_object_details` (columns, constraints, indexes). Use `check_health` to verify connectivity.
- **Performance analysis:** Use `explain_query` to run EXPLAIN on a query.
- **Natural language:** Use the `generate_sql` prompt when the user asks in plain English (e.g. "How many records in X?").
