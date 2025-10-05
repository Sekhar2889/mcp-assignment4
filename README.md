# MCP Assignment 4

This project contains a math agent that uses MCP (Model Context Protocol) to solve mathematical problems with two modes: TextEdit display and Gmail email sending.

## Setup

1. Install dependencies using uv:
   ```bash
   uv sync
   ```

2. Create a `.env` file with your API keys:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   GMAIL_EMAIL=your_email@gmail.com
   GMAIL_APP_PASSWORD=your_app_password_here
   ```

   **Note for Gmail setup:**
   - Use App Password, not your regular Gmail password
   - To generate an App Password:
     1. Enable 2-Step Verification in your Google Account
     2. Go to Security > App passwords
     3. Generate a new app password for this application

3. Run the main script:
   ```bash
   # TextEdit mode (default)
   uv run talk2mcp.py --text "INDIA"
   
   # Email mode
   uv run talk2mcp.py --text "INDIA" --mode email --email recipient@example.com
   ```

## Files

- `talk2mcp.py` - Main client that connects to MCP servers and uses OpenAI GPT-4
- `example_mcp_server.py` - Calculator MCP server with mathematical tools and TextEdit integration
- `gmail_mcp_server.py` - Gmail MCP server for sending emails
- `example2_macos.py` - macOS-compatible MCP server with mathematical tools
- `example2.py` - Original MCP server with Windows-specific Paint integration
- `decorator.py` - Utility functions with logging decorators
- `test.sql` - SQL test file
- `pyproject.toml` - Project configuration and dependencies

## Dependencies

The project uses the following main dependencies:
- `mcp` - Model Context Protocol
- `openai` - OpenAI GPT-4 client
- `python-dotenv` - Environment variable management
- `pillow` - Image processing
- `appscript` - macOS automation (for TextEdit integration)

### Optional Windows Dependencies

For Windows users who want Paint integration:
```bash
uv sync --extra windows
```

This will install:
- `pywinauto` - Windows automation (for Paint integration)
- `pywin32` - Windows API access

## Usage

The math agent supports two modes:

### TextEdit Mode (Default)
Displays the calculation result in macOS TextEdit with a formatted rectangle:
```bash
uv run talk2mcp.py --text "INDIA"
```

### Email Mode
Sends the calculation result via Gmail:
```bash
uv run talk2mcp.py --text "INDIA" --mode email --email recipient@example.com
```

### How it works:
1. Connects to the calculator MCP server (and Gmail server if in email mode)
2. Retrieves available mathematical tools
3. Uses OpenAI GPT-4 to solve mathematical problems step by step
4. Calls appropriate MCP tools to perform calculations
5. Either displays the result in TextEdit or sends it via email

Example problem solved: "Find the ASCII values of characters in INDIA and then return sum of exponentials of those values."

The agent successfully:
1. Called `strings_to_chars_to_int` to get ASCII values: [73, 78, 68, 73, 65]
2. Called `int_list_to_exponential_sum` to calculate the sum of exponentials
3. Returned the final answer: 7.59982224609308e33
4. Either displayed it in TextEdit or sent it via email based on the selected mode
