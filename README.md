# Notes MCP Server

A small, local-first [Model Context Protocol](https://modelcontextprotocol.io) (MCP) server that lets AI assistants such as Claude save, search and delete your notes. Notes are stored in a SQLite file on your own machine.

It also works as a compact example of the three MCP building blocks: **tools**, **resources** and **prompts**.

## Features

- Add, search and delete notes from an MCP client
- Organise notes by category
- Read every note at once through an MCP resource
- Summarise a category with a reusable prompt
- No database setup: the SQLite file is created on first run
- Runs over stdio, with no network port to open

## How it works

```text
MCP client (Claude Desktop, Claude Code, ...)
        |  stdio
        v
notes-mcp-server  (MCPServer "local-notes-manager")
        |  sqlite3
        v
    notes.db
```

The client starts `notes-mcp-server` as a subprocess and talks to it over stdin/stdout. Debug messages go to stderr so they don't interfere with the protocol.

## Requirements

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)
- Node.js, only if you want to use the MCP Inspector

## Installation

```bash
git clone https://github.com/Tooba26/notes-mcp-server.git
cd notes-mcp-server
uv sync
```

## Connect a client

Replace `/absolute/path/to/notes-mcp-server` with the location of your clone.

### Claude Code

```bash
claude mcp add local-notes -- uv --directory /absolute/path/to/notes-mcp-server run notes-mcp-server
```

### Claude Desktop

Open **Settings > Developer > Edit Config** and add this to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "local-notes": {
      "command": "uv",
      "args": [
        "--directory",
        "/absolute/path/to/notes-mcp-server",
        "run",
        "notes-mcp-server"
      ]
    }
  }
}
```

On Windows, use forward slashes or escaped backslashes in the path, for example `"D:/notes-mcp-server"`. Restart Claude Desktop after saving.

### Other clients

Use any client that supports stdio servers, with this command:

```bash
uv --directory /absolute/path/to/notes-mcp-server run notes-mcp-server
```

`uv run server.py` from the project folder starts the same server.

Run directly in a terminal, the server waits silently for a client. That is expected; press `Ctrl+C` to stop it.

## API

### Tools

| Tool | Parameters | Description |
| --- | --- | --- |
| `add_note` | `title` (str), `content` (str), `category` (str, default `"general"`) | Saves a note and returns its ID |
| `search_notes` | `keyword` (str) | Finds notes whose title, content or category contains the keyword |
| `delete_note` | `note_id` (int) | Permanently deletes a note by ID |

### Resource

| URI | Description |
| --- | --- |
| `notes://all` | All saved notes, newest first |

### Prompt

| Prompt | Parameters | Description |
| --- | --- | --- |
| `summarize_category` | `category` (str) | Asks the assistant to fetch matching notes and write a three-bullet summary with next actions |

## Example

Ask your assistant:

> Save a note titled "Standup" in the work category: Demo the API on Friday.

```text
Saved note #1 ('Standup') under 'work'.
```

> Search my notes for "api".

```text
[#1] (work) Standup: Demo the API on Friday
```

> Delete note 1.

```text
Deleted note #1.
```

## Data storage

When you run from a clone, notes live in `notes.db` in the project folder. If the package is installed elsewhere (for example with `uv tool install`), they live in `~/.notes-mcp-server/notes.db`. There is a single table:

| Column | Type | Notes |
| --- | --- | --- |
| `id` | INTEGER | Primary key, auto-incremented |
| `title` | TEXT | Required |
| `content` | TEXT | Required |
| `category` | TEXT | Defaults to `general` |

- **Back up:** copy `notes.db` while the server is stopped.
- **Reset:** stop the server and delete `notes.db`. This permanently removes every note.
- **Privacy:** the file is unencrypted and ignored by Git. The server makes no network requests, but any notes returned to your AI client are handled by that client and its model provider.

## Development

Test the server interactively with the MCP Inspector:

```bash
uv run mcp dev server.py
```

### Project structure

```text
notes-mcp-server/
├── server.py                  # Shortcut for running from a clone
├── src/notes_mcp_server/
│   ├── __init__.py
│   └── server.py              # The MCP server
├── pyproject.toml             # Project metadata and dependencies
├── uv.lock                    # Locked dependency versions
└── .python-version            # Python version used by uv
```

## Limitations

- Notes can't be edited in place; delete and re-add them instead.
- Search is a simple substring match, and `%` and `_` act as wildcards.
- `summarize_category` uses keyword search, so it can include notes from other categories that mention the keyword.
