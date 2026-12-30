# APEX-PLE: Adaptive Pareto Engineering eXecutor

Open-source autonomous engineering agent harness for **Google - Agent Harness on Physical-Engineering's Last Exam (PLE)**.

## Architecture Highlights (`v2.4`)
1. **Zero-Token Active Corpus Indexing & Template Extraction**: Deterministic pre-flight script separates active vs. archived/superseded project files, pre-extracts text/tables of active specs into `/tmp/apex_active_texts/`, extracts template schemas, and snapshots initial workspace state before turn 1.
2. **Phase-Aware Dynamic Effort Routing**: Allocates `xhigh`/`max` reasoning to initial planning, hard-constraint fixes, and thrash recovery, while executing routine tool turns at `medium` effort; automatically de-escalates effort on `finish=length` truncations to prevent overthinking loops.
3. **100M Total Token Ledger Guard & Adaptive Pacing**: Tracks cumulative input (including cached reads/writes) and output tokens against Stage 2's 100M cap with soft de-escalation (`55M`), hard graceful wrap-up (`80M`), Pareto turn pacing, and Deliverable-Aware Adaptive Turn Extension (`+60` build-now turns if deep simulation tasks reach the soft turn target without deliverables on disk).
4. **Immutable-Prefix Checkpoint Compaction**: Preserves prefix cache immutability (achieving 89%–94.6% cache hit rates vs. ~73% in mutable-history baselines), compacting only at explicit Engineering State Ledger checkpoints.
5. **Multimodal Vision (`view_image`), On-Demand MCP Discovery & Fault Resilience**: Supports direct visual inspection with text-only fallback, compact `mcp_find`/`mcp_call` discovery for multi-service world-app containers, two-stage stream idle watchdog (`420s` TTFT / `90s` inter-chunk), and 11-minute exponential backoff across transient upstream outages.
6. **Snapshot-Protected Independent Safety-Gate Verifier (`G=1` Audit)**: Runs a zero-token pre-flight scan (ZIP freshness, XLSX formula & cached-value check, archived-doc citation leak detection, active-doc coverage gaps, and 3D BIM/IFC volumetric geometry validation) followed by a fresh-context QA verifier and pre-fix deliverable snapshot with automatic post-fix corruption rollback.

## Submission Configuration
- Target Stage 2 Model: `google-cloud/gemini-4-neon` (`submission.yaml`)
- Dev-Set Verification: Executed across all **29/29** public dev tasks (`artifacts/`: **28 usable, 1 empty, 0 missing**; 28 locally scored tasks mean **`0.2163`**, full-29 dev floor **`0.2088`**, with `#29 pre-application-capacity-response` deliverables captured and exported for official server grading after an upstream API HTTP 401 interrupted local judging) using a local OpenAI-compatible dev model (`GLM-5.2`) and `DeepSeek-V4.1-Flash-1017` rubric judge per competition rules (FAQ #771070), plus cross-model validation on `DeepSeek-V4-Pro-0813`. Artifacts span iterative dev versions (`v2.2` Wave 1, `v2.3.1` Wave 2, `v2.4` Wave 3) under single-run (`n=1`) local evaluation.

## License
- Harness & Software Code: Apache License 2.0 (`LICENSE`)
- Documentation & Writeup: CC BY 4.0
