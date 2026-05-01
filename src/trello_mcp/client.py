from typing import Any
import httpx

BASE = "https://api.trello.com/1"


class TrelloClient:
    def __init__(self, api_key: str, token: str) -> None:
        self._auth = {"key": api_key, "token": token}
        self._http = httpx.Client(base_url=BASE, timeout=30.0)

    def _request(self, method: str, path: str, **params: Any) -> Any:
        clean = {k: v for k, v in params.items() if v is not None}
        clean.update(self._auth)
        r = self._http.request(method, path, params=clean)
        if r.status_code >= 400:
            raise RuntimeError(f"Trello {method} {path} → {r.status_code}: {r.text}")
        if not r.content:
            return None
        return r.json()

    # --- Boards / lists ---
    def list_boards(self) -> list[dict]:
        return self._request("GET", "/members/me/boards", fields="id,name,url,closed")

    def list_lists(self, board_id: str) -> list[dict]:
        return self._request("GET", f"/boards/{board_id}/lists", fields="id,name,closed,pos")

    def list_cards_in_list(self, list_id: str) -> list[dict]:
        return self._request("GET", f"/lists/{list_id}/cards", fields="id,name,desc,url,due,idList,labels,idMembers,closed")

    def list_cards_on_board(self, board_id: str) -> list[dict]:
        return self._request("GET", f"/boards/{board_id}/cards", fields="id,name,desc,url,due,idList,labels,idMembers,closed")

    def get_card(self, card_id: str) -> dict:
        return self._request(
            "GET",
            f"/cards/{card_id}",
            fields="id,name,desc,url,due,idList,idBoard,labels,idMembers,closed",
            checklists="all",
        )

    # --- Card CRUD ---
    def create_card(
        self,
        list_id: str,
        name: str,
        desc: str | None = None,
        pos: str | None = None,
        due: str | None = None,
        label_ids: list[str] | None = None,
        member_ids: list[str] | None = None,
    ) -> dict:
        return self._request(
            "POST",
            "/cards",
            idList=list_id,
            name=name,
            desc=desc,
            pos=pos,
            due=due,
            idLabels=",".join(label_ids) if label_ids else None,
            idMembers=",".join(member_ids) if member_ids else None,
        )

    def update_card(
        self,
        card_id: str,
        name: str | None = None,
        desc: str | None = None,
        due: str | None = None,
        closed: bool | None = None,
        list_id: str | None = None,
        pos: str | None = None,
    ) -> dict:
        return self._request(
            "PUT",
            f"/cards/{card_id}",
            name=name,
            desc=desc,
            due=due,
            closed=closed,
            idList=list_id,
            pos=pos,
        )

    # --- Comments / checklists ---
    def add_comment(self, card_id: str, text: str) -> dict:
        return self._request("POST", f"/cards/{card_id}/actions/comments", text=text)

    def add_checklist(self, card_id: str, name: str) -> dict:
        return self._request("POST", f"/cards/{card_id}/checklists", name=name)

    def add_checklist_item(self, checklist_id: str, name: str) -> dict:
        return self._request("POST", f"/checklists/{checklist_id}/checkItems", name=name)

    def set_check_item(self, card_id: str, item_id: str, complete: bool) -> dict:
        return self._request(
            "PUT",
            f"/cards/{card_id}/checkItem/{item_id}",
            state="complete" if complete else "incomplete",
        )

    # --- Labels / members ---
    def list_labels(self, board_id: str) -> list[dict]:
        return self._request("GET", f"/boards/{board_id}/labels", fields="id,name,color")

    def add_label(self, card_id: str, label_id: str) -> dict:
        return self._request("POST", f"/cards/{card_id}/idLabels", value=label_id)

    def list_board_members(self, board_id: str) -> list[dict]:
        return self._request("GET", f"/boards/{board_id}/members", fields="id,fullName,username")

    def assign_member(self, card_id: str, member_id: str) -> dict:
        return self._request("POST", f"/cards/{card_id}/idMembers", value=member_id)
