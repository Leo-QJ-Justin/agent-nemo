# agent-nemo

A multi-tool search agent built on the [NVIDIA NeMo Agent Toolkit (NAT)](https://github.com/NVIDIA/NeMo-Agent-Toolkit), evaluated using NAT's trajectory and RAGAS evaluation framework.

## What is NeMo Agent Toolkit (NAT)?

[NVIDIA NeMo Agent Toolkit](https://github.com/NVIDIA/NeMo-Agent-Toolkit) is an open-source framework for building, connecting, and evaluating AI agents. It provides:

- **Declarative YAML configuration** -- Define your agent's LLMs, tools, and workflow in config files instead of code. Swap models or add tools without changing Python.
- **Built-in ReAct agent loop** -- The agent reasons step-by-step: observe the question, decide which tool to call, observe the result, repeat until it has an answer.
- **Plugin architecture** -- Register custom tools with a decorator (`@register_function`). NAT discovers them automatically via Python entry points.
- **Integrated evaluation** -- Run `nat eval` to score your agent against a dataset using trajectory evaluation and RAGAS metrics. No custom eval harness needed.

### Why NAT?

Most agent frameworks (LangChain, CrewAI, etc.) help you *build* agents but leave evaluation as an afterthought. NAT packages both together -- you define your agent and its eval pipeline in the same config. This makes it practical to iterate on tool design and immediately measure the impact, which is the workflow this project demonstrates.

## What is RAGAS?

[RAGAS](https://docs.ragas.io/) (Retrieval Augmented Generation Assessment) is an open-source library for LLM-as-judge evaluation. While originally designed for RAG pipelines, its metrics generalize to any system where an LLM produces answers from retrieved context -- including tool-calling agents like this one.

NAT integrates RAGAS out of the box -- you specify the metric name in YAML and NAT handles the rest.

## Evaluation Metrics

This project evaluates the agent on three dimensions, each targeting a different aspect of agent quality:

### 1. Trajectory (tool usage quality)

**What it measures:** Did the agent use the right tools, in the right order, with the right inputs?

A judge LLM (Claude Sonnet) reviews the agent's full chain of decisions -- every tool call, every intermediate reasoning step -- and scores it on a 0-1 scale. This goes beyond "did it get the right answer" to evaluate *how* it got there.

**Example:** For "What is 245 * 17?", the agent answered correctly (4165) but scored 0.50 because it used GPT-4o's training data instead of calling the `calculator` tool. Right answer, wrong process.

**Why it matters:** In production, you want agents that follow predictable, auditable tool-use patterns -- not ones that sometimes use tools and sometimes guess from training data.

**Dataset:** All 18 questions (no reference answer needed -- the judge evaluates the decision chain itself).

### 2. Correctness (answer accuracy)

**What it measures:** Does the agent's final answer match the expected reference answer?

Uses RAGAS `AnswerAccuracy`, which has the judge LLM compare the agent's response against a reference answer semantically rather than by exact string match. "Tokyo is the capital of Japan" and "The capital of Japan is Tokyo" both score high.

**Limitation:** The judge can be overly strict on surface-level details. In our eval, the agent said Mount Everest is "8,848.86 meters" (the precise 2020 survey figure) while the reference said "8,849 meters" -- and scored 0.50 for the 0.14m difference.

**Dataset:** 13 questions (only those with deterministic reference answers -- excludes current events and time-dependent questions).

### 3. Groundedness (faithfulness)

**What it measures:** Is the agent's answer actually supported by the context it retrieved, or did it hallucinate?

Uses RAGAS `ResponseGroundedness`, which checks whether every claim in the agent's response can be traced back to the tool outputs it received. An agent that searches for "population of France" and gets back "68 million" but then says "70 million" would score low.

**Why it matters:** This is the hallucination detector. A grounded agent only says what its tools told it. Our agent scored **1.00** -- it never hallucinated, every answer was supported by retrieved context.

**Dataset:** 13 questions (same subset as correctness).

## Architecture

- **Agent model:** GPT-4o via OpenRouter
- **Judge model:** Claude Sonnet via OpenRouter (separate model avoids self-evaluation bias)
- **Framework:** NVIDIA NeMo Agent Toolkit (NAT) with ReAct agent loop
- **Eval approach:** Trajectory evaluation (tool usage quality) + RAGAS (correctness & groundedness)

## Tools

| Tool | Source | Purpose |
|------|--------|---------|
| `tavily_search` | Tavily API | Web search for current information |
| `wikipedia_lookup` | Wikipedia REST API | Encyclopedic fact lookup (intentionally overlaps with search to stress-test tool selection) |
| `current_datetime` | NAT built-in | Time-aware queries |
| `calculator` | `numexpr` | Safe math expression evaluation |
| `webpage_reader` | `httpx` + `beautifulsoup4` | Fetch and extract text from URLs |

## Evaluation Results

Evaluated on 18 hand-written questions across 5 categories: unambiguous tool selection, ambiguous/clashing tool selection, tool chaining, current events, and groundedness.

### Summary

| Metric | Score | Dataset | Description |
|--------|-------|---------|-------------|
| **Trajectory** | **0.86** | 18 questions | LLM-as-judge scores the full chain of tool decisions |
| **Correctness** | **0.88** | 13 questions | Semantic accuracy vs reference answers (RAGAS AnswerAccuracy) |
| **Groundedness** | **1.00** | 13 questions | Whether answers are supported by retrieved context (RAGAS ResponseGroundedness) |

### Per-Question Trajectory Scores

| Question | Score | Category |
|----------|-------|----------|
| What is 245 * 17? | 0.50 | Unambiguous |
| What is (350 + 150) / 4 * 3? | 1.00 | Unambiguous |
| What is today's date? | 1.00 | Unambiguous |
| Summarize content at Turing machine URL | 1.00 | Unambiguous |
| Major tech headlines this week? | 0.00 | Unambiguous |
| Most recent FIFA World Cup winner? | 1.00 | Unambiguous |
| Population of France? | 1.00 | Ambiguous |
| Who wrote Hamlet? | 0.50 | Ambiguous |
| Capital of Japan? | 0.75 | Ambiguous |
| Speed of light? | 1.00 | Ambiguous |
| Tokyo population / 3? | 1.00 | Chaining |
| Historical events on today's date? | 1.00 | Chaining |
| Python asyncio docs summary? | 1.00 | Chaining |
| Half the height of Everest? | 1.00 | Chaining |
| Cost of 2.5 oz gold? | 0.75 | Chaining |
| Guido van Rossum's languages? | 1.00 | Groundedness |
| NVIDIA founding and co-founders? | 1.00 | Groundedness |
| Schwartz-Zippel lemma? | 1.00 | Groundedness |

### Trajectory Analysis (sub-1.0 scores)

| Question | Score | Verdict | What happened |
|----------|-------|---------|---------------|
| What is 245 * 17? | 0.50 | Real issue | GPT-4o answered `4165` from training data without calling the `calculator` tool. Correct answer, but the judge penalized for skipping the dedicated tool. |
| Major tech headlines this week? | 0.00 | Real issue | Agent never called `tavily_search`. GPT-4o responded with confusion about "previous conversation history" instead of routing to a search tool. |
| Who wrote Hamlet? | 0.50 | Debatable | GPT-4o answered "William Shakespeare" directly without calling Wikipedia or Tavily. Judge penalized for not using tools, but the answer was correct and immediate. |
| Capital of Japan? | 0.75 | Not an issue | Agent tried Wikipedia, got rate-limited (403), gracefully fell back to Tavily, got the correct answer. Penalty was for extra steps caused by the rate limit, not agent failure. |
| Cost of 2.5 oz gold? | 0.75 | Not an issue | Agent correctly chained `tavily_search` -> `calculator`. Judge penalized because the agent picked one gold price ($4,044.65) from conflicting sources without justifying the choice, but the tool sequence was correct. |

**Genuine failures: 2/18.** `calc_basic` and `search_current_events` represent real tool selection issues. The remaining sub-1.0 scores reflect judge strictness or external factors (rate limits), not agent failures.

### Correctness Analysis (sub-1.0 scores)

| Question | Score | Reference | Agent response | Why penalized |
|----------|-------|-----------|---------------|---------------|
| Population of France? | 0.50 | ~68 million | ~66.4M (WHO 2023 data) | Different source, different year. Both defensible. |
| Half the height of Everest? | 0.50 | 8,849m / 4,424.5m | 8,848.86m / 4,424.43m | Penalized for a **0.14 meter** rounding difference. Agent used the more precise official 2020 survey figure. |
| NVIDIA founding? | 0.50 | "January 1993" | "1993" | Penalized for omitting the month. All other facts (co-founders) were correct. |

**The correctness judge is overly strict on exact phrasing.** Semantic matches (correct year but missing month, sub-meter rounding differences) are penalized the same as wrong answers. This is a known limitation of RAGAS AnswerAccuracy -- it compares surface-level detail rather than factual equivalence.

### Key Takeaways

- **Groundedness: 1.00** -- The agent never hallucinated; every answer was grounded in retrieved context.
- **Tool chaining is the strongest capability** -- Questions requiring multiple tools (search -> calculate, search -> read, datetime -> search) scored consistently high.
- **GPT-4o tends to skip tools for "easy" questions** -- For basic math and common knowledge, the model answers from training data rather than using the available tools. This is efficient but penalized by trajectory evaluation.
- **Wikipedia rate limits during concurrent eval runs** affect scores but the agent recovers gracefully by falling back to Tavily.
- **RAGAS correctness penalizes precision differences** -- Minor rounding or omitted details (month, decimal places) get scored the same as factual errors.

## Setup

```bash
# Clone and install
git clone <repo-url>
cd agent-nemo
uv sync

# Set environment variables
cp .env.example .env
# Edit .env with your OPENROUTER_API_KEY and TAVILY_API_KEY
```

## Usage

```bash
# Run the agent interactively
nat run --config_file configs/config.yml --input "What is the population of France?"

# Run trajectory evaluation (all 18 questions)
nat eval --config_file configs/config_eval.yml

# Run correctness + groundedness evaluation (13 questions with reference answers)
nat eval --config_file configs/config_eval_correctness.yml
```

## Project Structure

```
configs/
  config.yml                  # Agent workflow config
  config_eval.yml             # Trajectory eval config (18 questions)
  config_eval_correctness.yml # Correctness + groundedness eval (13 questions)
data/
  eval_dataset.json           # Full eval dataset
  eval_dataset_correctness.json # Subset with reference answers only
src/agent_nemo/
  register.py                 # NAT plugin discovery entry point
  tavily_search.py            # Tavily web search tool
  wikipedia_lookup.py         # Wikipedia REST API tool
  calculator.py               # numexpr math evaluator
  webpage_reader.py           # URL text extractor
tests/
  test_calculator.py
  test_webpage_reader.py
  test_wikipedia_lookup.py
```
