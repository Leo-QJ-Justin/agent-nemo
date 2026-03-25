# agent-nemo

A multi-tool search agent built on the [NVIDIA NeMo Agent Toolkit (NAT)](https://github.com/NVIDIA/NeMo-Agent-Toolkit), evaluated using NAT's trajectory and RAGAS evaluation framework.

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

### Key Observations

- **Groundedness: 1.00** -- The agent never hallucinated; all answers were grounded in retrieved context.
- **Tool chaining worked well** -- Questions requiring multiple tools (search -> calculate, search -> read) scored consistently high.
- **Ambiguous tool selection is the hardest problem** -- When Wikipedia and Tavily both apply, the agent's tool choice is sometimes suboptimal (Wikipedia rate limits during concurrent evals made this worse).
- **calc_basic scored 0.50 on trajectory** -- GPT-4o answered `245 * 17` from training data without calling the calculator tool. Correct answer, but the trajectory evaluator penalized skipping the tool.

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
