from __future__ import annotations

from typing import Annotated

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from pydantic import Field

from testit_mcp.client import TestITAPIError, TestITClient
from testit_mcp.config import TESTIT_PRIVATE_TOKEN, TESTIT_URL

mcp = FastMCP(
    "testit",
    mask_error_details=True,
    instructions="""Test IT TMS — read-only access to test case database.

Work items have a globalId (human-readable integer, e.g. 231) and an id (UUID).
When the user refers to a case by number (e.g. "case 231"), use the globalId filter.

Priorities: Lowest, Low, Medium, High, Highest.
States: NeedsWork, NotReady, Ready.
Entity types: TestCases, CheckLists, SharedSteps.

Keep responses concise — return key fields (globalId, name, priority, state, sectionName), not raw JSON dumps.""",
)

_client = TestITClient(TESTIT_URL, TESTIT_PRIVATE_TOKEN)


def _api_call(fn, *args, **kwargs):
    """Wrap API calls to convert TestITAPIError into ToolError."""
    try:
        return fn(*args, **kwargs)
    except TestITAPIError as exc:
        raise ToolError(f"Test IT API error {exc.status_code}: {exc.detail}") from exc


# -- Projects -------------------------------------------------------------


@mcp.tool(
    description="List all projects in Test IT",
    annotations={"readOnlyHint": True},
)
def list_projects() -> list[dict]:
    """Returns a list of all projects with their IDs and names."""
    return _api_call(_client.list_projects)


# -- Sections --------------------------------------------------------------


@mcp.tool(
    description="List sections (folders) in a project. Sections form a tree structure for organizing test cases.",
    annotations={"readOnlyHint": True},
)
def list_sections(
    project_id: Annotated[str, Field(description="Project ID")],
) -> list[dict]:
    """Returns all sections with their IDs, names, and parentId (null = root)."""
    return _api_call(_client.list_sections, project_id)


# -- Work Items (test cases) ----------------------------------------------


@mcp.tool(
    description="Search for test cases (work items) with filters: name, project, section, priority, state, tags, automation status",
    annotations={"readOnlyHint": True},
)
def search_work_items(
    project_ids: Annotated[
        list[str] | None,
        Field(description="Filter by project IDs"),
    ] = None,
    name: Annotated[
        str | None,
        Field(description="Filter by name (substring match)"),
    ] = None,
    global_ids: Annotated[
        list[int] | None,
        Field(description="Filter by human-readable IDs (e.g. [231, 232])"),
    ] = None,
    section_ids: Annotated[
        list[str] | None,
        Field(description="Filter by section IDs"),
    ] = None,
    priorities: Annotated[
        list[str] | None,
        Field(description="Filter by priority: Lowest, Low, Medium, High, Highest"),
    ] = None,
    states: Annotated[
        list[str] | None,
        Field(description="Filter by state: NeedsWork, NotReady, Ready"),
    ] = None,
    entity_types: Annotated[
        list[str] | None,
        Field(description="Filter by types: TestCases, CheckLists, SharedSteps"),
    ] = None,
    tag_names: Annotated[
        list[str] | None,
        Field(description="Filter by tag names"),
    ] = None,
    is_automated: Annotated[
        bool | None,
        Field(description="Filter by automation status"),
    ] = None,
    skip: Annotated[int, Field(description="Number of items to skip", ge=0)] = 0,
    take: Annotated[int, Field(description="Number of items to return", ge=1, le=100)] = 50,
) -> list[dict]:
    """Search test cases with optional filters. Returns list of work items."""
    return _api_call(
        _client.search_work_items,
        project_ids=project_ids,
        name=name,
        global_ids=global_ids,
        section_ids=section_ids,
        priorities=priorities,
        states=states,
        entity_types=entity_types,
        tag_names=tag_names,
        is_automated=is_automated,
        skip=skip,
        take=take,
    )


