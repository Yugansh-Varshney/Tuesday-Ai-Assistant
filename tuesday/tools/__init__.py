from . import web, system, utils, mac

def register_all(mcp):
    web.register(mcp)
    system.register(mcp)
    utils.register(mcp)
    mac.register(mcp)
