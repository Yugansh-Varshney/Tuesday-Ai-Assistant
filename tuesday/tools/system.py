import datetime
import platform
import psutil
import logging

logger = logging.getLogger("tuesday-system-tools")

def register(mcp):
    @mcp.tool()
    async def get_current_time() -> str:
        """Returns the current system time and date."""
        now = datetime.datetime.now()
        return now.strftime("It is currently %A, %B %d, %Y at %I:%M %p")

    @mcp.tool()
    async def get_system_info() -> str:
        """Returns basic system diagnostics (CPU, RAM, OS)."""
        logger.info("Running system diagnostics")
        os_info = platform.system() + " " + platform.release()
        cpu_usage = psutil.cpu_percent(interval=0.1)
        ram = psutil.virtual_memory()
        ram_gb_total = round(ram.total / (1024**3), 2)
        ram_percent = ram.percent
        
        return (f"System OS: {os_info}. "
                f"CPU Load: {cpu_usage}%. "
                f"Memory: {ram_percent}% used of {ram_gb_total}GB total.")
