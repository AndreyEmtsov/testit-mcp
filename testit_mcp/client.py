from __future__ import annotations

from typing import Any

import httpx


class TestITAPIError(Exception):
    """Error returned by Test IT API."""

    def __init__(self, status_code: int, detail: str) -> None:
        self.status_code = status_code
        self.detail = detail
        super().__init__(f"Test IT API error {status_code}: {detail}")


class TestITClient:
    """Thin read-only HTTP client for Test IT API v2."""

    def __init__(self, base_url: str, token: str) -> None:
        self._base_url = base_url.rstrip("/")
        self._client = httpx.Client(
            base_url=f"{self._base_url}/api/v2",
            headers={
                "Authorization": f"PrivateToken {token}",
                "Content-Type": "application/json",
            },
            timeout=httpx.Timeout(30.0),
        )

    # -- low-level helpers ------------------------------------------------

    def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        resp = self._client.get(path, params=params)
        self._check(resp)
        return resp.json()

    def _post_search(self, path: str, body: dict[str, Any] | None = None) -> Any:
        resp = self._client.post(path, json=body or {})
        self._check(resp)
        return resp.json()

    @staticmethod
    def _check(resp: httpx.Response) -> None:
        if resp.is_success:
            return
        try:
            detail = resp.json()
        except Exception:
            detail = resp.text
        raise TestITAPIError(resp.status_code, str(detail))

    # -- projects ---------------------------------------------------------

    def list_projects(self) -> list[dict[str, Any]]:
        return self._get("/projects")

    # -- sections ---------------------------------------------------------

    def list_sections(self, project_id: str) -> list[dict[str, Any]]:
        return self._get(f"/projects/{project_id}/sections")

    # -- work items (test cases) ------------------------------------------

    def search_work_items(
        self,
        project_ids: list[str] | None = None,
        name: str | None = None,
        global_ids: list[int] | None = None,
        section_ids: list[str] | None = None,
        priorities: list[str] | None = None,
        states: list[str] | None = None,
        entity_types: list[str] | None = None,
        tag_names: list[str] | None = None,
        is_automated: bool | None = None,
        skip: int = 0,
        take: int = 50,
    ) -> list[dict[str, Any]]:
        body: dict[str, Any] = {}
        filters: dict[str, Any] = {}
        if project_ids:
            filters["projectIds"] = project_ids
        if name:
            filters["name"] = name
        if global_ids:
            filters["globalIds"] = global_ids
        if section_ids:
            filters["sectionIds"] = section_ids
        if priorities:
            filters["priorities"] = priorities
        if states:
            filters["states"] = states
        if entity_types:
            filters["entityTypes"] = entity_types
        if tag_names:
            filters["tagNames"] = tag_names
        if is_automated is not None:
            filters["isAutomated"] = is_automated
        if filters:
            body["filter"] = filters
        body["skip"] = skip
        body["take"] = take
        return self._post_search("/workItems/search", body)

    def get_work_item(self, work_item_id: str) -> dict[str, Any]:
        return self._get(f"/workItems/{work_item_id}")

    def get_work_item_iterations(self, work_item_id: str) -> list[dict[str, Any]]:
        return self._get(f"/workItems/{work_item_id}/iterations")

    # -- test plans -------------------------------------------------------

    def list_test_plans(self, project_id: str) -> list[dict[str, Any]]:
        return self._get(f"/projects/{project_id}/testPlans")

    def get_test_plan(self, test_plan_id: str) -> dict[str, Any]:
        return self._get(f"/testPlans/{test_plan_id}")

    # -- test runs --------------------------------------------------------

    def search_test_runs(
        self,
        project_ids: list[str] | None = None,
        test_plan_ids: list[str] | None = None,
        name: str | None = None,
        skip: int = 0,
        take: int = 50,
    ) -> list[dict[str, Any]]:
        body: dict[str, Any] = {}
        filters: dict[str, Any] = {}
        if project_ids:
            filters["projectIds"] = project_ids
        if test_plan_ids:
            filters["testPlanIds"] = test_plan_ids
        if name:
            filters["name"] = name
        if filters:
            body["filter"] = filters
        body["skip"] = skip
        body["take"] = take
        return self._post_search("/testRuns/search", body)

    def get_test_run(self, test_run_id: str) -> dict[str, Any]:
        return self._get(f"/testRuns/{test_run_id}")

    # -- test results -----------------------------------------------------

    def get_test_run_results(self, test_run_id: str) -> list[dict[str, Any]]:
        return self._get(f"/testRuns/{test_run_id}/testPoints/results")

    def search_test_results(
        self,
        test_run_ids: list[str] | None = None,
        outcomes: list[str] | None = None,
        skip: int = 0,
        take: int = 50,
    ) -> list[dict[str, Any]]:
        body: dict[str, Any] = {}
        filters: dict[str, Any] = {}
        if test_run_ids:
            filters["testRunIds"] = test_run_ids
        if outcomes:
            filters["outcomes"] = outcomes
        if filters:
            body["filter"] = filters
        body["skip"] = skip
        body["take"] = take
        return self._post_search("/testResults/search", body)
