from pathlib import Path

import yaml


def test_release_distributions_are_built_once_per_publication_path():
    workflow = yaml.load(
        (
            Path(__file__).resolve().parents[1] / ".github/workflows/release.yml"
        ).read_text(),
        Loader=yaml.BaseLoader,
    )
    release = workflow["jobs"]["release"]["steps"]
    publish = workflow["jobs"]["pypi"]["steps"]
    upload = next(
        step
        for step in release
        if step.get("uses", "").startswith("actions/upload-artifact@")
    )
    download = next(
        step
        for step in publish
        if step.get("uses", "").startswith("actions/download-artifact@")
    )
    assert upload["with"]["name"] == download["with"]["name"]
    assert upload["with"]["path"] == download["with"]["path"] == "dist/"
    assert upload["with"]["if-no-files-found"] == "error"
    assert release.index(upload) < next(
        i for i, step in enumerate(release) if step.get("name") == "Create version tag"
    )
    assert download["if"] == "github.event_name == 'workflow_run'"
    manual_build = next(
        step for step in publish if "python -m build" in step.get("run", "")
    )
    assert manual_build["if"] == "github.event_name == 'workflow_dispatch'"
    assert publish.index(download) < next(
        i
        for i, step in enumerate(publish)
        if "python -m twine check" in step.get("run", "")
    )
    assert all(
        step["with"]["python-version"] == "3.12"
        for step in release + publish
        if step.get("uses", "").startswith("actions/setup-python@")
    )
