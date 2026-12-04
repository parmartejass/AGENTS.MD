import os
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch


SOURCE = Path(__file__).resolve().with_name("x_search.py")
USAGE = 'Usage: python3 x_search.py "topic" [--days=7] [--limit=100] [--no-retweets] [--lang=en] [--emit=full|compact|json]'
RESULT = [{"id": "synthetic", "_score": 0}]


class UsageError(ValueError):
    pass


def isolated_cli():
    runtime = Mock(UsageError=UsageError)
    namespace = {"__file__": str(SOURCE), "__name__": "isolated_x_search"}
    with (patch.dict(sys.modules, {"x_runtime": runtime}), patch.dict(os.environ, {"X_BEARER_TOKEN": "test-token"}, clear=True),
          patch.object(sys, "path", sys.path[:])):
        exec(compile(SOURCE.read_bytes(), str(SOURCE), "exec"), namespace)
    namespace["search"] = Mock(return_value=([{"id": "synthetic"}], {}))
    namespace["enrich"] = Mock(return_value=RESULT)
    return namespace, runtime


def run(cli, *args):
    with patch.object(sys, "argv", [str(SOURCE), *args]):
        return cli["main"]()


class XSearchRegistryTests(unittest.TestCase):
    def test_registry_drives_dispatch_help_and_errors(self):
        cli, runtime = isolated_cli()
        self.assertEqual({mode: cli[f"emit_{mode}"] for mode in ("full", "compact", "json")}, cli["EMITTERS"])
        run(cli, "--help")
        runtime.write_stdout_line.assert_called_once_with(USAGE)
        cli["EMITTERS"]["synthetic"] = Mock()
        for flag, expected in (([], "full"), *(([f"--emit={mode}"], mode) for mode in cli["EMITTERS"])):
            handlers = {mode: Mock() for mode in cli["EMITTERS"]}
            with self.subTest(flag=flag), patch.dict(cli["EMITTERS"], handlers):
                run(cli, "topic", *flag)
                self.assertEqual([expected], [mode for mode, handler in handlers.items() if handler.called])
                handlers[expected].assert_called_once_with(RESULT, "topic", 7)
        for args, message in ((["topic", "--emit=other"], "--emit must be one of: full, compact, json, synthetic."),
                              (["--emit=full"], USAGE.replace("json]", "json|synthetic]"))):
            with self.subTest(args=args), self.assertRaises(UsageError) as caught:
                run(cli, *args)
            self.assertEqual(message, str(caught.exception))
