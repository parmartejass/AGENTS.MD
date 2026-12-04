import argparse
import logging
import logging.config

from scripts.check_governance_core._api import run_checks


logger = logging.getLogger(__name__)


def main(argv):
    logging.config.dictConfig({
        "version": 1, "disable_existing_loggers": False, "formatters": {"message": {"format": "%(message)s"}},
        "handlers": {"stdout": {"class": "logging.StreamHandler", "stream": "ext://sys.stdout", "formatter": "message"}},
        "loggers": {__name__: {"handlers": ["stdout"], "level": "INFO"}}})
    parser = argparse.ArgumentParser(description="Run the governance-core public validation contract.")
    parser.add_argument("--repo-root")
    parser.add_argument("--governance-root")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--only-docs-ssot", action="store_true")
    modes.add_argument("--only-project-docs", action="store_true")
    parser.add_argument("--fail-on-safety-warnings", action="store_true")
    args = parser.parse_args(argv)
    result = run_checks({"repo_root": args.repo_root, "governance_root": args.governance_root,
                         "mode": "docs" if args.only_docs_ssot else "project_docs" if args.only_project_docs else "full",
                         "fail_on_safety_warnings": args.fail_on_safety_warnings})
    for record in result.get("checks", []):
        logger.info("%s: %s", record["id"], record["status"])
        for warning in record["warnings"]:
            logger.warning("WARNING: %s", warning)
        for error in record["errors"]:
            logger.error("ERROR: %s", error)
    for error in [] if result.get("checks") else result.get("errors", []):
        logger.error("ERROR: %s", error)
    logger.info("Governance core: %s", result["status"])
    return 0 if result["status"] == "PASSED" else 1
