# Todoist plugin

Manage your Todoist tasks and projects from a compatible Agent Plugins host.
This package connects to the hosted Todoist MCP server at
<https://ai.todoist.net/mcp> using Streamable HTTP.

## Connect

For a publisher update, open the existing plugin
`plugin_asdk_app_6943b73823548191a9f9216c6790c453` in the submission portal and
use **Upload plugin to make changes**. The ZIP's package name is
`app-6943b73823548191a9f9216c6790c453`; the dashboard selects the update target.

After installing the plugin, connect Todoist and complete the browser-based
OAuth sign-in. Each user connects
their own Todoist account. No API token, OAuth client secret, local Node server,
or repository checkout is included or required by this package.

The service advertises Todoist as its authorization server and requests the
`data:read_write` scope. Read and write tools act on the connected account.

## Try it

- Show my Todoist tasks due today and overdue.
- Help me plan the next steps for a Todoist project.
- Summarize what I completed in Todoist last week.

The package bundles four skills under `skills/`: `plan-my-day`,
`productivity-review`, `templates`, and `filter-queries`. They are copied from
the hosted Todoist MCP server, which also serves them over MCP.

Tool descriptions, schemas, workflow guidance, and the interactive task-list
view are supplied by the hosted MCP server. The view requires a host with MCP
Apps support. The server can evolve independently of this plugin's version.

## Source

- Tools and MCP Apps: <https://github.com/Doist/todoist-mcp>
- Plugin package, hosting, and OAuth integration: <https://github.com/Doist/todoist-ai-integrations>
- Package format: <https://agent-plugins.org/schemas/1.0.0/plugin.schema.json>

The included Todoist icon is copied unchanged from the Todoist web application's
`src/05-common/images/app_icons/todoist_512.png`. Todoist branding belongs to
Doist; the accompanying MIT license does not grant trademark rights.
