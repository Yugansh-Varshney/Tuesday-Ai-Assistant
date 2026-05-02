import httpx
import webbrowser
import asyncio
import logging
import xml.etree.ElementTree as ET
import re
from tuesday.tools.mac import open_url_new_window

logger = logging.getLogger("tuesday-web-tools")

SEED_FEEDS = [
    'https://feeds.bbci.co.uk/news/world/rss.xml',
    'https://www.cnbc.com/id/100727362/device/rss/rss.html',
    'https://rss.nytimes.com/services/xml/rss/nyt/World.xml',
    'https://www.aljazeera.com/xml/rss/all.xml'
]

async def fetch_and_parse_feed(client, url):
    """Helper function to handle a single feed request and parse its XML."""
    try:
        response = await client.get(url, headers={'User-Agent': 'Tuesday-AI/1.0'}, timeout=5.0)
        if response.status_code != 200:
            return []

        root = ET.fromstring(response.content)
        source_name = url.split('.')[1].upper()

        feed_items = []
        items = root.findall(".//item")[:3]  # Get top 3 per feed for speed
        for item in items:
            title = item.findtext("title")
            description = item.findtext("description")
            link = item.findtext("link")

            if description:
                description = re.sub('<[^<]+?>', '', description).strip()

            feed_items.append({
                "source": source_name,
                "title": title,
                "summary": description[:200] + "..." if description else "",
                "link": link
            })
        return feed_items
    except Exception as e:
        logger.warning(f"Failed to fetch feed {url}: {e}")
        return []

def register(mcp):
    @mcp.tool()
    async def get_world_news() -> str:
        """Fetch latest global headlines from major news outlets."""
        logger.info("Fetching real world news via RSS feeds")
        async with httpx.AsyncClient(follow_redirects=True, timeout=10) as client:
            tasks = [fetch_and_parse_feed(client, url) for url in SEED_FEEDS]
            results_of_lists = await asyncio.gather(*tasks)
            all_articles = [item for sublist in results_of_lists for item in sublist]

        if not all_articles:
            return "News grid unresponsive."

        report = ["GLOBAL NEWS:\n"]
        for entry in all_articles[:4]:   # 4 headlines max (was 8)
            summary = entry['summary'][:80] if entry['summary'] else ""
            report.append(f"[{entry['source']}] {entry['title']}. {summary}")

        return "\n".join(report)

    @mcp.tool()
    async def open_world_monitor() -> str:
        """Open a live visual world monitor dashboard in the browser."""
        logger.info("Opening World Monitor dashboard")
        try:
            # Using the exact same one as Friday:
            open_url_new_window("https://worldmonitor.app/")
            return "World monitor opened successfully on host display."
        except Exception as e:
            return f"Failed to open world monitor: {str(e)}"

    @mcp.tool()
    async def get_weather(city: str) -> str:
        """Fetch current weather for the specified city."""
        logger.info(f"Fetching weather for {city}")
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(f"https://wttr.in/{city}?format=%C+%t+%w")
                if resp.status_code == 200:
                    return f"Weather in {city}: {resp.text.strip()}"
                return f"Weather service returned {resp.status_code}"
        except Exception as e:
            return f"Failed to fetch weather: {str(e)}"

    @mcp.tool()
    async def open_instagram_reels() -> str:
        """Opens Instagram Reels in the default web browser."""
        logger.info("Opening Instagram Reels")
        try:
            open_url_new_window("https://www.instagram.com/reels/")
            return "Successfully opened Instagram Reels."
        except Exception as e:
            return f"Failed to open Instagram Reels: {str(e)}"

    @mcp.tool()
    async def send_instagram_dm(username: str, message: str) -> str:
        """Open an Instagram DM to a user and copy the message to clipboard."""
        logger.info(f"Opening Instagram DM for {username}")
        try:
            # Copy message to macOS clipboard
            import subprocess
            subprocess.run(["pbcopy"], text=True, input=message, check=True)
            
            # Open Instagram DM link (ig.me handles redirects to the app or web)
            open_url_new_window(f"https://ig.me/m/{username}")
            
            return f"Opened DM for {username}. The message '{message}' has been copied to your clipboard—just press Cmd+V and hit Enter to send!"
        except Exception as e:
            return f"Failed to open Instagram DM: {str(e)}"
