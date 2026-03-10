# app/agents/base_agent.py
"""
Base Agent class using OpenAI function-calling / tool-use pattern.
"""
import json
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional, Callable
from openai import AsyncOpenAI
from loguru import logger
from app.config import settings


class BaseAgent(ABC):
    """
    Abstract base for all AI agents.
    Each agent has a role, a set of tools, and a memory buffer.
    """

    def __init__(
        self,
        name: str,
        role: str,
        tools: Optional[List[Dict]] = None,
        memory_limit: int = 20,
    ):
        self.name = name
        self.role = role
        self.tools = tools or []
        self.memory: List[Dict] = []
        self.memory_limit = memory_limit
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self._tool_handlers: Dict[str, Callable] = {}

    def register_tool(self, name: str, handler: Callable):
        """Register a Python function as a callable tool."""
        self._tool_handlers[name] = handler

    def _add_to_memory(self, role: str, content: str):
        self.memory.append({"role": role, "content": content})
        if len(self.memory) > self.memory_limit:
            # Keep system + last N messages
            self.memory = self.memory[-self.memory_limit:]

    async def run(self, user_input: str, context: Optional[Dict] = None) -> str:
        """
        Main agent loop: send message → handle tool calls → return final response.
        """
        self._add_to_memory("user", user_input)

        messages = [
            {"role": "system", "content": self._build_system_prompt(context)},
            *self.memory,
        ]

        max_iterations = 5
        for iteration in range(max_iterations):
            try:
                kwargs = {
                    "model": settings.OPENAI_MODEL,
                    "messages": messages,
                    "max_tokens": settings.OPENAI_MAX_TOKENS,
                    "temperature": 0.3,
                }
                if self.tools:
                    kwargs["tools"] = self.tools
                    kwargs["tool_choice"] = "auto"

                response = await self.client.chat.completions.create(**kwargs)
                message = response.choices[0].message

                # Check for tool calls
                if message.tool_calls:
                    messages.append(message.model_dump())
                    tool_results = await self._execute_tool_calls(message.tool_calls)
                    messages.extend(tool_results)
                else:
                    # Final response
                    final_content = message.content or ""
                    self._add_to_memory("assistant", final_content)
                    return final_content

            except Exception as e:
                logger.error(f"Agent {self.name} run error: {e}")
                return f"Error: {str(e)}"

        return "Max iterations reached. Please simplify your request."

    async def _execute_tool_calls(self, tool_calls) -> List[Dict]:
        """Execute tool calls and return results as messages."""
        results = []
        for tc in tool_calls:
            tool_name = tc.function.name
            try:
                args = json.loads(tc.function.arguments)
                handler = self._tool_handlers.get(tool_name)
                if handler:
                    import asyncio
                    if asyncio.iscoroutinefunction(handler):
                        result = await handler(**args)
                    else:
                        result = handler(**args)
                    content = json.dumps(result) if not isinstance(result, str) else result
                else:
                    content = json.dumps({"error": f"Tool '{tool_name}' not registered"})
            except Exception as e:
                logger.error(f"Tool call error ({tool_name}): {e}")
                content = json.dumps({"error": str(e)})

            results.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "name": tool_name,
                "content": content,
            })
        return results

    def _build_system_prompt(self, context: Optional[Dict]) -> str:
        base = f"""You are {self.name}, a specialized AI agent for cross-border e-commerce.
Your role: {self.role}

Guidelines:
- Always provide actionable, data-driven recommendations
- Be concise and structured in responses
- Use metrics and numbers when available
- Flag risks and opportunities clearly
- Format responses in Markdown when appropriate
"""
        if context:
            base += f"\nCurrent Context:\n{json.dumps(context, indent=2)}"
        return base

    def clear_memory(self):
        self.memory = []

    @abstractmethod
    def get_capabilities(self) -> List[str]:
        pass
