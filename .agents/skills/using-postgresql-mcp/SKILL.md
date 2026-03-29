---
name: using-postgresql-mcp
description: "Query PostgreSQL database via MCP. Use when the user asks about counts, records, schema, or data. Tools: execute_query, list_tables, list_columns, list_schemas, get_schema, list_objects, get_object_details, explain_query, check_health. Prompts: generate_sql, explain_schema."
---

# Using PostgreSQL MCP

## When to Use

Apply this skill when the user asks about database data:

- Counts or totals: "How many X?", "Count Y"
- Listing records: "List records", "Show data from table X"
- Schema discovery: "What schemas exist?", "What tables exist?", "What columns does X have?"
- Performance: "Explain this query", "Why is this slow?"
- Natural language: "How many records in X?" → use `generate_sql` prompt
- Explicit mentions: "database", "query", "select", table names

## Prerequisites

- PostgreSQL MCP server must be configured in Cursor (Tools & MCP) and pointed at the project's database.
- MCP server path: typically `postgresql-mcp` (or project-specific path).

---

**Terminal:** Use syntax for user's OS per `.agents/rules/terminal-platform-aware.mdc`.

## Tools

### execute_query

Execute a SQL query against the PostgreSQL database.

- **query:** SQL statement. Use `%s` placeholders for parameters. Never interpolate user input.
- **params:** List of values matching each `%s` (or `null` if no parameters).
- **limit:** Max rows to return (default 100).

**Response:** JSON with `success`, `columns`, `rows`, `row_count`. On DML (INSERT/UPDATE/DELETE): `columns` and `rows` empty, `row_count` is affected rows. On error: `success: false`, `error`.

---

### list_tables

List tables in a schema.

- **schema:** Schema name (default `public`).

**Response:** JSON with `success`, `tables` (array of `{schema, table_name, table_type, table_comment, row_count}`). `row_count` is approximate (from pg_class).

---

### list_columns

List columns for a table.

- **schema:** Schema name.
- **table:** Table name.

**Response:** JSON with `success`, `columns` (array of `{column_name, data_type, is_nullable, column_default, column_comment}`).

---

### list_schemas

List all schemas in the database (excludes pg_catalog, information_schema).

- **Parameters:** None.

**Response:** JSON with `success`, `schemas` (array of `{schema_name}`).

**When to use:** "What schemas exist?", "List all schemas"

---

### get_schema

Get schema metadata. If `table` is omitted, returns all tables in schema.

- **schema:** Schema name (default `public`).
- **table:** Optional table name. If omitted, returns tables; if provided, returns columns for that table.

**Response:** Same as `list_tables` or `list_columns` depending on parameters.

---

### list_objects

List database objects in a schema: tables, views, sequences, materialized_views.

- **schema:** Schema name (default `public`).

**Response:** JSON with `success`, `objects` (array of `{schema, table_name, table_type, ...}`).

**When to use:** "What objects exist?" "List views vs tables."

---

### get_object_details

Get full object details: columns, constraints (PK, FK, unique), and indexes.

- **schema:** Schema name.
- **table:** Table name.

**Response:** JSON with `success`, columns, constraints, indexes.

**When to use:** "What constraints does X have?" "Show indexes on table Y."

---

### check_health

Check database connectivity and return pool statistics.

- **Parameters:** None.

**Response:** JSON with connection status, server version, pool stats, and `environment` (development/staging/production).

**When to use:** Debugging connection issues, verifying MCP is working.

---

### explain_query

Run EXPLAIN (FORMAT JSON) on a query. Use for performance analysis.

- **query:** SQL statement (same rules as execute_query).
- **params:** Parameter values (or `null`).
- **analyze:** If true, run EXPLAIN ANALYZE (executes the query).

**Response:** JSON with `success`, `plan` (query plan). On error: `success: false`, `error`.

---

## Resources

| URI                                   | Purpose                |
| ------------------------------------- | ---------------------- |
| `postgres://default/schemas`          | List all schemas       |
| `postgres://default/{schema}/tables`  | List tables in schema  |
| `postgres://default/{schema}/{table}` | Get table columns      |
| `postgres://default/health`           | Database health status |

Use MCP `read_resource` when the client supports resources.

---

## Configuration

Set in `.cursor/mcp.json` under the PostgreSQL MCP server's `env` block:

| Env var                | Default         | Purpose                                                                                                                                                               |
| ---------------------- | --------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `PG_READ_ONLY`         | `true`          | When true, connections use read-only mode. INSERT/UPDATE/DELETE/CREATE will fail with "cannot execute X in a read-only transaction". Set to `false` for write access. |
| `PG_AUDIT_ENABLED`     | `false`         | When true, logs tool calls to `mcp_audit_log` (or `PG_AUDIT_TABLE`).                                                                                                    |
| `PG_AUDIT_TABLE`       | `mcp_audit_log` | Table name for audit logs when `PG_AUDIT_ENABLED` is true.                                                                                                             |
| `PG_STATEMENT_TIMEOUT` | `30000`         | Query timeout in ms. 0 = no limit.                                                                                                                                    |
| `PG_SSLMODE`           | `prefer`        | SSL mode: disable, allow, prefer, require, verify-ca, verify-full.                                                                                                    |
| `PG_LOG_FORMAT`        | `text`          | Log format: text or json.                                                                                                                                             |
| `PG_LOG_LEVEL`         | `WARNING`       | Log level: DEBUG, INFO, WARNING, ERROR.                                                                                                                               |
| `PG_ENV`               | `development`   | Environment: development, staging, or production. When production, AI applies extra caution.                                                                         |
| `DATABASE_URI`         | —               | Alternative to PG\_\* vars; single connection string.                                                                                                                |

---

## Prompts

| Name             | Title          | Parameters             | Purpose                                     |
| ---------------- | -------------- | ---------------------- | ------------------------------------------- |
| `explain_schema` | Explain Schema | `table_name`, `schema` | Explain a table's schema to the user        |
| `generate_sql`   | Generate SQL   | `nl_query`, `schema`   | Generate SQL from natural language question  |

Use `generate_sql` when the user asks a data question in plain English.

---

## Project Customization

Override this skill in your project's `.agents/skills/using-postgresql-mcp/SKILL.md` to add:

- **Project-specific tables** — Document main tables and their purposes
- **Soft delete convention** — If your project uses `is_deleted`/`deleted_at`, add filter rules
- **Example queries** — Common queries for your schema

---

## Security

- Always use `%s` placeholders; pass values in `params`. Never interpolate user input into SQL.
- For INSERT/UPDATE/DELETE, confirm intent before executing.

---

## Production Safety

When using PostgreSQL MCP, call `check_health` at the start of DB work. If the response includes `environment: "production"`, you MUST:

- **Confirm destructive actions** (INSERT, UPDATE, DELETE, DROP) with the user before executing.
- **Prefer SELECT and EXPLAIN** over writes when exploring data.
- **Avoid bulk operations** without explicit user confirmation.
- **Double-check WHERE clauses and parameter values** before executing writes.
