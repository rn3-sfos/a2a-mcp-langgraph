from pydantic import SecretStr
from langchain_openai.chat_models import ChatOpenAI
from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent
from langchain_core.messages import AIMessage, ToolMessage

from agents.utils import remove_think_tags

from datetime import datetime
import asyncio


class ResearchAgent:
    def __init__(self) -> None:
        llm = ChatOpenAI(
            disable_streaming=True,
            model="Qwen/Qwen3-8B",
            temperature=0.6,
            api_key=SecretStr("dummy"),
            base_url="http://10.0.1.1:9080/v3",
            presence_penalty=1.0,
            streaming=False,
            top_p=0.95,
        )
        tools = asyncio.run(
            load_mcp_tools(
                connection={
                    "url": "http://127.0.0.1:10090/mcp",
                    "transport": "streamable_http",
                },
                session=None,
            )
        )
        self.agent = create_react_agent(
            model=llm,
            tools=tools,
            prompt="/think\nYou are a research assistant. Your job is to research and provide information on the topic user is looking for. Create a step by step plan, execute the plan one step at a time to ensure a complete answer. Do not use your knowledge and only use the information from tool responses. Present the research to the user in a very concise, well structured format.",
        )

    async def stream(self, user_query: str, context_id: str):
        final_query = f"Metadata:\nCurrent time: {datetime.now().isoformat()}\nUser Query: {user_query}"
        async for message, _ in self.agent.astream(
            input={"messages": [("user", final_query)]},
            config={"configurable": {"thread_id": context_id}},
            stream_mode="messages",
        ):
            if type(message) == AIMessage:
                if message.tool_calls:
                    yield (message.tool_calls, "tool_request", False)
                else:
                    yield (remove_think_tags(message.content).strip(), "ai", True)
            elif type(message) == ToolMessage:
                yield (message.content, "tool_response", False)
