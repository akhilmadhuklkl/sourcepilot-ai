from sourcepilot_api.main import DEFAULT_WORKSPACE, workspace_from_header


def test_workspace_header_has_safe_local_default() -> None:
    assert workspace_from_header(None) == DEFAULT_WORKSPACE
    assert workspace_from_header("  team-alpha ") == "team-alpha"
