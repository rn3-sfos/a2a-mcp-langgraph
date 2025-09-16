from a2a.server.agent_execution import AgentExecutor
from a2a.server.agent_execution.context import RequestContext
from a2a.server.events.event_queue import EventQueue
from a2a.utils import new_task, new_agent_text_message
from a2a.utils.errors import ServerError
from a2a.server.tasks import TaskUpdater
from a2a.types import (
    Part,
    DataPart,
    TextPart,
    TaskState,
    InternalError,
    UnsupportedOperationError,
)

from agents.currency_exchange_agent.agent import CurrencyExchangeAgent


class CurrencyAgentExecutor(AgentExecutor):
    def __init__(self) -> None:
        self.agent = CurrencyExchangeAgent()

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        query = context.get_user_input()
        task = context.current_task
        if not task:
            task = new_task(context.message)
            await event_queue.enqueue_event(task)
        updater = TaskUpdater(
            event_queue=event_queue, task_id=task.id, context_id=task.context_id
        )
        try:
            async for message, message_type, is_final in self.agent.stream(
                user_query=query, context_id=task.context_id
            ):
                if message_type == "tool_request":
                    await updater.add_artifact(
                        name="Tool",
                        parts=[Part(root=DataPart(data=tool)) for tool in message],
                    )
                elif message_type == "tool_response":
                    await updater.add_artifact(
                        name="Tool Response",
                        parts=(
                            [
                                Part(root=TextPart(text=tool_response))
                                for tool_response in message
                            ]
                            if type(message) == list
                            else [Part(root=TextPart(text=message))]
                        ),
                    )
                else:
                    if is_final:
                        await updater.update_status(
                            state=TaskState.completed,
                            message=new_agent_text_message(
                                text=message,
                                context_id=task.context_id,
                                task_id=task.id,
                            ),
                            final=True,
                        )
                    else:
                        await updater.update_status(
                            state=TaskState.working,
                            message=new_agent_text_message(
                                text=message,
                                context_id=task.context_id,
                                task_id=task.id,
                            ),
                            final=False,
                        )
        except Exception as e:
            raise ServerError(error=InternalError()) from e

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:
        raise ServerError(error=UnsupportedOperationError())
