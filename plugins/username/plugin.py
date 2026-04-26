import asyncio

from plugins.base import BasePlugin

from core.username_lookup import lookup_username


class UsernamePlugin(BasePlugin):
    name = "username_lookup"

    async def run(self, username, context=None):
        payload = await asyncio.to_thread(lookup_username, username)
        return {
            "results": payload["results"],
            "enrichment": {
                "variants_checked": payload["variants_checked"],
                "fingerprints": payload["fingerprints"],
            },
            "graph": payload["graph"],
            "media": payload["media"],
        }
