import asyncio

from plugins.base import BasePlugin

from core.phone_lookup import analyze_phone_number
from core.result_utils import build_result


class PhonePlugin(BasePlugin):
    name = "phone_metadata"

    async def run(self, phone_number, context=None):
        phone_data = await asyncio.to_thread(analyze_phone_number, phone_number)
        result = build_result(
            source="local_parser",
            url="",
            evidence=phone_data,
            confidence_score=80,
            explanation="The number was normalized and matched against a public country-code mapping.",
            limitations=[
                "No account discovery or identity correlation is performed for phone numbers.",
                "Carrier, breach, and social-account linking are intentionally excluded.",
            ],
            linked_entities=[phone_data["normalized"]],
        )
        return {
            "results": [result],
            "enrichment": {"normalized": phone_data["normalized"]},
            "links": [(phone_data["normalized"], "normalized value")],
        }
