from fastmcp import FastMCP
import random
import json
# http://localhost:6274/?MCP_PROXY_AUTH_TOKEN=027f4f87709cf9fee95b50dcb9d27c7d9892ec4e46f25b174a3c00adfcbff832
mcp=FastMCP(name="Simple Calculator Server")

@mcp.tool
def add(a:int,b:int)->int:
    """
    Add two numbers together.
    
    Args:
        a:First Number
        b:Second Numer
    
    Returns:
        The sum of the a and b
    """
    return a+b

@mcp.tool
def random_number(min:int=1,max:int=100)->int:
    """
    Generate a random number between min and max.
    
    Args:
        min: Minimum value
        max: Maximum value
    
    Returns:
        A random integer between min and max.
    """
    return random.randint(min,max)


if __name__=="__main__":
    #This is for STDIO
        #mcp.run()
    #This is for HTTP
    mcp.run(transport="http",host="0.0.0.0",port=8000)