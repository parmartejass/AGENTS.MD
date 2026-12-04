"""Governance-core public API: ``run_checks``, ``resolve_documents``, and ``main`` (contract: README Programmatic API)."""

from scripts.check_governance_core._api import resolve_documents, run_checks
from scripts.check_governance_core._cli import main


__all__ = ["main", "resolve_documents", "run_checks"]
