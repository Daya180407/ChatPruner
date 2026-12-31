import copy
import json
import subprocess
import sys
import unittest

from chatpruner import BudgetError, ContextError, ContextOptimizer, Policy
from chatpruner.adapters import ChatCompletionsAdapter
from chatpruner.tokens import JsonByteCounter


def request():
    return {"model": "example", "messages": [
        {"role": "system", "content": "Follow all instructions."},
        {"role": "developer", "content": "Never change public API."},
        {"role": "user", "content": "Keep Python 3.9 compatibility."},
        {"role": "assistant", "content": "obsolete " * 500},
        {"role": "user", "content": "Investigate auth.py"},
        {"role": "assistant", "tool_calls": [{"id": "call_1", "type": "function",
            "function": {"name": "read", "arguments": "{}"}}]},
        {"role": "tool", "tool_call_id": "call_1", "content": "log " * 700},
        {"role": "assistant", "content": "Auth investigation complete."},
        {"role": "user", "content": "Fix auth.py now."}
    ], "temperature": 0.2, "tools": [{"type": "function", "function": {"name": "read"}}]}


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.data = request()
        self.counter = JsonByteCounter()
        self.engine = ContextOptimizer(counter=self.counter)

    def test_prunes_real_payload_without_mutation(self):
        original = copy.deepcopy(self.data)
        result = self.engine.optimize(self.data, Policy(1200, recent_turns=1))
        self.assertEqual(self.data, original)
        self.assertLess(len(result.request["messages"]), len(original["messages"]))
        self.assertEqual(result.request["temperature"], original["temperature"])
        self.assertEqual(result.request["tools"], original["tools"])
        self.assertLessEqual(self.counter.count(result.request), 1200)
        self.assertEqual(result.stats.before, self.counter.count(original))
        self.assertEqual(result.stats.after, self.counter.count(result.request))
        self.assertEqual(result.kept_indices, (0, 1, 2, 4, 8))
        self.assertEqual(result.removed_indices, (3, 5, 6, 7))
        self.assertEqual(result.stats.removed_messages, 4)
        self.assertEqual(result.request["messages"][-1], original["messages"][-1])

    def test_no_change_when_fits(self):
        result = self.engine.optimize(self.data, Policy(50000))
        self.assertEqual(result.request, self.data)
        self.assertEqual(result.removed_indices, ())
        self.assertIsNot(result.request, self.data)

    def test_protected_context_over_budget_fails_closed(self):
        with self.assertRaises(BudgetError):
            self.engine.optimize(self.data, Policy(50, recent_turns=1))

    def test_pins_protect_entire_tool_turn(self):
        result = self.engine.optimize(self.data, Policy(4500, recent_turns=1, pinned_indices=(6,)))
        self.assertTrue({4, 5, 6, 7}.issubset(result.kept_indices))
        self.assertNotIn(3, result.kept_indices)

    def test_recent_turns_protected(self):
        with self.assertRaises(BudgetError):
            self.engine.optimize(self.data, Policy(1200, recent_turns=2))

    def test_relevance_over_recency(self):
        data = {"messages": [
            {"role":"user","content":"auth.py"},
            {"role":"assistant","content":"auth.py refresh " * 20},
            {"role":"user","content":"styles.css"},
            {"role":"assistant","content":"styles.css color " * 20},
            {"role":"user","content":"auth.py refresh"}
        ]}
        baseline = self.counter.count({"messages": [data["messages"][i] for i in (0, 2, 4)]})
        one = self.counter.count({"messages": [data["messages"][i] for i in (0, 1, 2, 4)]})
        result = self.engine.optimize(data, Policy(one, recent_turns=1))
        self.assertIn(1, result.kept_indices)
        self.assertNotIn(3, result.kept_indices)
        self.assertGreater(one, baseline)

    def test_full_turn_drop_opt_in_only(self):
        data = {"messages": [{"role":"user","content":"x"*1000}, {"role":"assistant","content":"y"}, {"role":"user","content":"new"}]}
        with self.assertRaises(BudgetError):
            self.engine.optimize(data, Policy(200, recent_turns=1))
        result = self.engine.optimize(data, Policy(200, recent_turns=1, preserve_user_messages=False))
        self.assertEqual(result.kept_indices, (2,))

    def test_bypass_does_not_prune(self):
        with self.assertRaises(BudgetError):
            self.engine.optimize(self.data, Policy(1200, bypass=True))

    def test_invalid_tool_sequence_rejected_even_if_fits(self):
        bad = copy.deepcopy(self.data)
        bad["messages"][6]["tool_call_id"] = "wrong"
        with self.assertRaises(ContextError):
            self.engine.optimize(bad, Policy(50000))

    def test_multiple_tool_calls_kept_or_omitted_together(self):
        data = request()
        data["messages"][5]["tool_calls"].append({"id": "call_2", "type": "function",
            "function": {"name": "read", "arguments": "{}"}})
        data["messages"].insert(7, {"role": "tool", "tool_call_id": "call_2", "content": "other"})
        selected = self.engine.optimize(data, Policy(1200, recent_turns=1))
        self.assertTrue({5, 6, 7, 8}.issubset(selected.removed_indices))
        selected = self.engine.optimize(data, Policy(4500, recent_turns=1, pinned_indices=(7,)))
        self.assertTrue({4, 5, 6, 7, 8}.issubset(selected.kept_indices))

    def test_incomplete_tool_group_rejected(self):
        data = request()
        del data["messages"][6]
        with self.assertRaises(ContextError):
            self.engine.optimize(data, Policy(50000))

    def test_invalid_pins_rejected(self):
        with self.assertRaises(ContextError):
            self.engine.optimize(self.data, Policy(50000, pinned_indices=(99,)))
        with self.assertRaises(ContextError):
            Policy(100, recent_turns=0)

    def test_system_instruction_inside_old_turn_preserved(self):
        data = request()
        data["messages"].insert(3, {"role": "developer", "content": "Never change schema."})
        result = self.engine.optimize(data, Policy(6000, recent_turns=1, preserve_user_messages=False))
        self.assertTrue({2, 3, 4}.issubset(result.kept_indices))
        with self.assertRaises(BudgetError):
            self.engine.optimize(data, Policy(1200, recent_turns=1, preserve_user_messages=False))

    def test_unicode(self):
        data = {"messages": [{"role":"user","content":"पुरानी जानकारी"},
            {"role":"assistant","content":"अप्रासंगिक " * 100},
            {"role":"user","content":"नया कार्य"}]}
        result = self.engine.optimize(data, Policy(500, recent_turns=1))
        self.assertEqual(result.kept_indices, (0, 2))
        self.assertEqual(result.request["messages"][-1]["content"], "नया कार्य")

    def test_multimodal_fails_closed(self):
        data = {"messages":[{"role":"user","content":[{"type":"image_url","image_url":{"url":"https://example.com"}}]}]}
        with self.assertRaises(ContextError):
            self.engine.optimize(data, Policy(10000))

    def test_custom_counter(self):
        class Count:
            name = "test"
            def count(self, payload):
                return len(payload["messages"])
        result = ContextOptimizer(counter=Count()).optimize(self.data, Policy(5, recent_turns=1))
        self.assertEqual(result.stats.after, 5)
        self.assertEqual(result.stats.counter, "test")

    def test_output_reserve(self):
        adapter = ChatCompletionsAdapter(self.engine)
        result = adapter.prepare(self.data, context_window=1500, output_reserve=300, recent_turns=1)
        self.assertEqual(result.stats.budget, 1200)
        data = dict(self.data, max_completion_tokens=1000)
        with self.assertRaises(BudgetError):
            adapter.prepare(data, context_window=1100, output_reserve=100, recent_turns=1)

    def test_target_input_budget_below_context_capacity(self):
        adapter = ChatCompletionsAdapter(self.engine)
        result = adapter.prepare(self.data, context_window=50000, output_reserve=300,
                                 target_input_budget=1200, recent_turns=1)
        self.assertEqual(result.stats.budget, 1200)
        self.assertLess(result.stats.after, result.stats.before)
        with self.assertRaises(ContextError):
            adapter.prepare(self.data, context_window=50000, output_reserve=300, target_input_budget=-1)

    def test_cli_json_stdout_stats_stderr(self):
        p = subprocess.run([sys.executable, "-m", "chatpruner", "optimize", "--context-window", "1500", "--output-reserve", "300", "--recent-turns", "1", "--stats"], input=json.dumps(self.data), capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertLess(len(json.loads(p.stdout)["messages"]), 9)
        self.assertEqual(json.loads(p.stderr)["input_budget"], 1200)

    def test_cli_error_does_not_emit_partial_payload(self):
        p = subprocess.run([sys.executable, "-m", "chatpruner", "optimize", "--context-window", "100", "--output-reserve", "50"], input=json.dumps(self.data), capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0)
        self.assertEqual(p.stdout, "")


if __name__ == "__main__":
    unittest.main()
