"""Live execution is intentionally unavailable until Phase 3."""


def execute_order(*args: object, **kwargs: object) -> None:
    raise RuntimeError("Live order execution is disabled until Phase 3")

