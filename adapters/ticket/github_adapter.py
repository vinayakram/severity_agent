import requests
from typing import Any, Dict


class GitHubTicketAdapter:
    def __init__(self, token: str, repo: str) -> None:
        self.token = token
        self.repo = repo
        self.url = f"https://api.github.com/repos/{repo}/issues"

    def create_ticket(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Accept": "application/vnd.github+json",
        }

        data = {
            "title": payload["title"],
            "body": payload["body"],
            "labels": payload.get("labels", []),
        }

        response = requests.post(self.url, json=data, headers=headers, timeout=30)

        if response.status_code not in (200, 201):
            raise RuntimeError(f"GitHub API error {response.status_code}: {response.text}")

        return response.json()