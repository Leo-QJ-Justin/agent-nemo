# searchagent-nemo — Project Brief

## What this is

Rebuild the [searchagent](../searchagent/) web search agent inside NVIDIA's NeMo Agent Toolkit (NAT). Same functionality — ask a question, search the web, return a grounded answer — but using NAT's enterprise harness instead of a hand-rolled loop.

## Why

The from-scratch version (`searchagent`) exposed real problems:
- **Eval flakiness** — Tavily returned different results each run, causing e2e tests to fail non-deterministically. The Bam Adebayo 83pts answer was correct given the sources, but the sources themselves varied.
- **No trajectory visibility** — `result["tool_calls"]` captures what happened, but there's no way to replay, diff, or audit runs.
- **No sandboxing** — if the agent were extended to run code, there's no isolation.
- **Ad hoc evaluation** — evals were hand-written pytest files with no systematic framework.

NeMo Agent Toolkit addresses all of these out of the box. The goal is to learn the harness, not to build a better search agent.

## What NeMo Agent Toolkit provides

- **`nat eval` command** — run agent evals against datasets with customizable metrics, generates detailed reports
- **Trajectory evaluator** — judge LLM scores the full chain of agent decisions (tools called, order, arguments) on a 0-1 scale
- **Sandbox execution** — agent-generated code runs in isolated environments
- **Workflow config (workflow.yml)** — agents, tools, and workflows defined declaratively
- **Framework-agnostic** — works with LangChain, LlamaIndex, CrewAI, or plain Python agents

## Scope

### In scope
- Define a web search agent as a NAT workflow (workflow.yml)
- Integrate Tavily search as a NAT tool
- Recreate the three evals from `searchagent` using NAT's eval pipeline:
  - Tool usage assertion (did the agent call web_search?)
  - Groundedness check (LLM-as-judge)
  - E2E correctness (known-answer questions)
- Use trajectory inspection to examine and compare runs
- Document findings: what the framework gives you vs what you had to build by hand

### Out of scope
- GPU-based model training / fine-tuning
- Multi-agent orchestration (keep it to a single search agent)
- Production deployment

## Milestones

1. **Setup** — Install NAT, verify it runs, understand the project structure
2. **Workflow definition** — Define the search agent as a `workflow.yml` with Tavily tool
3. **Manual test** — Run the agent against a few questions, verify it works
4. **Eval migration** — Port the three eval types into NAT's eval pipeline using `nat eval`
5. **Trajectory analysis** — Use NAT's trajectory evaluator to inspect agent behavior, compare runs
6. **Writeup** — Document what changed vs the from-scratch version, what the framework handled, what surprised you

## References

- [NeMo Agent Toolkit GitHub](https://github.com/NVIDIA/NeMo-Agent-Toolkit)
- [NAT Documentation](https://docs.nvidia.com/nemo/agent-toolkit/latest/)
- [NAT Evaluation Docs](https://docs.nvidia.com/nemo/agent-toolkit/latest/workflows/evaluate.html)
- [DeepLearning.AI Course: Making Agents Reliable](https://www.deeplearning.ai/short-courses/nvidia-nat-making-agents-reliable/)
- [Building Custom AI Agents with NAT (NVIDIA Blog)](https://developer.nvidia.com/blog/how-to-build-custom-ai-agents-with-nvidia-nemo-agent-toolkit-open-source-library/)
- Prior art: [searchagent](../searchagent/) (from-scratch version)
