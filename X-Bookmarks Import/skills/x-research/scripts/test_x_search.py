from __future__ import annotations

import os
import sys
import unittest
from pathlib import Path
from types import ModuleType
from unittest.mock import Mock, patch


SOURCE = Path(__file__).resolve().with_name("x_search.py")
USAGE = 'Usage: python3 x_search.py "topic" [--days=7] [--limit=100] [--no-retweets] [--lang=en] [--emit=full|compact|json]'
RESULT = [{"id": "synthetic", "_score": 0}]


class UsageError(ValueError):
    pass


def isolated_cli():
    runtime = ModuleType("x_runtime")
    runtime.UsageError = UsageError
    for name in ("configure_logging", "load_env", "parse_int_arg", "parse_retry_delay_seconds",
                 "summarize_payload", "write_json_stdout", "write_stdout_line"):
        setattr(runtime, name, Mock())
    runtime.bearer_get = Mock(side_effect=AssertionError("network must remain isolated"))
    namespace = {"__file__": str(SOURCE), "__name__": "isolated_x_search"}
    original_path = sys.path[:]
    try:
        with patch.dict(sys.modules, {"x_runtime": runtime}), patch.dict(os.environ, {"X_BEARER_TOKEN": "test-token"}, clear=True):
            exec(compile(SOURCE.read_bytes(), str(SOURCE), "exec"), namespace)
    finally:
        sys.path[:] = original_path
    namespace["search"] = Mock(return_value=([{"id": "synthetic"}], {}, {}, {}))
    namespace["enrich"] = Mock(return_value=RESULT)
    return namespace, runtime


def run(cli, *args):
    with patch.object(sys, "argv", [str(SOURCE), *args]):
        return cli["main"]()


class XSearchRegistryTests(unittest.TestCase):
    def test_default_and_each_registered_mode_dispatch_through_the_cli(self) -> None:
        cli, runtime = isolated_cli()
        self.assertEqual(["full", "compact", "json"], list(cli["EMITTERS"]))
        for mode in cli["EMITTERS"]:
            self.assertIs(cli[f"emit_{mode}"], cli["EMITTERS"][mode])
        for flag, expected in (([], "full"), (["--emit=full"], "full"), (["--emit=compact"], "compact"), (["--emit=json"], "json")):
            with self.subTest(flag=flag):
                handlers = {mode: Mock() for mode in cli["EMITTERS"]}
                with patch.dict(cli["EMITTERS"], handlers):
                    run(cli, "topic", *flag)
                handlers[expected].assert_called_once_with(RESULT, "topic", 7)
                self.assertTrue(all(not handler.called for mode, handler in handlers.items() if mode != expected))
        runtime.bearer_get.assert_not_called()

    def test_help_and_invalid_modes_preserve_exact_cli_strings(self) -> None:
        cli, runtime = isolated_cli()
        run(cli, "--help")
        runtime.write_stdout_line.assert_called_once_with(USAGE)
        for args, message in ((["topic", "--emit=other"], "--emit must be one of: full, compact, json."), (["--emit=full"], USAGE)):
            with self.subTest(args=args), self.assertRaises(UsageError) as caught:
                run(cli, *args)
            self.assertEqual(message, str(caught.exception))
        cli["search"].assert_not_called()
        runtime.bearer_get.assert_not_called()

    def test_registered_extension_reaches_parser_help_error_and_dispatch(self) -> None:
        cli, runtime = isolated_cli()
        cli["EMITTERS"]["synthetic"] = extension = Mock()
        run(cli, "topic", "--emit=synthetic")
        extension.assert_called_once_with(RESULT, "topic", 7)
        cli["write_usage"]()
        self.assertIn("[--emit=full|compact|json|synthetic]", runtime.write_stdout_line.call_args.args[0])
        with patch.object(sys, "argv", [str(SOURCE), "topic", "--emit=other"]), self.assertRaises(UsageError) as caught:
            cli["parse_args"]()
        self.assertEqual("--emit must be one of: full, compact, json, synthetic.", str(caught.exception))
        runtime.bearer_get.assert_not_called()


if __name__ == "__main__":
    unittest.main()
