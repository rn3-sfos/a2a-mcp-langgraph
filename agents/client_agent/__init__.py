from langgraph.prebuilt import create_react_agent
from langchain_openai.chat_models import ChatOpenAI
from langchain_core.tools import StructuredTool
from langchain_core.messages import AIMessageChunk, ToolMessage

from a2a.client import A2ACardResolver, ClientFactory, ClientConfig, Client
from a2a.types import (
    AgentCard,
    Message,
    Part,
    TextPart,
    DataPart,
    Role,
    TaskStatusUpdateEvent,
)
from httpx import AsyncClient
from pydantic import SecretStr, BaseModel
from uuid import uuid4
from json import dumps
from typing import TypedDict


class AgentInfo(TypedDict):
    card: AgentCard
    client: Client


class AgentTask(BaseModel):
    task: str


def send_message(client: Client):
    async def func(task: str):
        result = "\n"
        async for _, u in client.send_message(
            Message(
                message_id=str(uuid4()),
                parts=[Part(root=TextPart(text=task))],
                role=Role.user,
            )
        ):
            if type(u) == TaskStatusUpdateEvent and u.final:
                if u.status.message:
                    for part in u.status.message.parts:
                        if type(part.root) == TextPart:
                            result += part.root.text
                        elif type(part.root) == DataPart:
                            result += dumps(part.root.data)
        return result

    return func


def agents_to_langgraph_tools(agents: list[AgentInfo]):
    return [
        StructuredTool(
            name=agent["card"].name,
            description=agent["card"].description,
            coroutine=send_message(agent["client"]),
            args_schema=AgentTask,
        )
        for agent in agents
    ]


async def setup_and_run(agent_urls: list[str]):
    agent_info: list[AgentInfo] = []
    async with AsyncClient() as client:
        client_factory = ClientFactory(config=ClientConfig())
        for agent_url in agent_urls:
            resolver = A2ACardResolver(httpx_client=client, base_url=agent_url)
            agent_card = await resolver.get_agent_card()
            agent_client = client_factory.create(card=agent_card)
            agent_info.append(AgentInfo(card=agent_card, client=agent_client))

    tools = agents_to_langgraph_tools(agents=agent_info)
    llm = ChatOpenAI(
        disable_streaming=False,
        model="Qwen/Qwen3-8B",
        temperature=0.6,
        api_key=SecretStr("dummy"),
        base_url="http://10.0.1.1:9080/v3",
        presence_penalty=1.0,
        streaming=True,
        top_p=0.95,
    )
    agent = create_react_agent(
        model=llm,
        tools=tools,
        prompt="/think\nYou are a personal assistant to the user. Your job is to use the provided tools to answer the user query. Break down the user query into a list of tasks. Execute each task, one at a time, to ensure a detailed and complete answer. Do not use your knowledge and only use the tool responses. Present the answer to the user in a well structured format.",
    )
    while True:
        print("=" * 50)
        try:
            async for message, _ in agent.astream(
                input={"messages": ("user", input("User: "))},
                stream_mode="messages",
            ):
                if type(message) == AIMessageChunk:
                    if message.tool_call_chunks:
                        print(
                            "\n".join(
                                [dumps(chunk) for chunk in message.tool_call_chunks]
                            )
                        )
                        print("-" * 50)
                    else:
                        print(message.content, end="", flush=True)
                elif type(message) == ToolMessage:
                    print(message.content)
                    print("-" * 50)
            print()
        except Exception as e:
            print(e)
            exit(0)
