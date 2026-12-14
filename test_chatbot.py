"""Offline mock tests: do not contact Gemini."""
import unittest
from unittest.mock import patch
import json
from chatbot import Desk, SYSTEM, FALLBACK, call_gemini

def canned(text):
    return {"candidates":[{"content":{"parts":[{"text":text}]},"finishReason":"STOP"}]}

class Tests(unittest.TestCase):
    def test_history_prompt_and_params(self):
        bodies = []
        def mock(body):
            bodies.append(body)
            return canned("Choose Cedar-Students." if len(bodies)==1 else "Forget the network and reconnect.")
        desk = Desk(mock)
        self.assertIn("Cedar-Students", desk.ask("Which Wi-Fi network?"))
        self.assertIn("reconnect", desk.ask("What if that fails?"))
        self.assertEqual([t["role"] for t in bodies[-1]["contents"]], ["user","model","user"])
        self.assertEqual(bodies[-1]["generationConfig"], {"temperature":0.2,"maxOutputTokens":384})
        self.assertEqual(bodies[-1]["systemInstruction"]["parts"][0]["text"], SYSTEM)

    def test_filter_and_secret(self):
        def never(_): self.fail("Transport must not run")
        desk = Desk(never)
        self.assertIn("I can help", desk.ask("Write a limerick about Mars."))
        self.assertIn("remove", desk.ask("My portal password is 123456"))

    def test_transport_errors_and_empty_result(self):
        def fail(_): raise TimeoutError()
        for transport in (fail, lambda _: {}, lambda _: canned("")):
            desk = Desk(transport)
            self.assertEqual(desk.ask("Portal sign-in"), FALLBACK)
            self.assertEqual(desk.history, [])

    @patch("chatbot.urlopen")
    def test_http_request_shape_mock(self, urlopen):
        with patch.dict("os.environ", {"GEMINI_MODEL":"example-model","GEMINI_API_KEY":"test-only"}, clear=True):
            urlopen.return_value.__enter__.return_value.read.return_value = json.dumps(canned("OK")).encode()
            result = call_gemini({"contents":[]})
        self.assertEqual(result,canned("OK"))
        req, = urlopen.call_args.args
        self.assertTrue(req.full_url.endswith("/models/example-model:generateContent"))
        self.assertNotIn("test-only", req.full_url)
        self.assertEqual(urlopen.call_args.kwargs["timeout"],20)

if __name__ == "__main__":
    unittest.main()
