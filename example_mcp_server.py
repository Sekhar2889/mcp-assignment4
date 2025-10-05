# basic import 
from mcp.server.fastmcp import FastMCP, Image
from mcp.server.fastmcp.prompts import base
from mcp.types import TextContent
from PIL import Image as PILImage
import math
import sys
import time
import platform

# Import platform-specific modules
if platform.system() == "Darwin":  # macOS
    try:
        from appscript import app, k
    except ImportError:
        print("Warning: appscript not available. Install with: pip install appscript")
        app = None
        k = None

# instantiate an MCP server client
mcp = FastMCP("Calculator")

# Global variables for applications
textedit_app = None

# DEFINE TOOLS

#addition tool
@mcp.tool()
def add(a: int, b: int) -> int:
    """Add two numbers"""
    print("CALLED: add(a: int, b: int) -> int:")
    return int(a + b)

@mcp.tool()
def add_list(numbers: list) -> int:
    """Add all numbers in a list"""
    print("CALLED: add(numbers: list) -> int:")
    return sum(numbers)

# subtraction tool
@mcp.tool()
def subtract(a: int, b: int) -> int:
    """Subtract two numbers"""
    print("CALLED: subtract(a: int, b: int) -> int:")
    return int(a - b)

# multiplication tool
@mcp.tool()
def multiply(a: int, b: int) -> int:
    """Multiply two numbers"""
    print("CALLED: multiply(a: int, b: int) -> int:")
    return int(a * b)

#  division tool
@mcp.tool() 
def divide(a: int, b: int) -> float:
    """Divide two numbers"""
    print("CALLED: divide(a: int, b: int) -> float:")
    return float(a / b)

# power tool
@mcp.tool()
def power(a: int, b: int) -> int:
    """Power of two numbers"""
    print("CALLED: power(a: int, b: int) -> int:")
    return int(a ** b)

# square root tool
@mcp.tool()
def sqrt(a: int) -> float:
    """Square root of a number"""
    print("CALLED: sqrt(a: int) -> float:")
    return float(a ** 0.5)

# cube root tool
@mcp.tool()
def cbrt(a: int) -> float:
    """Cube root of a number"""
    print("CALLED: cbrt(a: int) -> float:")
    return float(a ** (1/3))

# factorial tool
@mcp.tool()
def factorial(a: int) -> int:
    """factorial of a number"""
    print("CALLED: factorial(a: int) -> int:")
    return int(math.factorial(a))

# log tool
@mcp.tool()
def log(a: int) -> float:
    """log of a number"""
    print("CALLED: log(a: int) -> float:")
    return float(math.log(a))

# remainder tool
@mcp.tool()
def remainder(a: int, b: int) -> int:
    """remainder of two numbers divison"""
    print("CALLED: remainder(a: int, b: int) -> int:")
    return int(a % b)

# sin tool
@mcp.tool()
def sin(a: int) -> float:
    """sin of a number"""
    print("CALLED: sin(a: int) -> float:")
    return float(math.sin(a))

# cos tool
@mcp.tool()
def cos(a: int) -> float:
    """cos of a number"""
    print("CALLED: cos(a: int) -> float:")
    return float(math.cos(a))

# tan tool
@mcp.tool()
def tan(a: int) -> float:
    """tan of a number"""
    print("CALLED: tan(a: int) -> float:")
    return float(math.tan(a))

# mine tool
@mcp.tool()
def mine(a: int, b: int) -> int:
    """special mining tool"""
    print("CALLED: mine(a: int, b: int) -> int:")
    return int(a - b - b)

@mcp.tool()
def create_thumbnail(image_path: str) -> Image:
    """Create a thumbnail from an image"""
    print("CALLED: create_thumbnail(image_path: str) -> Image:")
    img = PILImage.open(image_path)
    img.thumbnail((100, 100))
    return Image(data=img.tobytes(), format="png")

@mcp.tool()
def strings_to_chars_to_int(string: str) -> list[int]:
    """Return the ASCII values of the characters in a word"""
    print("CALLED: strings_to_chars_to_int(string: str) -> list[int]:")
    return [int(ord(char)) for char in string]

