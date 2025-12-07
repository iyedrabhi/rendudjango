from mcp.server.fastmcp import FastMCP

mcp = FastMCP(name="MCP-3IA4")

@mcp.tool()
def say_hello():
    """function to say hello"""
    return "Hello from MCP-3IA4!"
if __name__ == "__main__":
    mcp.run(transport="stdio")
