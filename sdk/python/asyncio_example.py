"""Run one synchronous extraction from asyncio, entirely offline."""

import asyncio
from types import SimpleNamespace


class DemoClient:
    def extract(self, url, *, schema):
        return SimpleNamespace(data={"title": "Example Domain"})


async def extract_title(client):
    result = await asyncio.to_thread(
        client.extract, "https://example.com", schema={"title": "string"}
    )
    return result.data["title"]


if __name__ == "__main__":
    print(asyncio.run(extract_title(DemoClient())))
