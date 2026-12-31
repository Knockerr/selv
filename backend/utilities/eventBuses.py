import asyncio
from typing import Callable
from uuid import UUID

from loguru import logger


class EventBus:
    def __init__(self):
        self.subscribers: list[Callable] = []
        self.currentVal = None

    def setValue(self, currentValue: str or dict or None = None):
        self.currentVal = currentValue

    def subscribe(self, callback: Callable):
        self.subscribers.append(callback)
        if self.currentVal is not None:
            _ = asyncio.create_task(callback(self.currentVal))

    def unsubscribe(self, callback: Callable):
        self.subscribers.remove(callback)

    async def broadcast(self, data: str or dict):
        self.currentVal = data
        logger.info(f"BROADCASTING : {data}")
        for subscriber in self.subscribers:
            await subscriber(data)


serversStatesBuses: dict[UUID, EventBus] = {}
errorBus = EventBus()
creationBus = EventBus()


def getServerBus(uuid):
    """
    defaultValue will only be used if no EventBus exists for uuid
    """
    if uuid not in serversStatesBuses:
        serversStatesBuses[uuid] = EventBus()
    return serversStatesBuses[uuid]

def getCreationBus():
    return creationBus
