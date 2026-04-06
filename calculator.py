#!/usr/bin/env python3
"""Calculator: sum, subtract, and divide with multiple operands (left-to-right)."""

from __future__ import annotations

import argparse
import re
import sys
from typing import Callable, Iterable


def parse_numbers_from_text(text: str) -> list[float]:
    """Parse numbers from a string; commas and whitespace separate values."""
    parts = re.split(r"[\s,]+", text.strip())
    if not parts or parts == [""]:
        return []
    out: list[float] = []
    for p in parts:
        if not p:
            continue
        try:
            out.append(float(p))
        except ValueError as e:
            raise ValueError(f"not a number: {p!r}") from e
    return out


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
    sub = p.add_subparsers(dest="op", required=False)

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


def run_gui() -> None:
    try:
        import tkinter as tk
        from tkinter import ttk
    except ImportError as e:
        print(
            "Tkinter is not available. Install it (e.g. Ubuntu: sudo apt install python3-tk).",
            file=sys.stderr,
        )
        raise SystemExit(1) from e

    root = tk.Tk()
    root.title("Multi-number calculator")
    root.minsize(380, 220)
    root.columnconfigure(0, weight=1)
    root.rowconfigure(2, weight=1)

    frm = ttk.Frame(root, padding=12)
    frm.grid(row=0, column=0, sticky="nsew")
    frm.columnconfigure(0, weight=1)

    ttk.Label(frm, text="Numbers (separate with commas or spaces):").grid(
        row=0, column=0, sticky="w"
    )
    entry = ttk.Entry(frm, width=40)
    entry.grid(row=1, column=0, sticky="ew", pady=(4, 8))
    entry.insert(0, "1, 2, 3")

    op_frame = ttk.LabelFrame(frm, text="Operation", padding=(8, 6))
    op_frame.grid(row=2, column=0, sticky="ew", pady=(0, 8))
    op_var = tk.StringVar(value="sum")
    for i, (val, label) in enumerate(
        (
            ("sum", "Sum (+)"),
            ("subtract", "Subtract (−)"),
            ("divide", "Divide (÷)"),
        )
    ):
        ttk.Radiobutton(op_frame, text=label, variable=op_var, value=val).grid(
            row=0, column=i, padx=8, pady=2, sticky="w"
        )

    result_var = tk.StringVar(value="Result: —")
    result_lbl = ttk.Label(frm, textvariable=result_var, font=("", 11, "bold"))
    result_lbl.grid(row=4, column=0, sticky="w", pady=(4, 0))

    err_var = tk.StringVar(value="")
    err_lbl = ttk.Label(frm, textvariable=err_var, foreground="#b00020")
    err_lbl.grid(row=5, column=0, sticky="w")

    def calculate() -> None:
        err_var.set("")
        try:
            nums = parse_numbers_from_text(entry.get())
        except ValueError as e:
            err_var.set(str(e))
            result_var.set("Result: —")
            return
        if not nums:
            err_var.set("Enter at least one number.")
            result_var.set("Result: —")
            return
        op = op_var.get()
        try:
            if op == "sum":
                r = sum_numbers(nums)
            elif op == "subtract":
                r = subtract_numbers(nums)
            else:
                r = divide_numbers(nums)
        except ZeroDivisionError as e:
            err_var.set(str(e).capitalize())
            result_var.set("Result: —")
            return
        if r == int(r):
            result_var.set(f"Result: {int(r)}")
        else:
            result_var.set(f"Result: {r}")

    btn_row = ttk.Frame(frm)
    btn_row.grid(row=3, column=0, sticky="ew", pady=(0, 4))
    ttk.Button(btn_row, text="Calculate", command=calculate).pack(side="left")
    ttk.Button(btn_row, text="Quit", command=root.destroy).pack(side="left", padx=(8, 0))

    entry.bind("<Return>", lambda _e: calculate())
    root.mainloop()


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    parser.add_argument(
        "--gui",
        action="store_true",
        help="Open the graphical calculator window.",
    )
    args = parser.parse_args(argv)
    if args.gui:
        run_gui()
        return
    if args.op is None:
        parser.print_help()
        sys.exit(2)
    run = getattr(args, "_run", None)
    if run is None:
        parser.error("unknown operation")
    run(args)


if __name__ == "__main__":
    main()
