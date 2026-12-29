#!/usr/bin/env python3
# Copyright 2026 APEX-PLE Contributors
# Licensed under the Apache License, Version 2.0

"""Entrypoint WebSocket server for the APEX-PLE agent harness."""

from __future__ import annotations

import sys

import harness
import taskbridge


async def solve(session: taskbridge.Session) -> str:
  """Handles one PLE task session via the APEX-PLE orchestrator."""
  print(
      f"[apex-ple] task start: workdir={session.workdir} "
      f"model={harness.MODEL} mcp_servers={len(session.mcp_servers)}",
      file=sys.stderr,
      flush=True,
  )
  return await harness.ApexAgent(session).run()


if __name__ == "__main__":
  taskbridge.run(solve)