@mcp.tool()
def int_list_to_exponential_sum(int_list: list) -> float:
    """Return sum of exponentials of numbers in a list"""
    print("CALLED: int_list_to_exponential_sum(int_list: list) -> float:")
    return sum(math.exp(i) for i in int_list)

@mcp.tool()
def fibonacci_numbers(n: int) -> list:
    """Return the first n Fibonacci Numbers"""
    print("CALLED: fibonacci_numbers(n: int) -> list:")
    if n <= 0:
        return []
    fib_sequence = [0, 1]
    for _ in range(2, n):
        fib_sequence.append(fib_sequence[-1] + fib_sequence[-2])
    return fib_sequence[:n]




@mcp.tool()
async def open_textedit() -> dict:
    """Open TextEdit application on macOS"""
    global textedit_app
    try:
        if platform.system() == "Darwin":  # macOS
            if app is None:
                return {
                    "content": [
                        TextContent(
                            type="text",
                            text="Error: appscript library not available. Install with: pip install appscript"
                        )
                    ]
                }
            
            # Launch TextEdit using appscript
            textedit_app = app('TextEdit')
            textedit_app.activate()
            time.sleep(1)  # Allow time for TextEdit to launch
            
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="TextEdit opened successfully on macOS"
                    )
                ]
            }
        else:  # Windows (fallback)
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="TextEdit is only available on macOS"
                    )
                ]
            }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error opening TextEdit: {str(e)}"
                )
            ]
        }

@mcp.tool()
async def draw_textedit_rectangle() -> dict:
    """Draw a rectangle in TextEdit using AppleScript"""
    global textedit_app
    try:
        if not textedit_app:
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="TextEdit is not open. Please call open_textedit first."
                    )
                ]
            }
        
        if platform.system() == "Darwin":  # macOS
            try:
                import subprocess
                
                # Create AppleScript to add a rectangle in TextEdit
                applescript = '''
                tell application "TextEdit"
                    activate
                    set newDoc to make new document
                    
                    -- Set the document to rich text mode
                    set text of newDoc to "┌─────────────────────────────────────────────────────────────────┐" & return & "│                                                             │" & return & "│                                                             │" & return & "│                                                             │" & return & "│                                                             │" & return & "└─────────────────────────────────────────────────────────────────┘"
                    
                    -- Format the text to look like a rectangle
                    set font of text of newDoc to "Courier New"
                    set size of text of newDoc to 24
                end tell
                '''
                
                # Execute the AppleScript
                result = subprocess.run(['osascript', '-e', applescript], 
                                      capture_output=True, text=True, timeout=10)
                
                if result.returncode == 0:
                    return {
                        "content": [
                            TextContent(
                                type="text",
                                text="Rectangle drawn successfully in TextEdit on macOS"
                            )
                        ]
                    }
                else:
                    return {
                        "content": [
                            TextContent(
                                type="text",
                                text=f"AppleScript error: {result.stderr}"
                            )
                        ]
                    }
            except Exception as e:
                return {
                    "content": [
                        TextContent(
                            type="text",
                            text=f"Error drawing rectangle in TextEdit on macOS: {str(e)}"
                        )
                    ]
                }
        else:  # Windows (fallback)
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="TextEdit is only available on macOS"
                    )
                ]
            }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error drawing rectangle in TextEdit: {str(e)}"
                )
            ]
        }

