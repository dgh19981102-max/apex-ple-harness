# Copyright 2026 APEX-PLE Contributors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""APEX-PLE: Adaptive Pareto Engineering eXecutor for PLE.

A cost-aware, verification-driven engineering agent harness designed for the
performance-cost Pareto frontier on Physical-Engineering's Last Exam (PLE).

Core architectural modules:
1. Zero-Token Container Recon: deterministic workspace & toolchain discovery
   before the first LLM call (saves 3-5 exploratory turns).
2. Cumulative Token & Cost Ledger (100M Token Guard): tracks total input
   (including cached reads/writes) + output tokens against Stage 2's 100M cap,
   with soft de-escalation and hard graceful wrap-up.
3. Phase-Aware Dynamic Effort Router: uses high/xhigh effort on initial
   planning, escalations, and hard-constraint fixes, while running routine
   file/tool turns at medium effort; safely maps effort levels per model family
   and degrades automatically on HTTP 400.
4. Multimodal Vision (`view_image`) + Bounded Read-Only Parallelism +
   Anti-Thrash Circuit Breaker: enables direct inspection of rendered drawings,
   plans, and verification plots with safe fallback for text-only models.
5. Cache-Preserving Checkpoint Compaction: preserves immutable prompt prefixes
   to maximize Gemini/Claude/DeepSeek prefix caching, compacting only at
   explicit checkpoints into structured engineering state ledgers.
6. Independent Safety-Gate Verifier (`G=1` Audit Loop): spawns a fresh-context
   verifier to independently recompute hard safety/code constraints, validate
   deliverable formats/paths, and trigger up to `APEX_MAX_FIX_ROUNDS` fixes.
"""

from __future__ import annotations

import asyncio
import base64
import hashlib
import json
import os
import posixpath
import re
import sys
import time
import types
from typing import Any

import openai
import taskbridge

# ---------------------------------------------------------------------------
# Configuration & Model Capability Tables
# ---------------------------------------------------------------------------

MODEL = os.environ.get("MODEL_NAME", "")
MODEL_LOWER = MODEL.lower()

# Official locked pricing ($ per 1M tokens: input, output, cached_input)
LOCKED_PRICING: dict[str, tuple[float, float, float]] = {
    "gemini-4-neon": (3.00, 15.00, 0.15),
    "gemini-4-carbon": (4.00, 20.00, 0.20),
    "gemini-4-argon": (4.00, 20.00, 0.20),
    "gemini-4-hydrogen": (1.50, 7.50, 0.075),
    "gemini-3.8-flash": (1.50, 7.50, 0.15),
    "gemini-3.1-pro-preview": (2.00, 12.00, 0.20),
    "claude-opus-5-5": (4.00, 20.00, 0.20),
    "glm-5.2": (1.40, 4.40, 0.14),
    "gemma-4-26b": (0.15, 0.60, 0.015),
    "gpt-oss-120b": (0.09, 0.36, 0.09),
    "llama-4-maverick": (0.35, 1.15, 0.35),
}

# Models that support specific highest reasoning effort tiers
XHIGH_MODELS = ("gemini-4-neon", "gemini-4-hydrogen", "gemini-helium")
MAX_MODELS = ("claude", "glm", "gpt-6", "deepseek-v4")
NO_EFFORT_MODELS = ("gemma", "llama")
RESPONSES_MODELS = ("gpt-6",)

CACHE_MARK = "claude" in MODEL_LOWER
MAX_OUTPUT_TOKENS = int(os.environ.get("APEX_MAX_OUTPUT_TOKENS", "32000"))
COMPACT_AT_TOKENS = int(os.environ.get("APEX_COMPACT_AT_TOKENS", "100000"))
TOKEN_SOFT_CAP = int(os.environ.get("APEX_TOKEN_SOFT_CAP", "55000000"))
TOKEN_HARD_CAP = int(os.environ.get("APEX_TOKEN_HARD_CAP", "80000000"))
WORKER_MAX_TURNS = int(os.environ.get("APEX_WORKER_MAX_TURNS", "140"))
VERIFIER_MAX_TURNS = int(os.environ.get("APEX_VERIFIER_MAX_TURNS", "16"))
FIX_MAX_TURNS = int(os.environ.get("APEX_FIX_MAX_TURNS", "35"))
ENABLE_VERIFIER = os.environ.get("APEX_ENABLE_VERIFIER", "1") == "1"
MAX_FIX_ROUNDS = int(os.environ.get("APEX_MAX_FIX_ROUNDS", "1"))
ENABLE_VISION = os.environ.get("APEX_ENABLE_VISION", "1") == "1"
STREAM_TTFT_SEC = int(os.environ.get("APEX_STREAM_TTFT_SEC", "420"))
STREAM_IDLE_SEC = int(os.environ.get("APEX_STREAM_IDLE_SEC", "90"))

REQ_HIGH_EFFORT = os.environ.get("APEX_HIGH_EFFORT", "xhigh").strip().lower()
REQ_WORK_EFFORT = os.environ.get("APEX_WORK_EFFORT", "medium").strip().lower()
REQ_VERIFY_EFFORT = os.environ.get("APEX_VERIFY_EFFORT", "high").strip().lower()

TOOL_RESULT_CHARS = 28_000
DIRECT_MCP_CHARS = 36_000
MAX_TOOLS = 128
MAX_PARALLEL_READS = 4
MAX_IMAGE_BYTES = 4 * 1024 * 1024
FINISH_MARGIN_SEC = 180
VERIFIER_MIN_REMAINING_SEC = 300
VERIFIER_MIN_WORKER_TURNS = 3
VERIFIER_MIN_TOKEN_HEADROOM = 10_000_000
RETRY_WAITS = (5, 15, 30, 60, 120, 180, 240)
MIN_OUTPUT = 1024
UNREAD_KEEP = 600
CONTEXT_MARGIN = 1024

RESPONSES_ONLY = re.compile(
    r"/v1/responses|not supported.{0,80} in /v1/chat/completions"
)
CONTEXT_FULL = re.compile(
    r"context.?(length|window|size|limit)|maximum context|too many"
    r" tokens|prompt is too long|maximum prompt length"
    r"|(input|prompt|request|messages?)\b[^.]{0,40}(too long|exceed)"
    r"|exceed[^.]{0,40}(token|context)",
    re.I,
)
WINDOW_RE = re.compile(
    r"maximum context length (?:is |of )?(\d+)"
    r"|context (?:window|length|size)(?: limit)?(?: is| of)? (\d+)"
    r"|tokens? > (\d+) maximum|maximum number of tokens allowed \((\d+)\)"
    r"|maximum prompt length is (\d+)",
    re.I,
)
PROMPT_RE = re.compile(
    r"(\d+) input tokens|(\d+) in the messages|prompt is too long: (\d+)"
    r"|input token count \((\d+)\)|request contains (\d+) tokens",
    re.I,
)
UNSUPPORTED = re.compile(
    r"unsupported|unrecogni[sz]ed|unknown|not supported|does not support|not"
    r" (allowed|permitted)|extra (inputs|fields)|unexpected",
    re.I,
)
VISION_ERR = re.compile(
    r"image_url|multimodal|vision|does not support image|image input"
    r"|cannot read image|invalid content type",
    re.I,
)
UNFINISHED_INTENT_RE = re.compile(
    r"\b(let me (fix|make|update|correct|run|check|address|resolve|implement|write)"
    r"|i (need to|will|shall|'ll) (fix|make these fixes|update|correct|address|resolve|immediately)"
    r"|making these fixes now|fixing these now)\b",
    re.I,
)

CALL_FIELDS = {"index", "id", "type", "function"}
FUNCTION_FIELDS = {"name", "arguments"}
DELTA_FIELDS = {
    "role",
    "content",
    "tool_calls",
    "function_call",
    "refusal",
    "audio",
    "annotations",
    "reasoning_content",
    "reasoning",
}
BAD_REQUEST = frozenset({
    "invalid_request_error",
    "context_length_exceeded",
    "invalid_value",
    "invalid_prompt",
})
IMAGE_MIME = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}

client = openai.AsyncOpenAI(
    base_url=os.environ.get("MODEL_BASE_URL"),
    api_key=os.environ.get("MODEL_API_KEY") or "none",
    max_retries=0,
    timeout=900,
)


def map_effort(requested: str, model_name: str = MODEL) -> str | None:
  """Maps a desired effort tier to a valid parameter value for `model_name`."""
  m = model_name.lower()
  if any(x in m for x in NO_EFFORT_MODELS) or not requested:
    return None
  req = requested.lower()
  if any(x in m for x in XHIGH_MODELS):
    if req in ("max", "xhigh"):
      return "xhigh"
    if req in ("high", "medium", "low"):
      return req
    if req == "minimal" and "helium" in m:
      return "minimal"
    return "high"
  if "gemini-3.1-pro" in m:
    return "low" if req in ("low", "minimal") else "high"
  if "gemini" in m:
    if req in ("max", "xhigh", "high"):
      return "high"
    return "low" if req in ("low", "minimal") else "medium"
  if any(x in m for x in MAX_MODELS):
    if req in ("max", "xhigh"):
      return "max"
    if req in ("high", "medium", "low"):
      return req
    return "high"
  if "gpt-oss" in m:
    return "low" if req == "low" else ("medium" if req == "medium" else "high")
  return "high" if req in ("max", "xhigh") else req


# ---------------------------------------------------------------------------
# Engineering Prompts (Generalizable across all 4 PLE disciplines)
# ---------------------------------------------------------------------------

WORKER_SYSTEM = """You are a principal licensed professional engineer (PE) executing a complex engineering project \
inside an isolated Linux container (working directory: {workdir}; no internet access).{mcp}

