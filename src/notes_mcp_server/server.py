import sqlite3
import sys
from pathlib import Path
from mcp.server.mcpserver import MCPServer


def get_db_path() -> Path:
    """Use the project folder in a source checkout, otherwise the home folder."""
    project_root = Path(__file__).resolve().parents[2]
    if (project_root / "pyproject.toml").is_file():
        return project_root / "notes.db"
    data_dir = Path.home() / ".notes-mcp-server"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir / "notes.db"


DB_PATH = get_db_path()

mcp = MCPServer("local-notes-manager")


def init_db() -> None:
    """Create the notes table if it doesn't exist yet."""
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                category TEXT DEFAULT 'general'
            )
            """
        )


init_db()


# --- TOOLS (Verbs: Actions that change or query data) ---

@mcp.tool()
def add_note(title: str, content: str, category: str = "general") -> str:
    """Save a new note to the local SQLite database."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "INSERT INTO notes (title, content, category) VALUES (?, ?, ?)",
            (title, content, category),
        )
        note_id = cursor.lastrowid
    print(f"[DEBUG] Saved note #{note_id}: {title}", file=sys.stderr)
    return f"Saved note #{note_id} ('{title}') under '{category}'."


@mcp.tool()
def search_notes(keyword: str) -> str:
    """Search notes by title, content, or category."""
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            """
            SELECT id, title, content, category FROM notes
            WHERE title LIKE ? OR content LIKE ? OR category LIKE ?
            """,
            (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%"),
        ).fetchall()

    if not rows:
        return f"No notes found matching '{keyword}'."

    return "\n".join(
        f"[#{r[0]}] ({r[3]}) {r[1]}: {r[2]}" for r in rows
    )


@mcp.tool()
def delete_note(note_id: int) -> str:
    """Delete a note by its numeric ID."""
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
        if cursor.rowcount == 0:
            return f"Note #{note_id} not found."
    return f"Deleted note #{note_id}."


# --- RESOURCES (Nouns: Read-only context the AI can pull) ---

@mcp.resource("notes://all")
def list_all_notes() -> str:
    """Read all saved notes at once."""
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT id, title, content, category FROM notes ORDER BY id DESC"
        ).fetchall()

    if not rows:
        return "No notes saved yet."

    return "\n".join(
        f"- [#{r[0]}] **{r[1]}** ({r[3]}): {r[2]}" for r in rows
    )


# --- PROMPTS (Templates: Reusable workflows) ---

@mcp.prompt()
def summarize_category(category: str) -> str:
    """Ask the AI to summarize all notes in a specific category."""
    return (
        f"Use the `search_notes` tool with keyword '{category}' to fetch all relevant notes, "
        "then write a concise 3-bullet summary highlighting any next actions."
    )


def main() -> None:
    """Run the server over stdio."""
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
