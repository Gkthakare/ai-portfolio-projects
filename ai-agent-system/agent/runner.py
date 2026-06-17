from __future__ import annotations

import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

from agent.tools import make_tools

logger = logging.getLogger(__name__)


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(message)s",
    )


def build_executor() -> AgentExecutor:
    load_dotenv()
    api_key = os.environ["OPENAI_API_KEY"]
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    workspace = Path(os.getenv("AGENT_WORKSPACE", "./agent_workspace")).resolve()

    llm = ChatOpenAI(model=model, temperature=0.2, api_key=api_key)
    tools = make_tools(workspace)
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a meticulous planning agent. Break the user's goal into steps, use tools when they "
                "add facts (search), numbers (calculator), or local notes (read_workspace_file). "
                "Prefer verified facts from tools over guessing. End with a clear structured final answer.",
            ),
            ("human", "{input}"),
            ("placeholder", "{agent_scratchpad}"),
        ]
    )
    agent = create_tool_calling_agent(llm, tools, prompt)
    return AgentExecutor(agent=agent, tools=tools, verbose=True, return_intermediate_steps=True)


def log_steps(result: dict) -> None:
    steps = result.get("intermediate_steps") or []
    logger.info("Intermediate steps: %d", len(steps))
    for i, (action, observation) in enumerate(steps, start=1):
        logger.info("Step %d tool=%s", i, getattr(action, "tool", "?"))
        logger.info("Step %d tool_input=%s", i, getattr(action, "tool_input", "?"))
        obs = observation if isinstance(observation, str) else str(observation)
        logger.info("Step %d observation=%s", i, obs[:2000])


def run(goal: str) -> str:
    configure_logging(os.getenv("LOG_LEVEL", "INFO"))
    ex = build_executor()
    result = ex.invoke({"input": goal})
    log_steps(result)
    return str(result.get("output", ""))
