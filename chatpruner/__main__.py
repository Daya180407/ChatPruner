"""Offline JSON request optimizer."""
import argparse
import json
import sys

from .adapters import ChatCompletionsAdapter
from .engine import ContextError, ContextOptimizer
from .tokens import JsonByteCounter, TiktokenCounter


def main(argv=None):
    parser = argparse.ArgumentParser(prog="chatpruner")
    commands = parser.add_subparsers(dest="command", required=True)
    opt = commands.add_parser("optimize", help="Read a text chat request from stdin and write an optimized request")
    opt.add_argument("--context-window", type=int, required=True)
    opt.add_argument("--output-reserve", type=int, required=True)
    opt.add_argument("--target-input-budget", type=int, help="Optional lower cost-control cap")
    opt.add_argument("--recent-turns", type=int, default=2)
    opt.add_argument("--pin", type=int, action="append", default=[])
    opt.add_argument("--allow-drop-old-user-turns", action="store_true", help="Opt in to losing old user messages; pin any constraints explicitly")
    opt.add_argument("--bypass", action="store_true")
    opt.add_argument("--tokenizer-model", help="Optional tiktoken model (requires tiktoken)")
    opt.add_argument("--stats", action="store_true", help="Write content-free budget statistics to stderr")
    args = parser.parse_args(argv)
    try:
        body = json.load(sys.stdin)
        counter = TiktokenCounter(args.tokenizer_model) if args.tokenizer_model else JsonByteCounter()
        result = ChatCompletionsAdapter(ContextOptimizer(counter)).prepare(
            body, context_window=args.context_window, output_reserve=args.output_reserve,
            target_input_budget=args.target_input_budget, recent_turns=args.recent_turns, pinned_indices=tuple(args.pin),
            preserve_user_messages=not args.allow_drop_old_user_turns, bypass=args.bypass)
        print(json.dumps(result.request, ensure_ascii=True, allow_nan=False))
        if args.stats:
            stats = result.stats.as_dict()
            stats.update(kept_indices=result.kept_indices, removed_indices=result.removed_indices)
            print(json.dumps(stats), file=sys.stderr)
    except (ContextError, ValueError, TypeError, UnicodeError) as exc:
        # No original request or partial payload is printed on failure.
        print(f"chatpruner: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
