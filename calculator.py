from mcp.server.fastmcp import FastMCP

mcp = FastMCP(name="calculator")

@mcp.tool()
def add(a: float, b: float) -> float:
    """add two numbers"""
    return a+b
def substract(a: float, b: float) -> float:
    """subtract two numbers"""
    return a-b
def multiply(a: float, b: float) -> float:
    """multiply two numbers"""
    return a*b
def divide(a: float, b: float) -> float:
    """divide two numbers"""
    if b == 0:
        raise ValueError("Cannot divide by zero")
    return a/b
if __name__ == "__main__":
    mcp.run(transport="stdio")


