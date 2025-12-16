# Installation Guide

## Prerequisites

- Python 3.10 or higher
- pip package manager

## Step 1: Create Virtual Environment

It's recommended to use a virtual environment to isolate dependencies:

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt when activated.

## Step 2: Install Dependencies

```bash
# Install the package in development mode
pip install -e .

# Or install from requirements.txt
pip install -r requirements.txt
```

## Step 3: Configure Environment

Create a `.env` file in the project root:

```bash
# Copy the example file
cp .env.example .env
```

Edit `.env` to customize settings:

```env
# Approved domains (comma-separated)
APPROVED_DOMAINS=wikipedia.org,github.com,stackoverflow.com,python.org

# Rate limiting (requests per minute)
RATE_LIMIT_STANDARD=100
RATE_LIMIT_EXEC=1000
RATE_LIMIT_CONTRACTOR=50

# Audit logging
AUDIT_LOG_PATH=./logs/audit.log
ENABLE_AUDIT_LOGGING=true

# Search API (optional - uses DuckDuckGo if not set)
SEARCH_API_KEY=
SEARCH_API_URL=

POLICY_VERSION=v1.0.0
```

## Step 4: Test the Server

Run the test script to verify everything works:

```bash
python test_server.py
```

This will:
- ✅ Test valid searches
- ✅ Test domain filtering
- ✅ Test rate limiting
- ✅ Generate audit logs

## Step 5: Run the MCP Server

### Option A: Standalone Mode

```bash
python -m secure_web_search_mcp
```

The server will run and communicate via stdio (standard input/output).

### Option B: With Claude Desktop

Add to your Claude Desktop configuration file:

**Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
**macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`
**Linux:** `~/.config/Claude/claude_desktop_config.json`

```json
{
  "mcpServers": {
    "secure-web-search": {
      "command": "python",
      "args": [
        "-m",
        "secure_web_search_mcp"
      ],
      "cwd": "C:\\Users\\Larkhoon Leem\\MCP_for_SONI",
      "env": {
        "APPROVED_DOMAINS": "wikipedia.org,github.com,stackoverflow.com,python.org",
        "RATE_LIMIT_STANDARD": "100",
        "ENABLE_AUDIT_LOGGING": "true"
      }
    }
  }
}
```

Restart Claude Desktop, and you should see the `secure_web_search` tool available.

### Option C: With MCP Inspector (for debugging)

```bash
# Install MCP Inspector
npx @modelcontextprotocol/inspector python -m secure_web_search_mcp
```

This opens a web UI where you can test the MCP server interactively.

## Step 6: Verify Installation

### Check Tool Availability

In Claude Desktop, type:
```
Can you search Wikipedia for "Python programming"?
```

Claude should use the `secure_web_search` tool and return filtered results.

### Check Audit Logs

```bash
# View audit logs
cat logs/audit.log

# Or on Windows
type logs\audit.log
```

You should see JSON entries like:

```json
{"timestamp": "2025-12-10T12:00:00Z", "event_type": "web_search", "client_id": "emp_001", "query": "Python programming", "status": "success", "results_count": 10, "policy_version": "v1.0.0"}
```

## Troubleshooting

### "No module named 'mcp'" error

```bash
pip install --upgrade mcp
```

### Audit log not created

Check that the logs directory exists:

```bash
mkdir logs
```

### Rate limiting too strict

Adjust in `.env`:

```env
RATE_LIMIT_STANDARD=500  # Increase limit
```

### Search not working

The default implementation uses DuckDuckGo HTML scraping (no API key needed). If it fails:

1. Check your internet connection
2. Try with a search API (set `SEARCH_API_KEY` and `SEARCH_API_URL`)
3. Check audit logs for detailed error messages

## Next Steps

- **Customize domains:** Edit `APPROVED_DOMAINS` in `.env`
- **Set up monitoring:** Parse `logs/audit.log` for security monitoring
- **Add more tools:** Extend `server.py` to add more secure tools
- **Deploy to production:** Use systemd, Docker, or your preferred deployment method

## Security Notes

- 🔒 Never commit `.env` to version control
- 📋 Regularly review audit logs
- 🛡️ Keep approved domains list minimal
- ⚡ Monitor rate limits for abuse
- 🔄 Update `POLICY_VERSION` when changing security policies