@mcp.tool()
async def add_textedit_text(text: str) -> dict:
    """Add text inside the rectangle in TextEdit"""
    global textedit_app
    try:
        if not textedit_app:
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="TextEdit is not open. Please call open_textedit first."
                    )
                ]
            }
        
        if platform.system() == "Darwin":  # macOS
            try:
                import subprocess
                
                # Create AppleScript to add text inside a perfectly aligned rectangle
                applescript = f'''
                tell application "TextEdit"
                    activate
                    
                    -- Calculate the required width based on text length
                    set textToDisplay to "Math Result: {text}"
                    set textLength to length of textToDisplay
                    set requiredWidth to textLength + 2  -- Just add 2 for the border characters
                    
                    -- Create dynamic rectangle based on text length
                    set topBorder to "┌"
                    set bottomBorder to "└"
                    set middleLine to "│"
                    
                    -- Build horizontal lines dynamically
                    repeat requiredWidth times
                        set topBorder to topBorder & "─"
                        set bottomBorder to bottomBorder & "─"
                        set middleLine to middleLine & " "
                    end repeat
                    
                    set topBorder to topBorder & "┐"
                    set bottomBorder to bottomBorder & "┘"
                    set middleLine to middleLine & "│"
                    
                    -- Create the text line with exact width matching by padding
                    set textLine to "│" & textToDisplay
                    -- Pad the text line to match the exact width
                    repeat (requiredWidth - textLength) times
                        set textLine to textLine & " "
                    end repeat
                    set textLine to textLine & "│"
                    
                    -- Build the complete rectangle
                    set rectangleText to topBorder & return & textLine & return & middleLine & return & middleLine & return & bottomBorder
                    
                    -- Set the text
                    set text of document 1 to rectangleText
                    
                    -- Format the text
                    set font of text of document 1 to "Courier New"
                    set size of text of document 1 to 24
                end tell
                '''
                
                # Execute the AppleScript
                result = subprocess.run(['osascript', '-e', applescript], 
                                      capture_output=True, text=True, timeout=10)
                
                if result.returncode == 0:
                    return {
                        "content": [
                            TextContent(
                                type="text",
                                text=f"Text '{text}' added successfully inside rectangle in TextEdit on macOS"
                            )
                        ]
                    }
                else:
                    return {
                        "content": [
                            TextContent(
                                type="text",
                                text=f"AppleScript error: {result.stderr}"
                            )
                        ]
                    }
            except Exception as e:
                return {
                    "content": [
                        TextContent(
                            type="text",
                            text=f"Error adding text in TextEdit on macOS: {str(e)}"
                        )
                    ]
                }
        else:  # Windows (fallback)
            return {
                "content": [
                    TextContent(
                        type="text",
                        text="TextEdit is only available on macOS"
                    )
                ]
            }
    except Exception as e:
        return {
            "content": [
                TextContent(
                    type="text",
                    text=f"Error adding text in TextEdit: {str(e)}"
                )
            ]
        }


@mcp.tool()
def maximize_textedit_window() -> str:
    """Maximize the TextEdit window to full screen."""
    global textedit_app
    try:
        if not textedit_app:
            return "TextEdit is not open. Please call open_textedit first."
        
        if platform.system() == "Darwin":  # macOS
            try:
                import subprocess
                
                # Create AppleScript to maximize TextEdit window
                applescript = '''
                tell application "TextEdit"
                    activate
                    set zoomed of window 1 to true
                end tell
                '''
                
                # Execute the AppleScript
                result = subprocess.run(['osascript', '-e', applescript], 
                                      capture_output=True, text=True, timeout=10)
                
                if result.returncode == 0:
                    return "TextEdit window maximized successfully on macOS"
                else:
                    return f"AppleScript error: {result.stderr}"
            except Exception as e:
                return f"Error maximizing TextEdit window on macOS: {str(e)}"
        else:  # Windows (fallback)
            return "TextEdit is only available on macOS"
    except Exception as e:
        return f"Error maximizing TextEdit window: {str(e)}"


# DEFINE RESOURCES

# Add a dynamic greeting resource
@mcp.resource("greeting://{name}")
def get_greeting(name: str) -> str:
    """Get a personalized greeting"""
    print("CALLED: get_greeting(name: str) -> str:")
    return f"Hello, {name}!"


# DEFINE AVAILABLE PROMPTS
@mcp.prompt()
def review_code(code: str) -> str:
    return f"Please review this code:\n\n{code}"
    print("CALLED: review_code(code: str) -> str:")


@mcp.prompt()
def debug_error(error: str) -> list[base.Message]:
    return [
        base.UserMessage("I'm seeing this error:"),
        base.UserMessage(error),
        base.AssistantMessage("I'll help debug that. What have you tried so far?"),
    ]

if __name__ == "__main__":
    # Check if running with mcp dev command
    print("STARTING")
    if len(sys.argv) > 1 and sys.argv[1] == "dev":
        mcp.run()  # Run without transport for dev server
    else:
        mcp.run(transport="stdio")  # Run with stdio for direct execution
