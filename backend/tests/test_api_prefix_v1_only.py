from app.main import app


def test_only_api_v1_paths_exist() -> None:
    paths: set[str] = set()
    for route in app.routes:
        path = getattr(route, "path", None)
        if isinstance(path, str):
            paths.add(path)

    assert "/api/health" not in paths
    assert "/api/v1/health" in paths
