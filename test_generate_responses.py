import json
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

import httpx

from generate_responses import generate_response, main


class GenerationTest(TestCase):
    def generate(self, body, model="gpt-6.3-astra"):
        def handle(request):
            self.path = request.url.path
            self.payload = json.loads(request.content)
            self.assertEqual(request.headers["Authorization"], "Bearer fake")
            return httpx.Response(200, json=body)

        with httpx.Client(transport=httpx.MockTransport(handle)) as client:
            return generate_response(client, "https://example.invalid/v1/", model, "prompt", 0.5, 128, "fake", 42)

    def test_astra_preserves_only_final_answer(self):
        result = self.generate({"status": "completed", "output": [
            {"type": "reasoning"},
            {"type": "message", "phase": "commentary", "content": [{"type": "output_text", "text": "progress"}]},
            {"type": "message", "content": [{"type": "output_text", "text": " A"},
                                            {"type": "output_text", "text": "B\n"}]},
        ]})
        self.assertEqual(result, " AB\n")
        self.assertEqual(self.path, "/v1/responses")
        self.assertEqual(self.payload, {"model": "gpt-6.3-astra", "input": "prompt",
                                        "max_output_tokens": 128, "store": False})

    def test_unusable_answers_are_errors(self):
        output = [{"type": "message", "content": [{"type": "output_text", "text": "partial"}]}]
        for data in [
            {"status": "incomplete", "output": output},
            {"status": "completed", "output": [dict(output[0], status="incomplete")]},
            {"status": "completed", "output": [*output, {"type": "message", "content": [{"type": "refusal"}]}]},
            {"status": "completed", "output": [{"type": "reasoning"}]},
        ]:
            with self.subTest(data=data), self.assertRaises(ValueError):
                self.generate(data)

    def test_chat_compatibility(self):
        self.assertEqual(self.generate({"choices": [{"message": {"content": "ok"}}]}, "other"), "ok")
        self.assertEqual(self.path, "/v1/chat/completions")
        self.assertEqual(self.payload, {"model": "other", "messages": [{"role": "user", "content": "prompt"}],
                                        "temperature": 0.5, "max_tokens": 128, "seed": 42})

    def test_help_does_not_print_configured_key(self):
        with (
            patch.dict("os.environ", API_KEY="dummysecret"),
            patch("sys.argv", ["generate_responses.py", "--help"]),
            patch("sys.stdout", new_callable=StringIO) as output,
            self.assertRaises(SystemExit) as stopped,
        ):
            main()
        self.assertEqual(stopped.exception.code, 0)
        self.assertIn("--api-key", output.getvalue())
        self.assertNotIn("dummysecret", output.getvalue())

    def test_resume_retries_only_blanks_and_replaces_placeholders(self):
        with TemporaryDirectory() as tmp:
            source, target = Path(tmp)/"prompts.jsonl", Path(tmp)/"answers.jsonl"
            source.write_text('{"key":1,"prompt":"done"}\n{"key":2,"prompt":"retry"}\n')
            target.write_text('{"prompt":"done","response":"good"}\n{"prompt":"retry","response":""}\n')
            argv = ["generate_responses.py", "--model", "gpt-6.3-astra", "--input-file", str(source),
                    "--output-file", str(target), "--resume"]
            with (
                patch.dict("os.environ", API_KEY="dummysecret"),
                patch("sys.argv", argv),
                patch("generate_responses.generate_response", return_value="new") as call,
            ):
                main()
            call.assert_called_once()
            self.assertEqual(call.call_args.args[3], "retry")
            self.assertEqual(call.call_args.args[6], "dummysecret")
            self.assertEqual([json.loads(row)["response"] for row in target.read_text().splitlines()], ["good", "new"])
