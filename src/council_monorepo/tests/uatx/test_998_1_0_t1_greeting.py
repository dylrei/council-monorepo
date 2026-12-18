"""UATX 998.1.0 T1: Greeting (R1)."""

from __future__ import annotations


def test_r1_greet_returns_hello_from_uatx() -> None:
    from council_monorepo.uatx import greet

    assert greet() == "Hello from UATX"
