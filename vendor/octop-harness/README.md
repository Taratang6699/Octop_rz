# TIS persistent-session dependency

`../wheels/octop_harness-1.0.14+tis.1-py3-none-any.whl` contains the paired
MCP session implementation used by this fork. `provenance.json` records its
upstream commit and SHA-256; `persistent-sessions.patch` contains the complete
source and regression-test changes against that upstream commit. The upstream
license is retained in `LICENSE` and in the wheel.

`pyproject.toml` and `uv.lock` select this wheel through a relative uv source,
so a checkout can use `uv sync --frozen` without a sibling source repository.
When installing the built Octop wheel with pip, install the supplied harness
wheel first: its fork version is intentionally not published to PyPI.

`rongzhi-prompts.patch` replaces `Octop` with `融智` in the packaged Chinese
and English skill prompts and the environment-file tool description. Apply it
after `persistent-sessions.patch` when rebuilding this fork.

To rebuild, check out the recorded upstream commit, apply both patches, and run
`uv build --wheel`. Build resources may differ in line endings by checkout;
verify the resulting wheel and update the recorded SHA-256 and lock if needed.