Core Engineering Protocol (G=1 First, Then Optimize O', Strictly Pareto-Efficient):
1. **Exhaustive Active Corpus Sweep (Zero Skipped Specs)**: Zero-token pre-flight scripts have already written:
   - `/tmp/apex_corpus_digest.md` (full inventory separating ACTIVE vs `[ARCHIVED]` / superseded files)
   - `/tmp/apex_active_texts/` (extracted text/tables of all small/medium active PDF/DOCX/XLSX/TXT/CSV files)
   - `/tmp/apex_templates_schema.txt` (exact column headers, sheet names, formulas, and JSON keys of all templates)
   Before designing, read these pre-extracted files in 1-2 batch steps so you inspect **100% of active governing documents** \
(including transmittals, AHJ letters, peer review comments, schedules, vendor tables, and templates) with ZERO skipped \
files. NEVER cite `[ARCHIVED]` / superseded / other-building files as active governing rules.
2. **100% Atomic Hard-Constraint & Register Traceability (`G=1` Gate)**: Missing even ONE binding requirement in your \
design OR in a required Constraint Register causes `G=0` (register forfeit) and caps score. Do NOT collapse multiple \
requirements into vague high-level summary rows—decompose EVERY distinct numerical limit, code clause, material/vendor \
restriction, geometry/clearance rule, schedule/cost cap, and conflict resolution from EVERY active document into its \
own **atomic row** (one binding clause per row, citing exact active source doc & section; full projects typically have \
50–120+ atomic rows, 0 citations to `[ARCHIVED]` docs). Build `/tmp/requirements_ledger.json` first and verify 100% \
active-document coverage and exact template schema compliance.
3. **MCP World-App Completeness (When MCP Servers Present)**: Check ALL available MCP services (emails/threads/attachments, \
issue/case trackers, documents, spreadsheets, drawings) for late-arriving revisions, constraints, or instructions. If the \
task asks to close a case, open a work package, update a tracker, or send a reply, execute those MCP write/update actions \
explicitly and confirm their persisted state.
4. **Batch Code-Verified Physics, Unit-Scale & Geometry Optimization (`O'`)**: Never calculate by hand and avoid dozens of tiny \
one-line shell calls—combine parsing, physics simulation, code checks, and optimization into clean reusable Python scripts. \
Always run an explicit physical unit-scale sanity check (mm vs m, kPa vs Pa, kW vs W, ft vs in) confirming routed lengths, \
loads, volumes, and bounding boxes match physical facility scale (never 1000x unit errors). For 3D BIM/IFC or CAD models, \
verify with `ifcopenshell.geom.create_shape()` / geometry checks that every solid has positive non-zero volume and zero hard \
clashes. Once ALL hard constraints pass (`G=1`), programmatically optimize the objective (cost, zoning, sizing, routing) instead \
of stopping at an over-conservative uniform baseline.
5. **Single Atomic Build Script (`build_deliverables.py`) & Recalculated XLSX**: Generate ALL final deliverables from ONE \
atomic script so re-running it after any fix updates every file and archive cleanly (never a stale ZIP). For `.xlsx` \
deliverables containing formulas, ensure cached values are populated (recalculate via LibreOffice headless or write verified \
numeric values where templates expect evaluated cells, with ZERO `#REF!/#DIV/0!/#VALUE!/#NAME?/#N/A`).
6. **Final Answer**: When all deliverables are verified on disk (and any visual drawings/plots checked via `view_image` if \
helpful), reply WITHOUT calling a tool: list every deliverable path, exact verified numerical results with units, \
explicit `G=1` & governing-code basis, and clear decisions/actions taken. This summary is graded alongside your files."""

VERIFIER_SYSTEM = """You are an independent QA/QC Principal Engineer auditing another engineer's completed deliverables \
in a Linux container (working directory: {workdir}; no internet access). Do NOT modify any project deliverables.{mcp}

Your sole mission is to catch score-killing defects (`G=0` failures, missing register items, superseded doc citations, \
and numerical/format mismatches) BEFORE final submission:
1. **Deliverable & Format Integrity**: Confirm every required file exists at its exact path, ZIP internal layout matches \
the spec, JSON/CSV/DXF/IFC/DOCX/PDF parse cleanly, and XLSX sheets have ZERO formula errors (`#REF!/#DIV/0!/#VALUE!`).
2. **Document Authority, Atomic Granularity & Active-Doc Coverage Audit**: Inspect the pre-flight scan's `ARCHIVED-DOC \
CITATION CHECK` and `ACTIVE DOCS NOT CITED IN DELIVERABLES` list. Verify ZERO archived/superseded documents are cited as \
governing, and check every uncited active project file to catch missed binding constraints or overly coarse register rows \
that collapsed multiple distinct rules into one summary row.
3. **Independent Hard-Constraint, Unit-Scale & Geometry Re-Computation (`G=1`)**: Write one or two concise batch Python scripts \
to independently recompute governing capacities, deflections, clearances/clashes, load paths, anchorage/tie-downs, voltage drops, \
costs, physical unit-scale orders of magnitude (catch any mm/m or unit conversion errors), IFC solid volumes, and cross-file \
numerical agreement (templates, memos, drawings, JSON, summary).
4. **Strict Decision Format** (keep your audit focused so you finish well within your turn budget):
   - If ALL deliverables exist, parse cleanly, satisfy all hard constraints and register requirements, and match across \
files, reply with the single word `PASS` and nothing else.
   - Otherwise, reply with a concise numbered list of concrete defects (exact file path, violated constraint/check, \
expected vs. actual value, and required fix)."""

MCP_DIRECT = "\n\nTask MCP tools are exposed directly as functions named `<server>__<tool>`."

MCP_CATALOG = """

Task MCP servers are available (listed below). Use `mcp_find` to inspect schemas on demand, then `mcp_call` to run them:
{catalog}"""

CHECKPOINT_SUMMARY_PROMPT = """Context checkpoint: earlier conversation turns will now be compacted to preserve token \
budget and prefix cache efficiency. Produce a dense, factual Engineering State Ledger covering:
1. Required deliverables (exact paths, required formats, current disk status: created/verified/pending).
2. Governing hard constraints (`G=1`) and design objective (`O'`) extracted from the project files.
3. All verified numerical results, key parameters, units, and file/MCP findings discovered so far.
4. Errors already resolved (so you do not repeat them) and exact remaining steps to finish cleanly.
Be concrete and exact with paths and numbers."""


# ---------------------------------------------------------------------------
# Tool Definitions & Helpers
# ---------------------------------------------------------------------------

def make_tool(
    name: str, description: str, required: list[str], **properties: Any
) -> dict[str, Any]:
  return {
      "type": "function",
      "function": {
          "name": name,
          "description": description,
          "parameters": {
              "type": "object",
              "properties": properties,
              "required": required,
          },
      },
  }


CORE_TOOLS = [
    make_tool(
        "bash",
        "Run a bash command in the task container and return exit code and"
        " output. Each call runs in a fresh shell in workdir; only files"
        " persist. Keep output concise (filter/summarize large files in Python).",
        ["command"],
        command={"type": "string"},
        timeout_sec={
            "type": "integer",
            "description": "Timeout in seconds (default 120, max 600).",
        },
    ),
    make_tool(
        "read_file",
        "Read a UTF-8 text file from the task container (optionally line range).",
        ["path"],
        path={"type": "string"},
        start_line={"type": "integer", "description": "Optional 1-based start line."},
        end_line={"type": "integer", "description": "Optional 1-based end line."},
    ),
    make_tool(
        "write_file",
        "Create or overwrite a text file in the task container (creates parents).",
        ["path", "content"],
        path={"type": "string"},
        content={"type": "string"},
        append={"type": "boolean", "description": "Append instead of overwrite."},
    ),
    make_tool(
        "edit_file",
        "Replace exact text in a file (`old_text` must occur once unless replace_all).",
        ["path", "old_text", "new_text"],
        path={"type": "string"},
        old_text={"type": "string"},
        new_text={"type": "string"},
        replace_all={"type": "boolean"},
    ),
]

VISION_TOOL = make_tool(
    "view_image",
    "Inspect an image file (PNG/JPG/WEBP, <=4 MiB) inside the task container"
    " visually. Render PDF/CAD/plots to PNG first if needed.",
    ["path"],
    path={"type": "string"},
    note={"type": "string", "description": "Optional focus note for inspection."},
)

MCP_DISCOVERY_TOOLS = [
    make_tool(
        "mcp_find",
        "Search task MCP tools by name or keyword to inspect parameter schemas.",
        ["query"],
        query={"type": "string"},
    ),
    make_tool(
        "mcp_call",
        "Invoke a task MCP tool by exact listed name with JSON arguments.",
        ["tool", "arguments"],
        tool={"type": "string"},
        arguments={"type": "object"},
    ),
]


def clip(text: str, limit: int = TOOL_RESULT_CHARS) -> str:
  if len(text) <= limit:
    return text
  head = limit * 2 // 3
  return (
      f"{text[:head]}\n[... {len(text) - limit} chars omitted ...]\n"
      f"{text[-(limit - head):]}"
  )


def parse_arguments(call: dict[str, Any]) -> dict[str, Any] | str:
  def reject(constant: str) -> None:
    raise ValueError(f"{constant} is not valid JSON")

  try:
    args = json.loads(call["arguments"] or "{}", parse_constant=reject)
    if not isinstance(args, dict):
      raise ValueError("arguments must be a JSON object")
    call["arguments"] = (
        json.dumps(args, ensure_ascii=False)
        .encode("utf-8", "replace")
        .decode("utf-8")
    )
    return args
  except ValueError as exc:
    call["arguments"] = "{}"
    return f"error: invalid JSON arguments ({exc}); retry with valid JSON object"


def unique_name(name: str, taken: Any) -> str:
  candidate, n = name[:64], 1
  while candidate in taken:
    n += 1
    candidate = f"{name[:63 - len(str(n))]}_{n}"
  return candidate


def visible(text: str) -> str:
  return re.sub(r"<think>.*?(</think>|$)", "", text or "", flags=re.S).strip()


def extra_fields(part: Any, known: set[str]) -> dict[str, Any]:
  fields = getattr(part, "model_extra", None) or {}
  return {k: v for k, v in fields.items() if k not in known and v is not None}


def thinking_blocks(
    blocks: list[dict[str, Any]], new: list[Any]
) -> list[dict[str, Any]]:
  out = [dict(b) for b in blocks]
  for b in new:
    if not isinstance(b, dict):
      continue
    last = out[-1] if out else None
    if (
        last is None
        or last.get("signature")
        or last.get("data")
        or b.get("data")
        or last.get("type") != b.get("type")
    ):
      out.append(dict(b))
      continue
    last["thinking"] = (last.get("thinking") or "") + (b.get("thinking") or "")
    if b.get("signature"):
      last["signature"] = b["signature"]
  return out


def merged(old: Any, new: Any, key: str = "") -> Any:
  if key == "thinking_blocks" and isinstance(new, list):
    return thinking_blocks(old if isinstance(old, list) else [], new)
  if isinstance(old, dict) and isinstance(new, dict):
    return {**old, **{k: merged(old.get(k), v, k) for k, v in new.items()}}
  if isinstance(old, list) and isinstance(new, list):
    return old + new
  return new


def signed(block: Any) -> bool:
  return isinstance(block, dict) and bool(
      block.get("signature") or block.get("data")
  )


def drop_thinking(
    message: dict[str, Any], unless: Any = lambda block: False
) -> dict[str, Any]:
  if isinstance(message.get("thinking_blocks"), list):
    message["thinking_blocks"] = [
        b for b in message["thinking_blocks"] if unless(b)
    ]
  fields = message.get("provider_specific_fields")
  if isinstance(fields, dict) and isinstance(
      fields.get("thinking_blocks"), list
  ):
    message["provider_specific_fields"] = {
        **fields,
        "thinking_blocks": [b for b in fields["thinking_blocks"] if unless(b)],
    }
  return message


def marked(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
  """Adds ephemeral cache breakpoints on system prompt + latest turn for Claude."""
  if not CACHE_MARK or not messages:
    return messages
  out = list(messages)
  for i in {0, len(out) - 1}:
    m, content = out[i], out[i].get("content")
    if isinstance(content, str) and content:
      out[i] = {
          **m,
          "content": [{
              "type": "text",
              "text": content,
              "cache_control": {"type": "ephemeral"},
          }],
      }
    elif isinstance(content, list) and content:
      parts = [dict(p) if isinstance(p, dict) else p for p in content]
      if isinstance(parts[-1], dict):
        parts[-1]["cache_control"] = {"type": "ephemeral"}
      out[i] = {**m, "content": parts}
    else:
      out[i] = {**m, "cache_control": {"type": "ephemeral"}}
  return out


def strip_images(messages: list[dict[str, Any]]) -> bool:
  """Replaces any `image_url` blocks in `messages` with compact text placeholders."""
  changed = False
  for m in messages:
    content = m.get("content")
    if isinstance(content, list):
      new_parts = []
      had_img = False
      for part in content:
        if isinstance(part, dict) and part.get("type") == "image_url":
          had_img = True
          changed = True
        else:
          new_parts.append(part)
      if had_img:
        texts = [
            p.get("text", "")
            for p in new_parts
            if isinstance(p, dict) and p.get("type") == "text"
        ]
        m["content"] = (
            "\n".join(t for t in texts if t)
            + "\n[image attachment removed to preserve token/endpoint compatibility]"
        ).strip()
  return changed


def response_input(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
  items = []
  for m in messages:
    if m["role"] == "tool":
      items.append({
          "type": "function_call_output",
          "call_id": m["tool_call_id"],
          "output": m["content"],
      })
    elif m["role"] != "assistant":
      content = m["content"]
      if isinstance(content, list):
        converted = []
        for p in content:
          if isinstance(p, dict) and p.get("type") == "text":
            converted.append({"type": "input_text", "text": p.get("text", "")})
          elif isinstance(p, dict) and p.get("type") == "image_url":
            url = (p.get("image_url") or {}).get("url", "")
            if url:
              converted.append({"type": "input_image", "image_url": url})
        items.append({"role": m["role"], "content": converted})
      else:
        items.append({"role": m["role"], "content": content})
    elif "output_items" in m:
      calls = iter(m.get("tool_calls") or [])
      for item in m["output_items"]:
        call = None
        if item.get("type") == "function_call":
          call = next(calls, None)
        if call:
          item = {
              **item,
              "call_id": call["id"],
              "name": call["function"]["name"],
              "arguments": call["function"]["arguments"],
          }
        items.append(item)
    else:
      if m.get("content"):
        items.append({"role": "assistant", "content": m["content"]})
      items += [
          {
              "type": "function_call",
              "call_id": c["id"],
              "name": c["function"]["name"],
              "arguments": c["function"]["arguments"],
          }
          for c in m.get("tool_calls") or []
      ]
  return items


def chat_usage(usage: Any) -> Any:
  if usage is None:
    return None
  details = getattr(usage, "input_tokens_details", None)
  return types.SimpleNamespace(
      prompt_tokens=usage.input_tokens or 0,
      completion_tokens=usage.output_tokens or 0,
      prompt_tokens_details=types.SimpleNamespace(
          cached_tokens=getattr(details, "cached_tokens", 0) or 0
      ),
  )


# ---------------------------------------------------------------------------
# Token & Cost Ledger (Stage 2 100M Token Cap Guard)
# ---------------------------------------------------------------------------

class TokenCostLedger:
  """Tracks cumulative tokens (including cached reads) and estimated USD cost."""

  def __init__(self, model_name: str):
    self.model_name = model_name
    self.total_input = 0
    self.total_cached = 0
    self.total_output = 0
    self.calls = 0

  @property
  def total_tokens(self) -> int:
    # Per FAQ 771070: cached input tokens count toward the 100M per-task cap.
    return self.total_input + self.total_output

  def add(self, prompt_tokens: int, completion_tokens: int, cached_tokens: int) -> None:
    self.calls += 1
    self.total_input += max(0, prompt_tokens)
    self.total_cached += max(0, min(cached_tokens, prompt_tokens))
    self.total_output += max(0, completion_tokens)

  def estimated_cost_usd(self) -> float:
    m = self.model_name.lower()
    in_p, out_p, cache_p = (3.00, 15.00, 0.15)
    for key, prices in LOCKED_PRICING.items():
      if key in m:
        in_p, out_p, cache_p = prices
        break
    uncached = max(0, self.total_input - self.total_cached)
    return (
        uncached * in_p + self.total_cached * cache_p + self.total_output * out_p
    ) / 1_000_000.0

  def soft_exceeded(self) -> bool:
    return self.total_tokens >= TOKEN_SOFT_CAP

  def hard_exceeded(self) -> bool:
    return self.total_tokens >= TOKEN_HARD_CAP

  def headroom(self) -> int:
    return max(0, TOKEN_HARD_CAP - self.total_tokens)

  def status_tag(self) -> str:
    pct = 100.0 * self.total_tokens / max(1, TOKEN_HARD_CAP)
    return (
        f"tokens={self.total_tokens/1e6:.2f}M/{TOKEN_HARD_CAP/1e6:.0f}M"
        f" ({pct:.0f}%), est_cost=${self.estimated_cost_usd():.2f}"
    )


# ---------------------------------------------------------------------------
# MCP & Stream Reply Objects
# ---------------------------------------------------------------------------

class MCPServer(taskbridge.MCPClient):
  def __init__(self, session: taskbridge.Session, spec: dict[str, Any]):
    super().__init__(session, spec["url"], client="apex-ple")
    self.name = spec["name"]
    self.tools: list[dict[str, Any]] = []

  async def start(self) -> None:
    await self.initialize()
    self.tools = await self.list_tools()

  async def call(self, name: str, arguments: dict[str, Any]) -> str:
    result = await self.call_tool(name, arguments)
    parts = []
    content = (
        result.get("content") if isinstance(result.get("content"), list) else []
    )
    for item in content:
      kind = item.get("type") if isinstance(item, dict) else None
      if kind == "text":
        parts.append(str(item.get("text", "")))
      elif kind == "resource":
        parts.append(json.dumps(item.get("resource"))[:TOOL_RESULT_CHARS])
      elif kind == "resource_link":
        parts.append(json.dumps(item)[:TOOL_RESULT_CHARS])
      else:
        parts.append(f"[{kind or 'unknown'} content not shown]")
    if not parts and result.get("structuredContent") is not None:
      parts.append(json.dumps(result["structuredContent"]))
    text = "\n".join(parts) or "(no content)"
    return f"error: {text}" if result.get("isError") else text


class Reply:
  def __init__(self) -> None:
    self.text, self.reasoning, self.calls, self.usage, self.finish = (
        "",
        "",
        {},
        None,
        None,
    )
    self.extra: dict[str, Any] = {}
    self._by_index: dict[int, int] = {}
    self._by_id: dict[str, int] = {}
    self._last: int | None = None

  def add_call(self, part: Any) -> None:
    index = getattr(part, "index", None)
    call_id = getattr(part, "id", None) or ""
    function = getattr(part, "function", None)
    name = (getattr(function, "name", None) or "") if function else ""
    key = self._by_index.get(index) if index is not None else None
    if (
        key is not None
        and call_id
        and self.calls[key]["id"] not in ("", call_id)
    ):
      key = None
    if (
        key is not None
        and not call_id
        and name
        and self._another_call(self.calls[key], name)
    ):
      key = None
    if key is None and call_id:
      key = self._by_id.get(call_id)
    if (
        key is None
        and index is None
        and not call_id
        and self._last is not None
        and not (name and self._another_call(self.calls[self._last], name))
    ):
      key = self._last
    if key is None:
      key = len(self.calls)
      self.calls[key] = {
          "id": "",
          "name": "",
          "arguments": "",
          "extra": {},
          "function_extra": {},
      }
    if index is not None:
      self._by_index[index] = key
    if call_id:
      self._by_id[call_id] = key
    call = self.calls[key]
    call["id"] = call["id"] or call_id
    call["name"] = call["name"] or name
    call["arguments"] += (
        (getattr(function, "arguments", None) or "") if function else ""
    )
    call["extra"] = merged(call["extra"], extra_fields(part, CALL_FIELDS))
    if function:
      call["function_extra"] = merged(
          call["function_extra"], extra_fields(function, FUNCTION_FIELDS)
      )
    self._last = key

  @staticmethod
  def _another_call(call: dict[str, Any], name: str) -> bool:
    if not call["name"]:
      return False
    if name != call["name"]:
      return True
    try:
      return isinstance(json.loads(call["arguments"]), dict)
    except ValueError:
      return False

  def message(self) -> dict[str, Any]:
    message: dict[str, Any] = {
        **self.extra,
        "role": "assistant",
        "content": self.text or None,
    }
    if self.calls:
      message["tool_calls"] = [
          {
              **c["extra"],
              "id": c["id"],
              "type": "function",
              "function": {
                  **c["function_extra"],
                  "name": c["name"],
                  "arguments": c["arguments"],
              },
          }
          for c in self.calls.values()
      ]
    if self.reasoning:
      message["reasoning_content"] = self.reasoning
    return drop_thinking(message, unless=signed)


class OutOfTime(Exception):
  pass


class CutOff(asyncio.TimeoutError):
  pass


class StreamBadRequest(openai.OpenAIError):
  pass


class StreamCut(openai.OpenAIError):
  pass


def stream_error(error: Any) -> openai.OpenAIError:
  def field(name: str) -> Any:
    return error.get(name) if isinstance(error, dict) else getattr(error, name, None)

  message = str(field("message") or "")
  named = {field("type"), field("code")} & BAD_REQUEST
  if named or CONTEXT_FULL.search(message):
    return StreamBadRequest(message)
  return StreamCut(f"stream error: {message}")


# ---------------------------------------------------------------------------
# Shared Container Tool Runtime
# ---------------------------------------------------------------------------

class ContainerRuntime:
  """Executes file, shell, vision, and MCP tools inside the task container."""

  def __init__(self, session: taskbridge.Session):
    self.session = session
    self.mcp: dict[str, tuple[MCPServer, dict[str, Any]]] = {}
    self.direct_mcp_tools: list[dict[str, Any]] = []
    self.use_mcp_discovery = False
    self.mcp_prompt_section = ""
    self.vision_supported = ENABLE_VISION
    self.finish_margin = FINISH_MARGIN_SEC

  async def connect_mcp(self) -> str:
    for spec in self.session.mcp_servers:
      server = MCPServer(self.session, spec)
      try:
        await server.start()
      except (taskbridge.TaskError, RuntimeError, ValueError) as exc:
        await self.session.log(f"MCP server {server.name} unavailable: {exc}")
        continue
      for t in server.tools:
        name = re.sub(r"[^A-Za-z0-9_-]", "_", f"{server.name}__{t['name']}")
        self.mcp[unique_name(name, self.mcp)] = (server, t)
      await self.session.log(
          f"MCP server {server.name}: {len(server.tools)} tools"
      )
    if not self.mcp:
      self.mcp_prompt_section = ""
      return ""
    functions = [
        {
            "type": "function",
            "function": {
                "name": name,
                "description": (t.get("description") or t["name"])[:1024],
                "parameters": (
                    {
                        k: v
                        for k, v in (t.get("inputSchema") or {}).items()
                        if k != "$schema"
                    }
                    or {"type": "object", "properties": {}}
                ),
            },
        }
        for name, (_, t) in self.mcp.items()
    ]
    if (
        len(json.dumps(functions)) <= DIRECT_MCP_CHARS
        and len(CORE_TOOLS) + 1 + len(functions) <= MAX_TOOLS
    ):
      self.direct_mcp_tools = functions
      self.use_mcp_discovery = False
      self.mcp_prompt_section = MCP_DIRECT
      return self.mcp_prompt_section
    self.use_mcp_discovery = True
    servers: dict[str, list[str]] = {}
    for name, (server, _) in self.mcp.items():
      servers.setdefault(server.name, []).append(name)
    self.mcp_prompt_section = MCP_CATALOG.format(
        catalog="\n".join(
            f"{s}: {', '.join(names)}" for s, names in servers.items()
        )
    )
    return self.mcp_prompt_section

  def build_toolset(self, read_only: bool = False) -> list[dict[str, Any]]:
    tools = [CORE_TOOLS[0], CORE_TOOLS[1]] if read_only else list(CORE_TOOLS)
    if self.vision_supported:
      tools.append(VISION_TOOL)
    if self.direct_mcp_tools:
      tools.extend(self.direct_mcp_tools)
    elif self.use_mcp_discovery:
      tools.extend(MCP_DISCOVERY_TOOLS)
    return tools

  async def zero_token_recon(self) -> str:
    """Runs one fast, zero-LLM-token corpus indexer & toolchain inventory.

    Writes full active/archived document digest to `/tmp/apex_corpus_digest.md`
    inside the task container so the agent never misses hidden binding specs or
    accidentally cites archived/superseded files.
    """
    recon_py = r"""
import importlib.util as u, json, os, pathlib, re, shutil

ARCHIVE_RE = re.compile(r'(90_archive|/archive/|superseded|obsolete|rev0\b|_old\b|deprecated)', re.I)
roots = [p for p in [pathlib.Path('/app/files'), pathlib.Path('/app/output'), pathlib.Path('/filesystem'), pathlib.Path('/app')] if p.exists()]
seen = set()
init_snap = {}
active_files, archived_files, lib_files = [], [], []
for root in roots:
    for p in sorted(root.rglob('*')):
        if not p.is_file() or p.name.startswith('.') or '/.' in str(p):
            continue
        rp = str(p.resolve())
        if rp in seen:
            continue
        seen.add(rp)
        sp = str(p)
        try:
            st = p.stat()
            init_snap[sp] = [st.st_size, st.st_mtime_ns]
        except OSError:
            pass
        if '/library/' in sp.lower():
            lib_files.append(p)
        elif ARCHIVE_RE.search(sp):
            archived_files.append(p)
        else:
            active_files.append(p)
try:
    pathlib.Path('/tmp/apex_initial_files.json').write_text(json.dumps(init_snap), encoding='utf-8')
except Exception:
    pass

def quick_meta(p: pathlib.Path) -> str:
    sz = p.stat().st_size
    ext = p.suffix.lower()
    extra = ""
    try:
        if ext == '.xlsx' and sz < 5_000_000:
            import openpyxl
            wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
            extra = f" sheets={wb.sheetnames}"
            wb.close()
        elif ext == '.pdf' and sz < 8_000_000:
            try:
                import pypdf
                rd = pypdf.PdfReader(str(p))
                first = (rd.pages[0].extract_text() or '').replace('\n', ' ')[:140] if rd.pages else ''
                extra = f" pages={len(rd.pages)} head={first!r}"
            except Exception:
                pass
        elif ext == '.docx' and sz < 3_000_000:
            try:
                import docx
                d = docx.Document(str(p))
                first = ' '.join(par.text.strip() for par in d.paragraphs[:4] if par.text.strip())[:140]
                extra = f" paras={len(d.paragraphs)} tables={len(d.tables)} head={first!r}"
            except Exception:
                pass
        elif ext in ('.txt', '.md', '.csv', '.json') and sz < 500_000:
            first = p.read_text(encoding='utf-8', errors='ignore').replace('\n', ' ')[:140]
            extra = f" head={first!r}"
    except Exception:
        pass
    return f"{p} ({sz}B){extra}"

digest = []
digest.append("# APEX-PLE Zero-Token Document Corpus Digest")
digest.append(f"\n## ACTIVE PROJECT FILES ({len(active_files)} files — MUST inspect 100% for binding constraints):")
for p in active_files[:120]:
    digest.append("- " + quick_meta(p))
digest.append(f"\n## ARCHIVED / SUPERSEDED FILES ({len(archived_files)} files — DO NOT cite as governing requirements):")
for p in archived_files[:60]:
    digest.append("- [ARCHIVED] " + str(p) + f" ({p.stat().st_size}B)")
digest.append(f"\n## REFERENCE LIBRARY CODES ({len(lib_files)} files — query targeted sections via Python):")
for p in lib_files[:40]:
    digest.append("- " + str(p) + f" ({p.stat().st_size}B)")

pkgs = ['numpy','scipy','pandas','openpyxl','docx','pypdf','fitz','pdfplumber','ifcopenshell','ezdxf','ortools','matplotlib','PIL','sympy']
installed = [k for k in pkgs if u.find_spec(k)]
cli = [t for t in ('pdftoppm','libreoffice','soffice','unzip','zip') if shutil.which(t)]
digest.append(f"\n## TOOLCHAIN\n- Python pkgs: {installed}\n- CLI tools: {cli}")

out_text = "\n".join(digest)
pathlib.Path('/tmp/apex_corpus_digest.md').write_text(out_text, encoding='utf-8')

# Zero-token full text extraction of small/medium active docs (<400KB) & template schemas
out_dir = pathlib.Path('/tmp/apex_active_texts')
out_dir.mkdir(exist_ok=True)
extracted_idx = []
tmpl_lines = ["# APEX-PLE Template Schemas"]

def extract_full(p: pathlib.Path) -> str:
    ext = p.suffix.lower()
    if ext in ('.txt', '.md', '.csv', '.json', '.yaml', '.yml', '.xml', '.py'):
        return p.read_text(encoding='utf-8', errors='ignore')
    if ext == '.pdf':
        try:
            import pypdf
            rd = pypdf.PdfReader(str(p))
            return "\n\n".join(f"[Page {i+1}]\n{(pg.extract_text() or '')}" for i, pg in enumerate(rd.pages[:25]))
        except Exception:
            try:
                import fitz
                doc = fitz.open(str(p))
                return "\n\n".join(f"[Page {i+1}]\n{doc[i].get_text()}" for i in range(min(25, doc.page_count)))
            except Exception:
                return ""
    if ext == '.docx':
        try:
            import docx
            d = docx.Document(str(p))
            parts = [par.text for par in d.paragraphs if par.text.strip()]
            for ti, tb in enumerate(d.tables[:20]):
                rows = [" | ".join(c.text.strip().replace('\n', ' ') for c in r.cells) for r in tb.rows[:60]]
                parts.append(f"[Table {ti+1}]\n" + "\n".join(rows))
            return "\n".join(parts)
        except Exception:
            return ""
    if ext == '.xlsx':
        try:
            import openpyxl
            wb_val = openpyxl.load_workbook(p, read_only=True, data_only=True)
            parts = []
            for name in wb_val.sheetnames:
                ws = wb_val[name]
                rows = []
                for ri, row in enumerate(ws.iter_rows(values_only=True), 1):
                    if ri > 120:
                        rows.append("... (truncated >120 rows)")
                        break
                    if any(v is not None and str(v).strip() for v in row):
                        rows.append(f"R{ri}: " + " | ".join("" if v is None else str(v)[:80] for v in row[:20]))
                parts.append(f"[Sheet: {name}]\n" + "\n".join(rows))
            wb_val.close()
            return "\n\n".join(parts)
        except Exception:
            return ""
    return ""

for idx, p in enumerate(active_files[:80], 1):
    sz = p.stat().st_size
    if sz > 600_000 or p.suffix.lower() in ('.ifc', '.dxf', '.png', '.jpg', '.jpeg', '.zip', '.dwg'):
        continue
    try:
        txt = extract_full(p).strip()
        if txt:
            safe = re.sub(r'[^A-Za-z0-9_.-]+', '_', p.name)[:60]
            dst = out_dir / f"{idx:02d}_{safe}.txt"
            dst.write_text(f"SOURCE: {p}\n{'='*60}\n{txt[:35000]}\n", encoding='utf-8')
            extracted_idx.append(f"{dst} <- {p.name} ({len(txt)} chars)")
            if '/templates/' in str(p).lower() or 'template' in p.name.lower():
                tmpl_lines.append(f"\n## TEMPLATE: {p}\n{txt[:4500]}")
    except Exception:
        pass

pathlib.Path('/tmp/apex_templates_schema.txt').write_text("\n".join(tmpl_lines), encoding='utf-8')
print(out_text)
print(f"\n## PRE-EXTRACTED ACTIVE TEXTS ({len(extracted_idx)} files in /tmp/apex_active_texts/, templates in /tmp/apex_templates_schema.txt):")
for line in extracted_idx[:50]:
    print("- " + line)
"""
    try:
      res = await self.session.exec(
          f"python3 - <<'APEX_RECON_EOF'\n{recon_py}\nAPEX_RECON_EOF", 45
      )
      out = (res.get("output") or "").strip()
      return clip(out, 10000)
    except Exception as exc:
      await self.session.log(f"recon skipped: {exc}")
      return ""

  async def deliverable_preflight_probe(self) -> str:
    """Runs zero-token QA scan: deliverables, ZIP freshness, XLSX errors, and archive leaks."""
    probe_py = r"""
import os, pathlib, re, zipfile, json
ARCHIVE_RE = re.compile(r'(90_archive|/archive/|superseded|obsolete|rev0\b)', re.I)
roots = [p for p in [pathlib.Path('/app/output'), pathlib.Path('/app/files'), pathlib.Path('/filesystem')] if p.exists()]
outputs = []
archive_tokens = set()
newest_src_mtime = 0.0
newest_src_path = ""
for r in roots:
    for p in r.rglob('*'):
        if not p.is_file() or p.name == '.keep':
            continue
        sp = str(p)
        if ARCHIVE_RE.search(sp):
            # Capture document ID prefixes like WM-2026-09 or GEO-2019-118 from archived filenames
            m = re.match(r'^([A-Z]{2,6}[-_][A-Z0-9]{2,6}[-_][A-Z0-9]{1,6})', p.stem)
            if m:
                archive_tokens.add(m.group(1))
            archive_tokens.add(p.stem)
        if any(seg in sp.lower() for seg in ('/output/', '/submission/', 'submission.zip', 'model.ifc', 'solution.py')):
            outputs.append(p)
            if p.suffix.lower() != '.zip':
                mt = p.stat().st_mtime
                if mt > newest_src_mtime:
                    newest_src_mtime, newest_src_path = mt, sp

outputs = sorted(set(outputs))[:40]
print('=== DELIVERABLE CANDIDATES ===')
stale_alerts = []
for p in outputs:
    print(f'  {p} ({p.stat().st_size} bytes)')
    if p.suffix.lower() == '.zip':
        zmt = p.stat().st_mtime
        if newest_src_mtime > zmt + 2.0:
            stale_alerts.append(f"STALE_ZIP: {p} is older than {newest_src_path} by {newest_src_mtime - zmt:.0f}s!")
        try:
            with zipfile.ZipFile(p) as zf:
                print('    zip entries:', [(i.filename, i.file_size) for i in zf.infolist()[:30]])
        except Exception as e:
            print('    ZIP_ERROR:', e)
    elif p.suffix.lower() == '.json':
        try:
            json.loads(p.read_text(encoding='utf-8'))
            print('    json: VALID')
        except Exception as e:
            print('    JSON_ERROR:', e)

if stale_alerts:
    print('=== STALE BUILD ALERTS ===', stale_alerts)

# Collect active project document stems to audit zero-citation coverage gaps
active_doc_tokens = []
for r in roots:
    for p in sorted(r.rglob('*')):
        if not p.is_file() or p.name == '.keep' or p.name.startswith('.'):
            continue
        sp = str(p)
        low = sp.lower()
        if '/library/' in low or '/output/' in low or '/submission/' in low or '/templates/' in low or ARCHIVE_RE.search(sp):
            continue
        if p.suffix.lower() in ('.pdf', '.docx', '.xlsx', '.csv', '.txt', '.md'):
            m = re.match(r'^([A-Z]{2,6}[-_][A-Z0-9]{1,8}(?:[-_][A-Z0-9]{1,6})?)', p.stem)
            active_doc_tokens.append((p.name, m.group(1) if m else p.stem[:24]))

# Scan generated XLSX/CSV/JSON/MD for formula errors, uncached formula None values, archived-doc citations, and active-doc coverage
xlsx_errs, uncached_formulas, arch_leaks = [], [], []
corpus_blob = []
check_tokens = sorted(t for t in archive_tokens if len(t) >= 6)[:30]
try:
    import openpyxl
    for p in outputs:
        if p.suffix.lower() == '.xlsx':
            try:
                wb_v = openpyxl.load_workbook(p, data_only=True)
                wb_f = openpyxl.load_workbook(p, data_only=False)
                for name in wb_v.sheetnames:
                    ws_v, ws_f = wb_v[name], wb_f[name]
                    rows_v = list(ws_v.iter_rows(values_only=True))
                    rows_f = list(ws_f.iter_rows(values_only=True))
                    non_empty = sum(1 for row in rows_v if any(c is not None and str(c).strip() for c in row))
                    if 'register' in p.name.lower() or 'constraint' in name.lower():
                        print(f'  [REGISTER] {p.name}::{name} non_empty_rows={non_empty}')
                    for ri, (rv, rf) in enumerate(zip(rows_v, rows_f), 1):
                        for ci, (vv, vf) in enumerate(zip(rv, rf), 1):
                            if isinstance(vf, str) and vf.startswith('=') and vv is None:
                                uncached_formulas.append((p.name, name, f"R{ri}C{ci}", vf[:40]))
                            if isinstance(vv, str):
                                corpus_blob.append(vv)
                                if vv.startswith('#') and any(t in vv for t in ('#REF!','#DIV/0!','#VALUE!','#NAME?','#N/A','#NUM!')):
                                    xlsx_errs.append((p.name, name, vv))
                                for tok in check_tokens:
                                    if tok in vv:
                                        arch_leaks.append((p.name, name, tok))
                wb_v.close(); wb_f.close()
            except Exception as e:
                xlsx_errs.append((p.name, 'LOAD', str(e)))
except Exception:
    pass
for p in outputs:
    if p.suffix.lower() in ('.csv', '.json', '.md', '.txt') and p.stat().st_size < 2_000_000:
        txt = p.read_text(encoding='utf-8', errors='ignore')
        corpus_blob.append(txt)
        for tok in check_tokens:
            if tok in txt:
                arch_leaks.append((p.name, 'text', tok))

joined_blob = "\n".join(corpus_blob)
uncited_active = [fname for fname, tok in active_doc_tokens if tok not in joined_blob and fname not in joined_blob][:25]

print('=== XLSX FORMULA ERRORS ===', 'CLEAN' if not xlsx_errs else xlsx_errs[:20])
print('=== UNCACHED XLSX FORMULAS (data_only=None!) ===', 'CLEAN' if not uncached_formulas else f"{len(uncached_formulas)} cells, sample={uncached_formulas[:10]}")
print('=== ARCHIVED-DOC CITATION CHECK ===', 'CLEAN' if not arch_leaks else sorted(set(arch_leaks))[:20])
if active_doc_tokens:
    print(f'=== ACTIVE DOCS NOT CITED IN DELIVERABLES ({len(uncited_active)}/{len(active_doc_tokens)}) ===', uncited_active)

# Zero-token 3D BIM/IFC geometric volume & bounding-box sanity check
ifc_files = [p for p in outputs if p.suffix.lower() == '.ifc']
if ifc_files:
    try:
        import ifcopenshell, ifcopenshell.geom
        settings = ifcopenshell.geom.settings()
        for ip in ifc_files[:4]:
            model = ifcopenshell.open(str(ip))
            prods = [e for e in model.by_type('IfcProduct') if getattr(e, 'Representation', None)]
            zero_vol, ok_cnt = [], 0
            for e in prods[:60]:
                try:
                    shape = ifcopenshell.geom.create_shape(settings, e)
                    verts = shape.geometry.verts
                    faces = shape.geometry.faces
                    if not verts or not faces:
                        zero_vol.append(f"{e.is_a()}:{getattr(e,'Name',e.GlobalId)}(empty)")
                        continue
                    xs, ys, zs = verts[0::3], verts[1::3], verts[2::3]
                    vol_box = (max(xs)-min(xs)) * (max(ys)-min(ys)) * (max(zs)-min(zs))
                    if vol_box <= 1e-9:
                        zero_vol.append(f"{e.is_a()}:{getattr(e,'Name',e.GlobalId)}(zero_volume)")
                    else:
                        ok_cnt += 1
                except Exception as ge:
                    zero_vol.append(f"{e.is_a()}:{getattr(e,'Name',e.GlobalId)}({type(ge).__name__})")
            print(f'=== IFC GEOMETRY AUDIT ({ip.name}) === ok={ok_cnt}/{len(prods[:60])} issues={zero_vol[:15]}')
    except Exception as ie:
        print(f'=== IFC GEOMETRY AUDIT === skipped ({ie})')
"""
    try:
      res = await self.session.exec(
          f"python3 - <<'APEX_PROBE_EOF'\n{probe_py}\nAPEX_PROBE_EOF", 25
      )
      return clip((res.get("output") or "").strip(), 6500)
    except Exception as exc:
      await self.session.log(f"preflight probe skipped: {exc}")
      return ""

  async def snapshot_deliverables(self, label: str = "preflight") -> None:
    """Backs up current deliverables & integrity metadata before a fix round."""
    snap_py = r"""
import json, pathlib, shutil, zipfile
dst = pathlib.Path('/tmp/apex_prefix_backup')
if dst.exists():
    shutil.rmtree(dst, ignore_errors=True)
dst.mkdir(parents=True, exist_ok=True)
init_path = pathlib.Path('/tmp/apex_initial_files.json')
init_snap = json.loads(init_path.read_text(encoding='utf-8')) if init_path.exists() else {}
roots = [p for p in [pathlib.Path('/app/output'), pathlib.Path('/app/files'), pathlib.Path('/filesystem')] if p.exists()]
DELIV_EXT = {'.zip', '.xlsx', '.xls', '.docx', '.pdf', '.csv', '.json', '.ifc', '.dxf', '.md', '.txt', '.html', '.pptx', '.png', '.svg'}
manifest = {}
for r in roots:
    for p in r.rglob('*'):
        if not p.is_file() or p.name == '.keep' or p.name.startswith('.'):
            continue
        sp = str(p)
        st = p.stat()
        if st.st_size == 0 or st.st_size > 50_000_000:
            continue
        in_deliv_dir = any(seg in sp.lower() for seg in ('/output/', '/submission/', 'submission.zip', 'model.ifc', 'solution.py'))
        changed = (sp not in init_snap) or (init_snap[sp] != [st.st_size, st.st_mtime_ns])
        if not (in_deliv_dir or (changed and p.suffix.lower() in DELIV_EXT)):
            continue
        rel = sp.lstrip('/')
        target = dst / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, target)
        meta = {'size': st.st_size, 'ext': p.suffix.lower(), 'zip_count': None}
        if p.suffix.lower() == '.zip':
            try:
                with zipfile.ZipFile(p) as zf:
                    if zf.testzip() is None:
                        meta['zip_count'] = len(zf.namelist())
            except Exception:
                pass
        manifest[sp] = meta