@mcp.tool(
    description="Get full details of a test case (work item) by ID",
    annotations={"readOnlyHint": True},
)
def get_work_item(
    work_item_id: Annotated[str, Field(description="Work item (test case) ID")],
) -> dict:
    """Returns complete test case info: name, description, preconditions, steps, etc."""
    return _api_call(_client.get_work_item, work_item_id)


@mcp.tool(
    description="Get iterations (test steps) for a test case",
    annotations={"readOnlyHint": True},
)
def get_work_item_iterations(
    work_item_id: Annotated[str, Field(description="Work item (test case) ID")],
) -> list[dict]:
    """Returns the list of iterations with detailed test steps for a test case."""
    return _api_call(_client.get_work_item_iterations, work_item_id)


# -- Test Plans ------------------------------------------------------------


@mcp.tool(
    description="List test plans for a project",
    annotations={"readOnlyHint": True},
)
def list_test_plans(
    project_id: Annotated[str, Field(description="Project ID")],
) -> list[dict]:
    """Returns all test plans in the given project."""
    return _api_call(_client.list_test_plans, project_id)


@mcp.tool(
    description="Get details of a test plan by ID",
    annotations={"readOnlyHint": True},
)
def get_test_plan(
    test_plan_id: Annotated[str, Field(description="Test plan ID")],
) -> dict:
    """Returns test plan details: name, status, test suites, configuration."""
    return _api_call(_client.get_test_plan, test_plan_id)


# -- Test Runs -------------------------------------------------------------


@mcp.tool(
    description="Search test runs by project, test plan, or name",
    annotations={"readOnlyHint": True},
)
def search_test_runs(
    project_ids: Annotated[
        list[str] | None,
        Field(description="Filter by project IDs"),
    ] = None,
    test_plan_ids: Annotated[
        list[str] | None,
        Field(description="Filter by test plan IDs"),
    ] = None,
    name: Annotated[
        str | None,
        Field(description="Filter by name (substring match)"),
    ] = None,
    skip: Annotated[int, Field(description="Number of items to skip", ge=0)] = 0,
    take: Annotated[int, Field(description="Number of items to return", ge=1, le=100)] = 50,
) -> list[dict]:
    """Search test runs with optional filters."""
    return _api_call(
        _client.search_test_runs,
        project_ids=project_ids,
        test_plan_ids=test_plan_ids,
        name=name,
        skip=skip,
        take=take,
    )


@mcp.tool(
    description="Get details of a test run by ID",
    annotations={"readOnlyHint": True},
)
def get_test_run(
    test_run_id: Annotated[str, Field(description="Test run ID")],
) -> dict:
    """Returns test run details: name, status, statistics, configuration."""
    return _api_call(_client.get_test_run, test_run_id)


# -- Test Results ----------------------------------------------------------


@mcp.tool(
    description="Get test results grouped by test points for a test run",
    annotations={"readOnlyHint": True},
)
def get_test_results(
    test_run_id: Annotated[str, Field(description="Test run ID")],
) -> list[dict]:
    """Returns results for all test points in the given test run."""
    return _api_call(_client.get_test_run_results, test_run_id)


@mcp.tool(
    description="Search test results by test run IDs or outcomes",
    annotations={"readOnlyHint": True},
)
def search_test_results(
    test_run_ids: Annotated[
        list[str] | None,
        Field(description="Filter by test run IDs"),
    ] = None,
    outcomes: Annotated[
        list[str] | None,
        Field(description="Filter by outcome: Passed, Failed, Blocked, Skipped"),
    ] = None,
    skip: Annotated[int, Field(description="Number of items to skip", ge=0)] = 0,
    take: Annotated[int, Field(description="Number of items to return", ge=1, le=100)] = 50,
) -> list[dict]:
    """Search test results with optional filters."""
    return _api_call(
        _client.search_test_results,
        test_run_ids=test_run_ids,
        outcomes=outcomes,
        skip=skip,
        take=take,
    )
