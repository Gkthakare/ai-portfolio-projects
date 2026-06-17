# Project 4 — AI agent system (LangChain + tools)

## What it does

Given a **high-level goal** string, a **tool-calling agent** plans and executes steps using:

- **DuckDuckGo search** (`DuckDuckGoSearchRun`) for fresh web facts
- **Calculator** (safe arithmetic via AST evaluation; no arbitrary `eval`)
- **read_workspace_file** — reads UTF-8 text under `AGENT_WORKSPACE` with path confinement

LangChain’s `AgentExecutor` runs the loop; `verbose=True` prints tool calls; `intermediate_steps` are logged in `runner.py`.

## Layout

```
ai-agent-system/
  agent/
    tools.py       # tool definitions
    runner.py      # agent construction + logging
  agent_workspace/
    sample_notes.txt
  main.py          # demo goal
  requirements.txt
  .env.example
```

## Configuration

Copy `.env.example` → `.env`:

- `OPENAI_API_KEY` (required)
- `OPENAI_MODEL` (default `gpt-4o-mini`)
- `AGENT_WORKSPACE` (default `./agent_workspace`)

## Run

```bash
cd ai-agent-system
pip install -r requirements.txt
python main.py
```

Edit `main.py` to change the demo goal.

## Example goal (built in)

The sample asks for a **5-day Vietnam plan** while nudging the model to:

- use **search** for travel/visa facts,
- use **calculator** for budget math,
- read **`sample_notes.txt`** for seeded local hints.

## Flow (how to explain this in interviews)

1. **User goal** enters as natural language.
2. **LLM** chooses a tool call (or answers if no tool needed).
3. **Runtime** executes the tool, returns **observation** text.
4. **LLM** continues until it produces a final structured answer.
5. **Logs** capture each tool name, inputs, and truncated observations.

## Safety notes

- Web search can return noisy results; production agents need allowlists, caching, and citations.
- The calculator only supports numeric AST nodes (no attribute access, no function calls).
- File reader is limited to paths **inside** the resolved workspace (`relative_to` check).

## Concepts demonstrated

- Tool calling / function calling pattern
- Planning vs single-shot prompting
- Observability via verbose executor + custom step logging

## Deployment

Often run as a **worker** (queue job) or **internal API** with authenticated callers; see [05-DEPLOYMENT.md](05-DEPLOYMENT.md).
