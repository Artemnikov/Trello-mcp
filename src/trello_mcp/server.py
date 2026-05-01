import os
from pathlib import Path

from dotenv import load_dotenv
from fastmcp import FastMCP

from trello_mcp.client import TrelloClient

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

_API_KEY = os.environ.get("TRELLO_API_KEY")
_TOKEN = os.environ.get("TRELLO_TOKEN")
_DEFAULT_BOARD = os.environ.get("TRELLO_DEFAULT_BOARD") or None

if not _API_KEY or not _TOKEN:
    raise RuntimeError(
        "Missing TRELLO_API_KEY or TRELLO_TOKEN. Set them in .env "
        "(see .env.example) or pass via MCP server env config."
    )

trello = TrelloClient(api_key=_API_KEY, token=_TOKEN)
mcp = FastMCP("trello")


def _board(board_id: str | None) -> str:
    bid = board_id or _DEFAULT_BOARD
    if not bid:
        raise ValueError("board_id required (no TRELLO_DEFAULT_BOARD set)")
    return bid


# --- Read ---

@mcp.tool
def list_boards() -> list[dict]:
    """List Trello boards the authenticated user can access."""
    return trello.list_boards()


@mcp.tool
def list_lists(board_id: str | None = None) -> list[dict]:
    """List the lists (columns) on a board. Uses TRELLO_DEFAULT_BOARD if board_id omitted."""
    return trello.list_lists(_board(board_id))


@mcp.tool
def list_cards(list_id: str | None = None, board_id: str | None = None) -> list[dict]:
    """List cards. Pass list_id for one column, or board_id (or default board) for all cards on a board."""
    if list_id:
        return trello.list_cards_in_list(list_id)
    return trello.list_cards_on_board(_board(board_id))


@mcp.tool
def get_card(card_id: str) -> dict:
    """Get a single card with checklists, labels, and members."""
    return trello.get_card(card_id)


# --- Card CRUD ---

@mcp.tool
def create_card(
    list_id: str,
    name: str,
    desc: str | None = None,
    pos: str | None = None,
    due: str | None = None,
    label_ids: list[str] | None = None,
    member_ids: list[str] | None = None,
) -> dict:
    """Create a card in a list. pos: 'top'|'bottom'|number. due: ISO8601 datetime."""
    return trello.create_card(list_id, name, desc, pos, due, label_ids, member_ids)


@mcp.tool
def update_card(
    card_id: str,
    name: str | None = None,
    desc: str | None = None,
    due: str | None = None,
    closed: bool | None = None,
) -> dict:
    """Update a card's name, description, due date, or closed (archived) state."""
    return trello.update_card(card_id, name=name, desc=desc, due=due, closed=closed)


@mcp.tool
def move_card(card_id: str, list_id: str, pos: str | None = None) -> dict:
    """Move a card to a different list. pos: 'top'|'bottom'|number."""
    return trello.update_card(card_id, list_id=list_id, pos=pos)


@mcp.tool
def archive_card(card_id: str) -> dict:
    """Archive (close) a card. Trello has no hard delete via this server."""
    return trello.update_card(card_id, closed=True)


# --- Comments / checklists ---

@mcp.tool
def add_comment(card_id: str, text: str) -> dict:
    """Add a comment to a card."""
    return trello.add_comment(card_id, text)


@mcp.tool
def add_checklist(card_id: str, name: str, items: list[str] | None = None) -> dict:
    """Create a checklist on a card and optionally seed it with items."""
    checklist = trello.add_checklist(card_id, name)
    for item in items or []:
        trello.add_checklist_item(checklist["id"], item)
    return trello.get_card(card_id)


@mcp.tool
def add_checklist_item(checklist_id: str, name: str) -> dict:
    """Add an item to an existing checklist."""
    return trello.add_checklist_item(checklist_id, name)


@mcp.tool
def set_check_item(card_id: str, item_id: str, complete: bool) -> dict:
    """Mark a checklist item complete or incomplete."""
    return trello.set_check_item(card_id, item_id, complete)


# --- Labels / members ---

@mcp.tool
def list_labels(board_id: str | None = None) -> list[dict]:
    """List labels defined on a board."""
    return trello.list_labels(_board(board_id))


@mcp.tool
def add_label(card_id: str, label_id: str) -> dict:
    """Attach an existing label to a card."""
    return trello.add_label(card_id, label_id)


@mcp.tool
def list_board_members(board_id: str | None = None) -> list[dict]:
    """List members of a board."""
    return trello.list_board_members(_board(board_id))


@mcp.tool
def assign_member(card_id: str, member_id: str) -> dict:
    """Assign a board member to a card."""
    return trello.assign_member(card_id, member_id)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
