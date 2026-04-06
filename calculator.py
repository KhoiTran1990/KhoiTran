#!/usr/bin/env python3
"""Calculator: sum, subtract, and divide with multiple operands (left-to-right)."""

from __future__ import annotations

import argparse
import sys
from typing import Callable, Iterable


def _parse_numbers(raw: list[str]) -> list[float]:
    out: list[float] = []
    for s in raw:
        try:
            out.append(float(s))
        except ValueError as e:
            raise argparse.ArgumentTypeError(f"not a number: {s!r}") from e
    return out


def sum_numbers(nums: Iterable[float]) -> float:
    return sum(nums)


def subtract_numbers(nums: list[float]) -> float:
    if not nums:
        raise ValueError("need at least one number for subtract")
    acc = nums[0]
    for n in nums[1:]:
        acc -= n
    return acc


def divide_numbers(nums: list[float]) -> float:
    if not nums:
        raise ValueError("need at least one number for divide")
    acc = nums[0]
    for n in nums[1:]:
        if n == 0:
            raise ZeroDivisionError("division by zero")
        acc /= n
    return acc


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Calculate sum, difference, or quotient of multiple numbers.",
    )
    sub = p.add_subparsers(dest="op", required=True)

    def add_cmd(name: str, help_text: str, fn: Callable[[list[float]], float]) -> None:
        sp = sub.add_parser(name, help=help_text)
        sp.add_argument(
            "numbers",
            nargs="+",
            metavar="N",
            help="one or more numbers",
        )

        def run(args: argparse.Namespace) -> None:
            nums = _parse_numbers(args.numbers)
            try:
                result = fn(nums)
            except ZeroDivisionError as e:
                print(f"Error: {e}", file=sys.stderr)
                sys.exit(1)
            print(result)

        sp.set_defaults(_run=run)

    add_cmd("sum", "Add all numbers (e.g. sum 1 2 3 -> 6)", sum_numbers)
    add_cmd(
        "subtract",
        "Subtract in order (e.g. subtract 10 3 2 -> 5)",
        subtract_numbers,
    )
    add_cmd(
        "divide",
        "Divide in order (e.g. divide 100 5 2 -> 10)",
        divide_numbers,
    )

    return p


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    run = getattr(args, "_run", None)
    if run is None:
        parser.print_help()
        sys.exit(2)
    run(args)


if __name__ == "__main__":
    main()
