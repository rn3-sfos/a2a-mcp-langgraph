from agents.currency_exchange_agent import CurrencyAgentExecutor
from agents.research_agent import ResearchAgentExecutor
from agents.client_agent import setup_and_run

from a2a.server.apps import A2AStarletteApplication
from a2a.types import AgentCard, AgentCapabilities, AgentSkill
from a2a.server.request_handlers.default_request_handler import DefaultRequestHandler
from a2a.server.tasks import (
    InMemoryTaskStore,
    BasePushNotificationSender,
    InMemoryPushNotificationConfigStore,
)
from httpx import AsyncClient
from threading import Thread
import asyncio, uvicorn
from time import sleep


def setup_research_agent(host: str = "127.0.0.1", port: int = 10080):
    agent_card = AgentCard(
        capabilities=AgentCapabilities(streaming=True, push_notifications=True),
        description="Helps in researching any information using the web. Takes a topic to research as input.",
        name="research_agent",
        skills=[
            AgentSkill(
                description="Finds the latest, up-to-date information on topics such as current events, recent facts, trending topics, or time-sensitive data",
                id="web_search",
                name="Web Search",
                tags=["web search", "internet search"],
            )
        ],
        default_input_modes=["text"],
        default_output_modes=["text"],
        url=f"http://{host}:{port}",
        version="0.0.1",
    )
    push_config_store = InMemoryPushNotificationConfigStore()
    default_request_handlers = DefaultRequestHandler(
        agent_executor=ResearchAgentExecutor(),
        task_store=InMemoryTaskStore(),
        push_config_store=push_config_store,
        push_sender=BasePushNotificationSender(
            httpx_client=AsyncClient(), config_store=push_config_store
        ),
    )
    agent_server = A2AStarletteApplication(
        agent_card=agent_card, http_handler=default_request_handlers
    )
    uvicorn.run(agent_server.build(), host=host, port=port)


def setup_currency_agent(host: str = "127.0.0.1", port: int = 10081):
    agent_card = AgentCard(
        capabilities=AgentCapabilities(streaming=True, push_notifications=True),
        description="Helps with any requests related to currency conversions or exchanges",
        name="currency_exchange_agent",
        skills=[
            AgentSkill(
                description="helps in converting currencies for a given day",
                id="convert_currency",
                name="Convert currency",
                tags=["currency conversion", "currency exchange"],
            )
        ],
        default_input_modes=["text"],
        default_output_modes=["text"],
        url=f"http://{host}:{port}",
        version="0.0.1",
    )
    push_config_store = InMemoryPushNotificationConfigStore()
    default_request_handlers = DefaultRequestHandler(
        agent_executor=CurrencyAgentExecutor(),
        task_store=InMemoryTaskStore(),
        push_config_store=push_config_store,
        push_sender=BasePushNotificationSender(
            httpx_client=AsyncClient(), config_store=push_config_store
        ),
    )
    agent_server = A2AStarletteApplication(
        agent_card=agent_card, http_handler=default_request_handlers
    )
    uvicorn.run(agent_server.build(), host=host, port=port)


def setup_client():
    sleep(5)
    AGENT_URLS = ["http://127.0.0.1:10080", "http://127.0.0.1:10081"]
    asyncio.run(setup_and_run(AGENT_URLS))


def main():
    threads = [
        Thread(target=setup_research_agent, daemon=True),
        Thread(target=setup_currency_agent, daemon=True),
        Thread(target=setup_client, daemon=True),
    ]

    for t in threads:
        t.start()

    for t in threads:
        t.join()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        exit(0)
