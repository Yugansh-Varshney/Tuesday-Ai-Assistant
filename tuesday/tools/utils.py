import logging
import json

logger = logging.getLogger("tuesday-utils-tools")

def register(mcp):
    @mcp.tool()
    async def format_json(data_str: str) -> str:
        """Pretty prints a JSON string for logging or readability."""
        try:
            parsed = json.loads(data_str)
            return json.dumps(parsed, indent=2)
        except Exception as e:
            return f"Failed to format JSON: {str(e)}"
