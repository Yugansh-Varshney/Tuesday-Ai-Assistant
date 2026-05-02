import logging
from fastmcp import FastMCP
from tuesday.tools import register_all

# Set up basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("tuesday-server")

def main():
    logger.info("Initializing F.R.I.D.A.Y (Tuesday Variant) MCP Server...")
    
    # Initialize the FastMCP server
    mcp = FastMCP("Tuesday-Server")
    
    # Register all our tool plugins
    register_all(mcp)
    
    logger.info("Starting SSE server on port 8000...")
    # Run the server with SSE transport on port 8000
    mcp.run(transport='sse')

if __name__ == "__main__":
    main()