pathlib.Path('/tmp/apex_prefix_manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
print(f'snapshot_copied={len(manifest)}')
"""
    try:
      res = await self.session.exec(
          f"python3 - <<'APEX_SNAP_EOF'\n{snap_py}\nAPEX_SNAP_EOF", 25
      )
      await self.session.log(f"[{label}] {(res.get('output') or '').strip()}")
    except Exception as exc:
      await self.session.log(f"[{label}] snapshot skipped: {exc}")

  async def verify_or_restore_deliverables(self, label: str = "post-fix") -> None:
    """Restores any deliverable that became missing, empty, or corrupt during a fix round."""
    check_py = r"""
import json, pathlib, shutil, zipfile
mpath = pathlib.Path('/tmp/apex_prefix_manifest.json')
broot = pathlib.Path('/tmp/apex_prefix_backup')
if not mpath.exists() or not broot.exists():
    print('restore_check=no_snapshot')
    raise SystemExit(0)
manifest = json.loads(mpath.read_text(encoding='utf-8'))
restored = []
for sp, meta in manifest.items():
    p = pathlib.Path(sp)
    bak = broot / sp.lstrip('/')
    if not bak.exists():
        continue
    broken = False
    if not p.exists() or p.stat().st_size == 0:
        broken = True
    elif meta.get('ext') == '.zip' and meta.get('zip_count'):
        try:
            with zipfile.ZipFile(p) as zf:
                if zf.testzip() is not None or len(zf.namelist()) == 0:
                    broken = True
        except Exception:
            broken = True
    elif meta.get('ext') == '.json':
        try:
            json.loads(p.read_text(encoding='utf-8'))
        except Exception:
            broken = True
    elif meta.get('ext') == '.xlsx':
        try:
            import openpyxl
            wb = openpyxl.load_workbook(p, read_only=True)
            wb.close()
        except Exception:
            broken = True
    if broken:
        p.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(bak, p)
        restored.append(sp)
print(f'checked={len(manifest)} restored={len(restored)} files={restored[:5]}')
"""
    try:
      res = await self.session.exec(
          f"python3 - <<'APEX_RESTORE_EOF'\n{check_py}\nAPEX_RESTORE_EOF", 25
      )
      await self.session.log(f"[{label}] {(res.get('output') or '').strip()}")
    except Exception as exc:
      await self.session.log(f"[{label}] restore check skipped: {exc}")

  async def has_deliverable_files(self) -> bool:
    """Zero-token check for whether any deliverable exists or was newly written/modified."""
    chk_py = r"""
import json, pathlib
init_path = pathlib.Path('/tmp/apex_initial_files.json')
init_snap = json.loads(init_path.read_text(encoding='utf-8')) if init_path.exists() else {}
roots = [p for p in [pathlib.Path('/app/output'), pathlib.Path('/app/files'), pathlib.Path('/filesystem')] if p.exists()]
DELIV_EXT = {'.zip', '.xlsx', '.xls', '.docx', '.pdf', '.csv', '.json', '.ifc', '.dxf', '.md', '.txt', '.html', '.pptx', '.png', '.svg'}
found = 0
for r in roots:
    for p in r.rglob('*'):
        if not p.is_file() or p.name == '.keep' or p.name.startswith('.'):
            continue
        st = p.stat()
        if st.st_size == 0:
            continue
        sp = str(p)
        low = sp.lower()
        if any(seg in low for seg in ('/output/', '/submission/', 'submission.zip', 'model.ifc', 'solution.py')):
            found += 1
            break
        changed = (sp not in init_snap) or (init_snap[sp] != [st.st_size, st.st_mtime_ns])
        if changed and p.suffix.lower() in DELIV_EXT:
            found += 1
            break
    if found:
        break
print(found)
"""
    try:
      res = await self.session.exec(
          f"python3 - <<'APEX_CHK_EOF'\n{chk_py}\nAPEX_CHK_EOF", 15
      )
      return int((res.get("output") or "0").strip().splitlines()[-1]) > 0
    except Exception:
      return True
  def path(self, path: str) -> str:
    return (
        path
        if path.startswith("/")
        else posixpath.join(self.session.workdir, path)
    )

  def find_mcp(self, query: str) -> str:
    words = [w for w in re.split(r"[^a-z0-9]+", query.lower()) if w]

    def score(item: tuple[str, tuple[MCPServer, dict[str, Any]]]) -> int:
      name, (_, t) = item
      text = f"{name} {t.get('description') or ''}".lower()
      return (
          (query == name) * 100
          + sum(w in name.lower() for w in words) * 3
          + sum(w in text for w in words)
      )

    best = [
        item
        for item in sorted(self.mcp.items(), key=score, reverse=True)[:8]
        if score(item) > 0
    ]
    if not best:
      return f"no tool matches {query!r}; check server list in system prompt"
    found = [
        f"{name}: {(t.get('description') or '')[:400]}\nparameters:"
        f" {json.dumps(t.get('inputSchema') or {})}"
        for name, (_, t) in best
    ]
    while len(found) > 1 and len("\n\n".join(found)) > TOOL_RESULT_CHARS:
      found.pop()
    return "\n\n".join(found)

  async def bash(self, command: str, timeout_sec: int = 120) -> str:
    cap = int(self.session.limits.get("exec_timeout_sec") or 600)
    left = self.session.time_left()
    if left is not None:
      cap = min(cap, max(1, int(left - self.finish_margin)))
    res = await self.session.exec(
        command, taskbridge.positive_int(timeout_sec, 120, cap)
    )
    note = " (timed out)" if res.get("timed_out") else ""
    return f"exit code {res['exit_code']}{note}\n{res['output'] or '(no output)'}"

  async def read_file(
      self, path: str, start_line: int | None = None, end_line: int | None = None
  ) -> str:
    data = await self.session.read_file(self.path(path))
    if b"\0" in data[:8192]:
      ext = posixpath.splitext(path)[1].lower()
      hint = (
          "use view_image to inspect it visually"
          if ext in IMAGE_MIME and self.vision_supported
          else "inspect with bash (python3, unzip -l, pdftoppm, etc.)"
      )
      return f"{path} is binary ({len(data)} bytes); {hint}."
    text = data.decode("utf-8", "replace")
    if not text:
      return "(empty file)"
    if start_line is not None or end_line is not None:
      lines = text.splitlines()
      s = max(1, int(start_line or 1))
      e = min(len(lines), int(end_line or len(lines)))
      snippet = "\n".join(f"{i}: {lines[i-1]}" for i in range(s, e + 1))
      return f"[{path} lines {s}-{e} of {len(lines)}]\n{snippet}"
    return text

  async def write_file(
      self, path: str, content: str, append: bool = False
  ) -> str:
    size = await self.session.write_file(
        self.path(path), content, append=bool(append)
    )
    return f"{path} now holds {size} bytes"

  async def edit_file(
      self, path: str, old_text: str, new_text: str, replace_all: bool = False
  ) -> str:
    resolved = self.path(path)
    text = (await self.session.read_file(resolved)).decode("utf-8")
    count = text.count(old_text) if old_text else 0
    if count == 0:
      return f"error: old_text not found in {path}"
    if count > 1 and not replace_all:
      return (
          f"error: old_text occurs {count} times in {path}; add surrounding"
          " context or set replace_all=true"
      )
    await self.session.write_file(
        resolved, text.replace(old_text, new_text, -1 if replace_all else 1)
    )
    return f"replaced {count if replace_all else 1} occurrence(s) in {path}"

  async def view_image(
      self, path: str, note: str = ""
  ) -> tuple[str, dict[str, Any] | None]:
    if not self.vision_supported:
      return (
          "error: current model endpoint does not support image attachments;"
          " inspect image dimensions/text via Python in bash.",
          None,
      )
    ext = posixpath.splitext(path)[1].lower()
    mime = IMAGE_MIME.get(ext)
    if not mime:
      return (
          f"error: unsupported image extension {ext!r}; convert to PNG/JPG"
          " first (e.g. pdftoppm or PIL).",
          None,
      )
    data = await self.session.read_file(self.path(path))
    if len(data) > MAX_IMAGE_BYTES:
      return (
          f"error: {path} is {len(data)} bytes (>4 MiB); resize with Python PIL"
          " to <=1600px wide PNG/JPEG first.",
          None,
      )
    b64 = base64.b64encode(data).decode("ascii")
    attachment = {
        "path": path,
        "note": note,
        "url": f"data:{mime};base64,{b64}",
    }
    return (
        f"loaded image {path} ({len(data)} bytes); attached in next user"
        " message for visual inspection.",
        attachment,
    )

  async def run_tool(
      self, name: str, args: dict[str, Any], read_only: bool = False
  ) -> tuple[str, dict[str, Any] | None]:
    await self.session.log(f"{name} {json.dumps(args)[:350]}")
    if read_only and name in ("write_file", "edit_file"):
      return "error: write tools are disabled in read-only verifier mode", None
    try:
      if name == "view_image":
        return await self.view_image(
            str(args.get("path", "")), str(args.get("note", ""))
        )
      if name == "mcp_call":
        target = str(args.get("tool", ""))
        m_args = args.get("arguments") or {}
        m_args = json.loads(m_args) if isinstance(m_args, str) else m_args
        if target not in self.mcp:
          return f"error: no MCP tool named {target!r}; use mcp_find", None
        server, t = self.mcp[target]
        return clip(await server.call(t["name"], m_args)), None
      if name in self.mcp:
        server, t = self.mcp[name]
        return clip(await server.call(t["name"], args)), None
      if name == "mcp_find":
        return self.find_mcp(str(args.get("query", ""))), None
      if name == "bash":
        return (
            clip(
                await self.bash(
                    str(args["command"]), int(args.get("timeout_sec", 120))
                )
            ),
            None,
        )
      if name == "read_file":
        return (
            clip(
                await self.read_file(
                    str(args["path"]),
                    args.get("start_line"),
                    args.get("end_line"),
                )
            ),
            None,
        )
      if name == "write_file":
        return (
            await self.write_file(
                str(args["path"]),
                str(args["content"]),
                bool(args.get("append", False)),
            ),
            None,
        )
      if name == "edit_file":
        return (
            await self.edit_file(
                str(args["path"]),
                str(args["old_text"]),
                str(args["new_text"]),
                bool(args.get("replace_all", False)),
            ),
            None,
        )
      return f"error: unknown tool {name!r}", None
    except taskbridge.TaskError as exc:
      return f"error: {exc}", None
    except (
        AttributeError,
        KeyError,
        TypeError,
        ValueError,
        RuntimeError,
    ) as exc:
      return f"error: {type(exc).__name__}: {exc}", None


# ---------------------------------------------------------------------------
# Reusable Pareto Conversation Loop (Worker & Verifier)
# ---------------------------------------------------------------------------

class ConversationLoop:
  """Drives a single streamed tool-calling conversation with cost/token guards."""

  def __init__(
      self,
      session: taskbridge.Session,
      runtime: ContainerRuntime,
      ledger: TokenCostLedger,
      role_name: str,
      tools: list[dict[str, Any]],
      read_only: bool = False,
      base_effort: str = REQ_WORK_EFFORT,
      high_effort: str = REQ_HIGH_EFFORT,
      record_final: bool = True,
  ):
    self.session = session
    self.runtime = runtime
    self.ledger = ledger
    self.role_name = role_name
    self.tools = tools
    self.read_only = read_only
    self.base_effort = base_effort
    self.high_effort = high_effort
    self.record_final = record_final

    self.messages: list[dict[str, Any]] = []
    self.prompt_tokens = 0
    self.output_ceiling = MAX_OUTPUT_TOKENS
    self.context_window: int | None = None
    self.max_output = self.output_ceiling
    self.token_limit = "max_completion_tokens"
    self.effort_supported = map_effort(high_effort) is not None
    self.responses = MODEL_LOWER.startswith(RESPONSES_MODELS)
    self.turns = 0
    self.consecutive_errors = 0
    self.recent_sigs: list[str] = []
    self.escalate_next = True  # Turn 1 starts at high effort for planning
    self.force_low_next = False  # One-turn de-escalation after length truncation

  def choose_effort(self, force_low: bool = False) -> dict[str, Any]:
    if not self.effort_supported:
      return {}
    if force_low or self.force_low_next or self.ledger.soft_exceeded():
      tier = "low" if (self.ledger.soft_exceeded() or self.force_low_next) else "medium"
    elif self.escalate_next or self.consecutive_errors >= 2:
      tier = self.high_effort
    else:
      tier = self.base_effort
    mapped = map_effort(tier)
    return {"reasoning_effort": mapped} if mapped else {}

  def refresh_tools(self) -> None:
    self.tools = self.runtime.build_toolset(read_only=self.read_only)

  async def execute_turn_loop(
      self,
      reserve_sec: float,
      max_turns: int = 250,
      require_tool_action: bool = False,
  ) -> str:
    nudges, length_cuts, head = 0, 0, ""
    start_turns = self.turns
    did_tool_this_phase = False
    while (self.turns - start_turns) < max_turns:
      left = self.session.time_left()
      if left is not None and left <= reserve_sec:
        return await self.finish("Time budget for this stage is reached.", reserve_sec)
      if self.ledger.hard_exceeded():
        await self.session.log(
            f"[{self.role_name}] hard token cap reached ({self.ledger.status_tag()})"
        )
        return await self.finish(
            "Token budget cap reached; summarize verified deliverables now.",
            reserve_sec,
        )
      # Pace worker & verifier cleanly inside their turn budgets for Pareto efficiency
      phase_turns = self.turns - start_turns
      if self.read_only and max_turns >= 6 and phase_turns == max_turns - 2:
        self.messages.append({
            "role": "user",
            "content": (
                "Audit budget notice: you have 2 tool turns remaining. Finish"
                " any final check now and then deliver your complete PASS or"
                " numbered defect verdict."
            ),
        })
      elif not self.read_only and max_turns >= 60 and phase_turns == int(max_turns * 0.72):
        self.messages.append({
            "role": "user",
            "content": (
                f"Pareto pacing notice ({phase_turns}/{max_turns} turns used):"
                " consolidate remaining calculations into your single atomic"
                " `build_deliverables.py`, run it to emit all final"
                " deliverables/archives, and verify 100% constraint register"
                " coverage."
            ),
        })
      elif not self.read_only and max_turns >= 60 and phase_turns == max_turns - 8:
        self.messages.append({
            "role": "user",
            "content": (
                "Final convergence notice (8 turns left in this phase): run"
                " your atomic build + verification check NOW so every"
                " deliverable on disk is fresh, non-stale, and verified, then"
                " deliver your concise final engineering summary."
            ),
        })
      try:
        t_call = time.monotonic()
        reply = await self.complete(reserve=reserve_sec, head=head)
        dt_call = time.monotonic() - t_call
      except OutOfTime:
        return await self.finish(
            "Time is almost up and model retries exhausted.", reserve_sec
        )
      except CutOff:
        return await self.finish("Time budget reached during generation.", reserve_sec)

      self.turns += 1
      self.escalate_next = False
      self.force_low_next = False
      call_names = [c["name"] for c in reply.calls.values()]
      print(
          f"[apex-ple][{self.role_name}] turn={self.turns} dt={dt_call:.1f}s "
          f"finish={reply.finish} calls={call_names[:6]} {self.ledger.status_tag()}",
          file=sys.stderr,
          flush=True,
      )
      arguments = [parse_arguments(c) for c in reply.calls.values()]
      if reply.text or reply.calls:
        self.messages.append(reply.message())
      text = visible(head + reply.text)

      if not reply.calls:
        if reply.finish == "length" and length_cuts < 4:
          length_cuts += 1
          self.force_low_next = True
          if visible(reply.text):
            nudges, head = 0, head + reply.text
          await self.session.log(
              f"[{self.role_name}] output hit {self.max_output}-token limit"
              f" (cut #{length_cuts}); de-escalating effort next turn"
          )
          self.messages.append({
              "role": "user",
              "content": (
                  f"Your reply hit the {self.max_output}-token limit before"
                  " completing its tool call or answer. Keep your reasoning"
                  " brief and execute smaller incremental edits (`edit_file` or"
                  " `write_file` with `append=true`) right now."
              ),
          })
          continue
        # Guard against premature "Let me fix this now" or zero-deliverable early exits!
        looks_unfinished = (
            bool(text)
            and len(text) < 600
            and bool(UNFINISHED_INTENT_RE.search(text))
        )
        missing_output_early = False
        if (
            not self.read_only
            and not require_tool_action
            and max_turns >= 60
            and phase_turns < int(max_turns * 0.7)
            and nudges < 2
            and not self.runtime.mcp
            and not await self.runtime.has_deliverable_files()
        ):
          missing_output_early = True
        if (
            (require_tool_action and not did_tool_this_phase and nudges < 2)
            or (not self.read_only and looks_unfinished and nudges < 2)
            or missing_output_early
        ):
          nudges += 1
          self.escalate_next = True
          reason = (
              "no deliverables on disk yet"
              if missing_output_early
              else "premature intent-only reply"
          )
          await self.session.log(
              f"[{self.role_name}] blocked early exit ({reason}); prompting tool execution"
          )
          self.messages.append({
              "role": "user",
              "content": (
                  "No required deliverable files exist in output/submission on"
                  " disk yet (or you replied with intent text without calling"
                  " tools). Do NOT stop yet — continue building, verifying, and"
                  " writing ALL required deliverables NOW using your tools."
              ),
          })
          continue
        if self.record_final and text and not looks_unfinished:
          self.session.final_message = text
        if visible(reply.text) or nudges >= 2:
          return text or (self.session.final_message if self.record_final else "")
        nudges += 1
        self.messages.append({
            "role": "user",
            "content": "Continue and finish with your complete final answer.",
        })
        continue

      did_tool_this_phase = True
      if self.record_final and text and len(text) > 200 and not UNFINISHED_INTENT_RE.search(text):
        self.session.final_message = text

      nudges, length_cuts, head = 0, 0, ""
      calls_list = list(zip(reply.calls.values(), arguments))
      can_parallel = (
          len(calls_list) > 1
          and all(
              c["name"] in ("read_file", "mcp_find", "view_image")
              and isinstance(a, dict)
              for c, a in calls_list
          )
      )

      attachments: list[dict[str, Any]] = []
      turn_had_error = False
      turn_sigs: list[str] = []

      if can_parallel:
        sem = asyncio.Semaphore(MAX_PARALLEL_READS)

        async def _run_one(c: dict[str, Any], a: dict[str, Any]):
          async with sem:
            return await self.runtime.run_tool(c["name"], a, self.read_only)

        results = await asyncio.gather(*(_run_one(c, a) for c, a in calls_list))
      else:
        results = []
        for c, a in calls_list:
          if isinstance(a, dict):
            results.append(
                await self.runtime.run_tool(c["name"], a, self.read_only)
            )
          else:
            results.append((a, None))

      for (call, args), (res_text, attachment) in zip(calls_list, results):
        if reply.finish == "length" and isinstance(args, str):
          res_text += (
              f" Output hit {self.max_output}-token limit; write large files"
              " in chunks."
          )
        if res_text.startswith("error:") or "exit code 0" not in res_text[:30] and call["name"] == "bash":
          if call["name"] != "bash" or re.search(r"^exit code [1-9]", res_text):
            turn_had_error = True
        sig = hashlib.md5(
            f"{call['name']}:{call['arguments']}:{res_text[:180]}".encode("utf-8", "ignore")
        ).hexdigest()[:12]
        turn_sigs.append(sig)
        self.messages.append({
            "role": "tool",
            "tool_call_id": call["id"],
            "content": res_text,
        })
        if attachment:
          attachments.append(attachment)

      if turn_had_error:
        self.consecutive_errors += 1
      else:
        self.consecutive_errors = 0

      self.recent_sigs.extend(turn_sigs)
      self.recent_sigs = self.recent_sigs[-12:]
      thrashing = any(self.recent_sigs.count(s) >= 3 for s in set(turn_sigs))

      # Append lightweight budget/status footer on last tool result
      footer_bits = []
      left_now = self.session.time_left()
      if left_now is not None:
        footer_bits.append(f"{int(left_now // 60)}m left")
      footer_bits.append(self.ledger.status_tag())
      if self.ledger.soft_exceeded():
        footer_bits.append("SOFT BUDGET ALERT: converge and finalize deliverables")
      self.messages[-1]["content"] += f"\n[{' | '.join(footer_bits)}]"

      if thrashing:
        self.escalate_next = True
        self.recent_sigs.clear()
        self.messages.append({
            "role": "user",
            "content": (
                "[Anti-Thrash Notice] The same tool call/error has repeated 3"
                " times. Step back, diagnose the root cause from first"
                " principles, and switch strategy rather than retrying the same"
                " command."
            ),
        })

      if attachments and self.runtime.vision_supported:
        parts: list[dict[str, Any]] = [
            {
                "type": "text",
                "text": "Visual inspection attachment(s): "
                + ", ".join(
                    f"{a['path']}" + (f" ({a['note']})" if a["note"] else "")
                    for a in attachments
                ),
            }
        ]
        for a in attachments:
          parts.append({"type": "image_url", "image_url": {"url": a["url"]}})
        self.messages.append({"role": "user", "content": parts})

      if self.prompt_tokens > self.compact_at():
        await self.compact()

    return await self.finish("Maximum turn limit reached.", reserve_sec)

  async def finish(self, why: str, reserve_sec: float) -> str:
    if self.read_only:
      prompt = (
          f"{why} Stop calling tools and immediately deliver your QA audit"
          " verdict: either the single word PASS if spotless, or a concise"
          " numbered list of all concrete defects found."
      )
    else:
      prompt = (
          f"{why} Stop calling tools and provide your final answer now:"
          " deliverable paths, verified numerical results with units, and"
          " constraint compliance summary."
      )
    self.messages.append({"role": "user", "content": prompt})
    left = self.session.time_left()
    # Give finish() generous time (up to 180s or remaining time) so verdict/summary never returns empty
    if left is None:
      call_reserve = 0.0
    else:
      budget = min(180.0, max(15.0, taskbridge.time_share(left, 60)))
      call_reserve = max(0.0, left - budget)
    try:
      reply = await self.complete(
          tool_choice="none",
          reserve=call_reserve,
          head="",
          force_low=(not self.read_only),
      )
      text = visible(reply.text)
    except (CutOff, openai.OpenAIError, OutOfTime):
      text = ""
    if self.record_final and text and not UNFINISHED_INTENT_RE.search(text):
      self.session.final_message = text
    return text or (self.session.final_message if self.record_final else "")

  async def complete(
      self,
      tool_choice: str = "auto",
      reserve: float = FINISH_MARGIN_SEC,
      head: str | None = None,
      force_low: bool = False,
  ) -> Reply:
    waits = iter(RETRY_WAITS)
    while True:
      try:
        reply = await self.stream(
            self.messages, tool_choice, reserve, head, force_low=force_low
        )
        if reply.finish is None:
          raise StreamCut("stream ended without finish_reason")
        await self.record(reply)
        return reply
      except openai.APIStatusError as exc:
        if exc.status_code == 400 and await self.remedy(str(exc)):
          continue
        if not (exc.status_code in (408, 409, 429) or exc.status_code >= 500):
          raise
        failure = exc
      except StreamBadRequest as exc:
        if await self.remedy(str(exc)):
          continue
        raise
      except (openai.APIError, StreamCut) as exc:
        failure = exc
      wait = next(waits, None)
      if wait is None:
        raise failure
      left = self.session.time_left()
      if left is not None and left - wait < reserve:
        await self.session.log(
            f"[{self.role_name}] retry skipped ({str(failure)[:250]}); no time"
        )
        raise OutOfTime(str(failure)[:250]) from failure
      await self.session.log(
          f"[{self.role_name}] call failed ({str(failure)[:250]}); retry in {wait}s"
      )
      await asyncio.sleep(wait)

  async def remedy(self, error: str) -> bool:
    if VISION_ERR.search(error):
      self.runtime.vision_supported = False
      self.refresh_tools()
      if strip_images(self.messages):
        await self.session.log("vision unsupported by endpoint; degraded to text")
        return True
    if CONTEXT_FULL.search(error):
      sent, measured = self.max_output, self.learn_context(error)
      if measured and (self.room() or 0) >= MIN_OUTPUT and self.output_limit() < sent:
        return True
      return bool(
          await self.compact(force=True)
          or (not measured and self.output_limit() < sent)
          or self.cut_unread()
      )
    return (
        self.use_responses(error)
        or self.use_max_tokens(error)
        or self.drop_effort(error)
        or self.shrink_output(error)
    )

  def use_responses(self, error: str) -> bool:
    if self.responses or not RESPONSES_ONLY.search(error):
      return False
    self.responses = True
    return True

  def use_max_tokens(self, error: str) -> bool:
    if (
        self.token_limit != "max_completion_tokens"
        or "max_completion_tokens" not in error
        or not UNSUPPORTED.search(error)
    ):
      return False
    self.token_limit = "max_tokens"
    return True

  def drop_effort(self, error: str) -> bool:
    if not self.effort_supported or not re.search(r"reasoning[._]effort", error, re.I):
      return False
    self.effort_supported = False
    return True

  def shrink_output(self, error: str) -> bool:
    if UNSUPPORTED.search(error):
      return False
    limit = re.search(r"(\d+)\s*\(exclusive\)", error)
    stated = re.search(
        r"at most (\d+)|(\d+), which is the maximum|maximum (?:allowed"
        r" )?(?:number of )?(?:output|completion) tokens (?:is |of )?(\d+)",
        error,
        re.I,
    )
    if limit:
      new = int(limit.group(1)) - 1
    elif stated:
      new = int(next(g for g in stated.groups() if g))
    elif re.search(r"max_?(completion_)?tokens|maxOutputTokens|output tokens", error, re.I):
      new = self.max_output // 2
    else:
      return False
    if new >= self.max_output or new < MIN_OUTPUT:
      return False
    self.output_ceiling = new
    return True

  def learn_context(self, error: str) -> bool:
    window, prompt = WINDOW_RE.search(error), PROMPT_RE.search(error)
    if window:
      self.context_window = int(next(g for g in window.groups() if g))
    if prompt:
      self.prompt_tokens = int(next(g for g in prompt.groups() if g))
    return bool(prompt and self.context_window)

  def room(self) -> int | None:
    return (
        self.context_window - self.prompt_tokens - CONTEXT_MARGIN
        if self.context_window
        else None
    )

  def output_limit(self) -> int:
    room = self.room()
    return (
        self.output_ceiling
        if room is None
        else max(MIN_OUTPUT, min(self.output_ceiling, room))
    )

  def compact_at(self) -> int:
    if not self.context_window:
      return COMPACT_AT_TOKENS
    room = min(self.output_ceiling, self.context_window // 2)
    return max(
        self.context_window // 4,
        min(COMPACT_AT_TOKENS, self.context_window - room - CONTEXT_MARGIN),
    )

  def estimate_prompt_tokens(self) -> int:
    return (
        sum(
            len(json.dumps({k: v for k, v in m.items() if k != "output_items"}))
            for m in self.messages
        )
        // 4
    )

  async def stream(
      self,
      messages: list[dict[str, Any]],
      tool_choice: str,
      reserve: float,
      head: str | None = None,
      force_low: bool = False,
  ) -> Reply:
    left = self.session.time_left()
    self.max_output = self.output_limit()
    effort_kw = self.choose_effort(force_low=force_low)
    reply = Reply()

    async def read() -> None:
      if self.responses:
        await self.respond(reply, messages, tool_choice, effort_kw)
        return
      stream = await asyncio.wait_for(
          client.chat.completions.create(
              model=MODEL,
              messages=marked(messages),
              tools=self.tools,
              tool_choice=tool_choice,
              stream=True,
              stream_options={"include_usage": True},
              **effort_kw,
              **{self.token_limit: self.max_output},
          ),
          timeout=STREAM_TTFT_SEC,
      )
      aiter = stream.__aiter__()
      got_chunk = False
      try:
        while True:
          chunk_wait = STREAM_IDLE_SEC if got_chunk else STREAM_TTFT_SEC
          try:
            chunk = await asyncio.wait_for(aiter.__anext__(), timeout=chunk_wait)
          except StopAsyncIteration:
            break
          except asyncio.TimeoutError:
            stage = "inter-chunk" if got_chunk else "TTFT"
            raise StreamCut(
                f"stream idle watchdog tripped ({stage} > {chunk_wait}s)"
            ) from None
          got_chunk = True
          reply.usage = chunk.usage or reply.usage
          if not chunk.choices:
            continue
          delta = chunk.choices[0].delta
          reply.finish = chunk.choices[0].finish_reason or reply.finish
          reply.text += delta.content or ""
          reply.reasoning += (
              getattr(delta, "reasoning_content", None)
              or getattr(delta, "reasoning", None)
              or ""
          )
          reply.extra = merged(reply.extra, extra_fields(delta, DELTA_FIELDS))
          for part in delta.tool_calls or []:
            reply.add_call(part)
      finally:
        close_fn = getattr(stream, "close", None)
        if callable(close_fn):
          try:
            res = close_fn()
            if asyncio.iscoroutine(res):
              await res
          except Exception:
            pass

    timeout = None if left is None else max(1.0, left - reserve)
    try:
      await asyncio.wait_for(read(), timeout)
    except (asyncio.TimeoutError, asyncio.CancelledError) as exc:
      if head is not None and self.record_final:
        self.session.final_message = (
            visible(head + reply.text) or self.session.final_message
        )
      if isinstance(exc, asyncio.CancelledError):
        raise
      raise CutOff() from None
    except openai.APIError as exc:
      said = {
          "message": getattr(exc, "message", None) or str(exc),
          "type": getattr(exc, "type", None),
          "code": getattr(exc, "code", None),
      }
      if isinstance(exc, openai.APIStatusError) or isinstance(
          stream_error(said), StreamCut
      ):
        raise
      raise StreamBadRequest(said["message"]) from exc

    for n, call in reply.calls.items():
      call["id"] = call["id"] or f"call_{n}_{len(self.messages)}"
      call["name"] = call["name"].split("<|")[0].strip()
    return reply

  async def respond(
      self,
      reply: Reply,
      messages: list[dict[str, Any]],
      tool_choice: str,
      effort_kw: dict[str, Any],
  ) -> None:
    effort = effort_kw.get("reasoning_effort")
    stream = await asyncio.wait_for(
        client.responses.create(
            model=MODEL,
            input=response_input(messages),
            tools=[
                {"type": "function", **t["function"], "strict": False}
                for t in self.tools
            ],
            tool_choice=tool_choice,
            stream=True,
            store=False,
            include=["reasoning.encrypted_content"],
            max_output_tokens=self.max_output,
            **({"reasoning": {"effort": effort}} if effort else {}),
        ),
        timeout=STREAM_TTFT_SEC,
    )
    aiter = stream.__aiter__()
    got_event = False
    try:
      while True:
        ev_wait = STREAM_IDLE_SEC if got_event else STREAM_TTFT_SEC
        try:
          event = await asyncio.wait_for(aiter.__anext__(), timeout=ev_wait)
        except StopAsyncIteration:
          break
        except asyncio.TimeoutError:
          stage = "inter-event" if got_event else "TTFT"
          raise StreamCut(
              f"responses stream idle watchdog tripped ({stage} > {ev_wait}s)"
          ) from None
        got_event = True
        kind = getattr(event, "type", "")
        if kind == "response.output_text.delta":
          reply.text += event.delta or ""
        elif kind in ("error", "response.failed"):
          raise stream_error(
              getattr(getattr(event, "response", None), "error", None) or event
          )
        elif kind in ("response.completed", "response.incomplete"):
          done = event.response
          items = [i.model_dump(exclude_none=True) for i in done.output or []]
          reply.extra = {"output_items": items}
          reply.text = "".join(
              part.get("text", "")
              for item in items
              if item.get("type") == "message"
              for part in item.get("content") or []
              if part.get("type") == "output_text"
          )
          for item in items:
            if item.get("type") == "function_call":
              reply.calls[len(reply.calls)] = {
                  "id": item.get("call_id") or "",
                  "name": item.get("name") or "",
                  "arguments": item.get("arguments") or "",
                  "extra": {},
                  "function_extra": {},
              }
          reply.usage = chat_usage(done.usage)
          reason = getattr(done.incomplete_details, "reason", None)
          if kind == "response.completed":
            reply.finish = "tool_calls" if reply.calls else "stop"
          else:
            reply.finish = reason if reason == "content_filter" else "length"
    finally:
      close_fn = getattr(stream, "close", None)
      if callable(close_fn):
        try:
          res = close_fn()
          if asyncio.iscoroutine(res):
            await res
        except Exception:
          pass

  async def record(self, reply: Reply) -> None:
    if reply.usage is None:
      self.prompt_tokens = self.estimate_prompt_tokens()
      return
    p_tok = reply.usage.prompt_tokens or 0
    c_tok = reply.usage.completion_tokens or 0
    cached = (
        getattr(
            getattr(reply.usage, "prompt_tokens_details", None),
            "cached_tokens",
            0,
        )
        or 0
    )
    self.prompt_tokens = p_tok
    self.ledger.add(p_tok, c_tok, cached)
    await self.session.usage(MODEL, p_tok, c_tok, cached)

  def unread(self) -> list[dict[str, Any]]:
    last = max(
        (n for n, m in enumerate(self.messages) if m["role"] == "assistant"),
        default=0,
    )
    return [m for m in self.messages[last:] if m["role"] == "tool"]

  async def compact(self, force: bool = False) -> bool:
    """Cache-preserving checkpoint compaction into a structured engineering ledger."""
    # First drop historical image base64 payloads (except any in the last 2 turns)
    dropped_img = False
    if len(self.messages) > 4:
      dropped_img = strip_images(self.messages[:-2])
      if dropped_img:
        await self.session.log("context: pruned older image attachments")

    cut = len(self.messages) - 6
    while cut > 3 and self.messages[cut]["role"] == "tool":
      cut -= 1

    # If enough turns exist, do one clean checkpoint summarization instead of
    # repeatedly mutating old tool outputs (which busts prefix cache every turn).
    if cut >= 10:
      try:
        notes = await self.stream(
            self.messages[:cut]
            + [{"role": "user", "content": CHECKPOINT_SUMMARY_PROMPT}],
            "none",
            self.runtime.finish_margin,
            force_low=True,
        )
      except (openai.APIError, StreamCut, asyncio.TimeoutError) as exc:
        await self.session.log(
            f"context: checkpoint failed ({str(exc)[:180]}); falling back to trim"
        )
        notes = None
      if notes and notes.finish is not None and visible(notes.text):
        await self.record(notes)
        text = visible(notes.text)
        if notes.finish == "length":
          text += "\n[checkpoint notes truncated at output limit]"
        self.messages = (
            self.messages[:2]
            + [{
                "role": "user",
                "content": (
                    "## Engineering State Ledger (earlier turns compacted)\n"
                    + text
                ),
            }]
            + self.messages[cut:]
        )
        await self.session.log(
            f"context: checkpoint compacted {cut - 2} messages"
        )
        self.prompt_tokens = self.estimate_prompt_tokens()
        return True

    # Fallback when conversation is short or forced on a single huge turn
    unread_ids = {id(m) for m in self.unread()}
    results = [
        (n, m) for n, m in enumerate(self.messages) if m["role"] == "tool"
    ]
    cuts = 0
    for _, m in results if force else results[:-8]:
      if len(m["content"]) > 800 and id(m) not in unread_ids:
        m["content"] = (
            m["content"][:500]
            + "\n[... compacted to save context; rerun tool if needed ...]"
        )
        cuts += 1
    if cuts or dropped_img:
      await self.session.log(f"context: trimmed {cuts} tool results")
      self.prompt_tokens = self.estimate_prompt_tokens()
      return True
    return False

  def cut_unread(self) -> bool:
    unread = [m for m in self.unread() if len(m["content"]) > 2 * UNREAD_KEEP]
    if not unread:
      return False
    share = None
    if self.context_window:
      rest = (
          self.estimate_prompt_tokens()
          - sum(len(m["content"]) for m in unread) // 4
      )
      share = (self.compact_at() - rest) * 4 // len(unread)
    for m in unread:
      size = len(m["content"])
      keep = size // 2 if share is None or share >= size - 100 else share
      m["content"] = clip(m["content"], max(UNREAD_KEEP, keep))
    self.prompt_tokens = self.estimate_prompt_tokens()
    return True


# ---------------------------------------------------------------------------
# Top-Level Orchestrator: Recon -> Pareto Worker -> Safety-Gate Verifier
# ---------------------------------------------------------------------------

class ApexAgent:
  """Orchestrates Zero-Token Recon, Pareto Worker, and Independent Verifier."""

  def __init__(self, session: taskbridge.Session):
    self.session = session
    self.runtime = ContainerRuntime(session)
    self.ledger = TokenCostLedger(MODEL)

  async def run(self) -> str:
    mcp_section = await self.runtime.connect_mcp()
    left = self.session.time_left()
    self.runtime.finish_margin = (
        FINISH_MARGIN_SEC
        if left is None
        else min(FINISH_MARGIN_SEC, max(left, 0) / 4)
    )

    recon = await self.runtime.zero_token_recon()
    user_prompt = self.session.instruction
    if recon:
      user_prompt += (
          "\n\n---\n## Container Pre-Flight Inventory (collected automatically)\n"
          f"```\n{recon}\n```"
      )

    worker = ConversationLoop(
        session=self.session,
        runtime=self.runtime,
        ledger=self.ledger,
        role_name="worker",
        tools=self.runtime.build_toolset(read_only=False),
        read_only=False,
        base_effort=REQ_WORK_EFFORT,
        high_effort=REQ_HIGH_EFFORT,
        record_final=True,
    )
    worker.messages = [
        {
            "role": "system",
            "content": WORKER_SYSTEM.format(
                workdir=self.session.workdir, mcp=mcp_section
            ),
        },
        {"role": "user", "content": user_prompt},
    ]

    # Reserve ~15% of long tasks (capped at 25m) for verification + targeted fix
    total_time = self.session.time_left()
    verify_reserve = (
        self.runtime.finish_margin
        if (not ENABLE_VERIFIER or total_time is None or total_time < 900)
        else max(self.runtime.finish_margin, min(1500.0, total_time * 0.15))
    )

    summary = await worker.execute_turn_loop(
        reserve_sec=verify_reserve, max_turns=WORKER_MAX_TURNS
    )

    # Deliverable-Aware Adaptive Turn Extension: if a deep simulation task hit
    # WORKER_MAX_TURNS with ZERO deliverables on disk yet still has ample token
    # & time budget, grant a focused build-now extension rather than auditing
    # empty disk (eliminates ERR_NO_SUBMISSION on complex physics tasks).
    left_ext = self.session.time_left()
    if (
        not self.runtime.mcp
        and worker.turns >= WORKER_MAX_TURNS
        and not self.ledger.soft_exceeded()
        and (left_ext is None or left_ext > verify_reserve + 600)
        and not await self.runtime.has_deliverable_files()
    ):
      await self.session.log(
          f"[apex-ple] deliverable-aware extension: 0 deliverables after"
          f" {worker.turns} turns ({self.ledger.status_tag()}); granting +60"
          " build-now turns"
      )
      worker.escalate_next = True
      worker.messages.append({
          "role": "user",
          "content": (
              "DEADLINE EXTENSION: You used your initial turn budget with ZERO"
              " deliverable files written to disk yet. STOP exploratory"
              " reading NOW. Within the next 15 turns, write your complete"
              " physics solver + single atomic `build_deliverables.py`, execute"
              " it to emit ALL required deliverables/archives at their exact"
              " paths, verify them with Python, and deliver your final summary."
          ),
      })
      ext_summary = await worker.execute_turn_loop(
          reserve_sec=verify_reserve,
          max_turns=60,
          require_tool_action=True,
      )
      if ext_summary and not UNFINISHED_INTENT_RE.search(ext_summary):
        summary = ext_summary

    # Independent Safety-Gate Verifier loop for substantive engineering tasks
    if ENABLE_VERIFIER and worker.turns >= VERIFIER_MIN_WORKER_TURNS:
      for rnd in range(1, MAX_FIX_ROUNDS + 1):
        left_now = self.session.time_left()
        if (
            (left_now is not None and left_now < VERIFIER_MIN_REMAINING_SEC)
            or self.ledger.headroom() < VERIFIER_MIN_TOKEN_HEADROOM
            or self.ledger.soft_exceeded()
        ):
          await self.session.log(
              f"[verifier] skipped round {rnd} (budget/time guard:"
              f" {self.ledger.status_tag()})"
          )
          break

        await self.session.log(
            f"[verifier] starting independent QA round {rnd}"
            f" ({self.ledger.status_tag()})"
        )
        verifier = ConversationLoop(
            session=self.session,
            runtime=self.runtime,
            ledger=self.ledger,
            role_name=f"verifier-{rnd}",
            tools=self.runtime.build_toolset(read_only=True),
            read_only=True,
            base_effort=REQ_VERIFY_EFFORT,
            high_effort=REQ_VERIFY_EFFORT,
            record_final=False,
        )
        preflight = await self.runtime.deliverable_preflight_probe()
        verifier_prompt = (
            f"## Original Task\n{self.session.instruction}\n\n"
            f"## Engineer's Final Summary\n{summary}\n\n"
            + (
                f"## Automated Deliverable & Formula Pre-Flight Scan\n```\n{preflight}\n```\n\n"
                if preflight
                else ""
            )
            + "Independently inspect deliverables, document authority (no"
            " archived/superseded citations), constraint register completeness,"
            " and governing physics checks using concise batch Python scripts."
            " Reply PASS if spotless, or a numbered defect list."
        )
        verifier.messages = [
            {
                "role": "system",
                "content": VERIFIER_SYSTEM.format(
                    workdir=self.session.workdir, mcp=mcp_section
                ),
            },
            {"role": "user", "content": verifier_prompt},
        ]
        # Give verifier half of remaining time down to finish_margin (capped 12m)
        v_reserve = self.runtime.finish_margin
        if left_now is not None:
          v_reserve = max(
              self.runtime.finish_margin,
              left_now - min(720.0, (left_now - self.runtime.finish_margin) * 0.5),
          )
        verdict = await verifier.execute_turn_loop(
            reserve_sec=v_reserve, max_turns=VERIFIER_MAX_TURNS
        )
        await self.session.log(f"[verifier-{rnd}] verdict: {verdict[:800]}")
        clean_verdict = verdict.strip("*_. \r\n\t").upper()
        if clean_verdict == "PASS" or clean_verdict.startswith("PASS\n"):
          await self.session.log(f"[verifier-{rnd}] PASSED")
          break
        if not clean_verdict:
          await self.session.log(
              f"[verifier-{rnd}] empty verdict (inconclusive); skipping blind pass"
          )
          break

        left_fix = self.session.time_left()
        if (
            (left_fix is not None and left_fix < self.runtime.finish_margin + 90)
            or self.ledger.hard_exceeded()
        ):
          break

        # Snapshot deliverables before fix round for monotonic non-regression
        await self.runtime.snapshot_deliverables(f"pre-fix-{rnd}")

        # Feed actionable defects back to worker at escalated high effort
        # require_tool_action=True prevents text-only "I will fix it" early exits!
        worker.escalate_next = True
        worker.messages.append({
            "role": "user",
            "content": (
                f"## Independent QA Audit — Round {rnd} Defects\n"
                f"{verdict}\n\n"
                "A backup of your pre-fix deliverables was saved to"
                " `/tmp/apex_prefix_backup/`. Fix EVERY verified defect above"
                " using your tools (`bash`/`edit_file`/`write_file`), re-run"
                " your atomic build script so all archives/files are fresh and"
                " valid (never leave partial/broken outputs on disk), re-verify"
                " with Python, and ONLY THEN reply without tools with your"
                " complete updated final summary."
            ),
        })
        new_summary = await worker.execute_turn_loop(
            reserve_sec=self.runtime.finish_margin,
            max_turns=FIX_MAX_TURNS,
            require_tool_action=True,
        )
        await self.runtime.verify_or_restore_deliverables(f"post-fix-{rnd}")
        if new_summary and not UNFINISHED_INTENT_RE.search(new_summary):
          summary = new_summary

    await self.session.log(
        f"[apex-ple] task done: {self.ledger.status_tag()}, calls={self.ledger.calls}"
    )
    return summary or self.session.final_message
