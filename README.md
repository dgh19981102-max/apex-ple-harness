# APEX-PLE: Adaptive Pareto Engineering eXecutor

Open-source autonomous engineering agent harness for **Google - Agent Harness on Physical-Engineering's Last Exam (PLE)**.

## Architecture Highlights
1. **Zero-Token Container Recon**: Deterministic pre-flight inventory of workspace files, Python engineering libraries, and CLI tools before the first LLM request.
2. **Phase-Aware Dynamic Effort Routing**: Allocates `xhigh`/`max` reasoning to initial planning, hard-constraint fixes, and thrash recovery, while executing routine file/tool steps at `medium` effort to optimize the Stage 2 performance-cost Pareto frontier.
3. **100M Total Token Ledger Guard**: Tracks cumulative input (including cached reads/writes) and output tokens with soft de-escalation (`65M`) and hard graceful wrap-up (`85M`).
4. **Multimodal Inspection (`view_image`) + Bounded Read-Only Parallelism + Anti-Thrash Breaker**: Supports visual inspection of drawings/PDFs/plots with automatic fallback on text-only models.
5. **Cache-Preserving Checkpoint Compaction**: Preserves prefix cache immutability until structured Engineering State Ledger checkpoints.
6. **Independent Safety-Gate Verifier (`G=1` Audit)**: Fresh-context QA audit verifying deliverable integrity, formulas, units, and hard safety constraints with targeted fix rounds.

## License
- Harness & Software Code: Apache License 2.0 (`LICENSE`)
- Documentation & Writeup: CC BY 4.0
