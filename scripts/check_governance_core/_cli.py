import argparse
import logging
import logging.config
from collections.abc import Sequence

from scripts.check_governance_core._api import run_checks


logger = logging.getLogger(__name__)


def _parse_request(argv: Sequence[str]) -> dict[str, object]:
    parser = argparse.ArgumentParser(description="Run the governance-core public validation contract.")
    parser.add_argument("--repo-root")
    parser.add_argument("--governance-root")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--only-docs-ssot", action="store_true")
    modes.add_argument("--only-project-docs", action="store_true")
    parser.add_argument("--fail-on-safety-warnings", action="store_true")
    args = parser.parse_args(argv)
    mode = "docs" if args.only_docs_ssot else "project_docs" if args.only_project_docs else "full"
    return {"repo_root": args.repo_root, "governance_root": args.governance_root, "mode": mode,
            "fail_on_safety_warnings": args.fail_on_safety_warnings}


def main(argv: Sequence[str]) -> int:
    logging.config.dictConfig({"version": 1, "disable_existing_loggers": False,  # per call: a replaced stdout gets the report
                               "handlers": {"stdout": {"class": "logging.StreamHandler", "stream": "ext://sys.stdout"}},
                               "loggers": {__name__: {"handlers": ["stdout"], "level": "INFO"}}})
    result = run_checks(_parse_request(argv))
    for record in result["checks"]:
        logger.info("%s: %s", record["id"], record["status"])
        for warning in record["warnings"]:
            logger.warning("WARNING: %s", warning)
        for error in record["errors"]:
            logger.error("ERROR: %s", error)
    if not result["checks"]:
        for error in result["errors"]:
            logger.error("ERROR: %s", error)
    logger.info("Governance core: %s", result["status"])
    return 0 if result["status"] == "PASSED" else 1
