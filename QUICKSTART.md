# Quick Start Guide

Get your Secure Web Search MCP Server running in 5 minutes!

## 1. Setup Virtual Environment & Install (1 minute)

```bash
# Create and activate virtual environment
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
# source venv/bin/activate

# Install dependencies
pip install -e .
```

## 2. Test It Works (1 minute)

```bash
python test_server.py
```

You should see:
```
🔍 Testing Secure Web Search MCP Server
✅ Server initialized successfully
...
✅ All tests completed!
```

## 3. Use with Claude Desktop (3 minutes)

### Find your config file:

- **Windows:** `%APPDATA%\Claude\claude_desktop_config.json`
- **macOS:** `~/Library/Application Support/Claude/claude_desktop_config.json`

### Add this configuration:

```json
{
  "mcpServers": {
    "secure-web-search": {
      "command": "python",
      "args": ["-m", "secure_web_search_mcp"],
      "cwd": "C:\\Users\\Larkhoon Leem\\MCP_for_SONI"
    }
  }
}
```

**Important:** Update the `cwd` path to match your installation directory!

### Restart Claude Desktop

Close and reopen Claude Desktop.

## 4. Test in Claude Desktop

Ask Claude:
```
Search for "Python web frameworks" on approved domains
```

Claude should respond with results from Wikipedia, GitHub, or other approved domains.

## What's Happening Behind the Scenes?

```
You ask Claude to search
         ↓
Claude calls: secure_web_search tool
         ↓
MCP Server checks:
  1. ✅ Rate limit OK?
  2. ✅ Approved domains only?
  3. ✅ Safe content?
         ↓
Results returned + logged to audit.log
```

## Check Your Audit Trail

```bash
cat logs/audit.log
```

Every search is logged:

```json
{
  "timestamp": "2025-12-10T12:00:00Z",
  "client_id": "emp_001",
  "query": "Python web frameworks",
  "status": "success",
  "results_count": 10
}
```

## Customize Settings

Edit `.env` file:

```env
# Add more approved domains
APPROVED_DOMAINS=wikipedia.org,github.com,stackoverflow.com,python.org,reddit.com

# Adjust rate limits
RATE_LIMIT_STANDARD=200
```

## Security Features Active

✅ **Domain Filtering** - Only searches approved domains
✅ **Rate Limiting** - 100 requests/minute per user (customizable)
✅ **Audit Logging** - Every search logged with timestamp and client ID
✅ **Content Sanitization** - Scripts and harmful content removed
✅ **Graceful Degradation** - Errors don't crash, return safe messages

## Next Steps

- 📖 Read [INSTALLATION.md](INSTALLATION.md) for detailed setup
- 🔒 Review [README.md](README.md) for security architecture
- 📊 Set up monitoring for `logs/audit.log`
- 🛠️ Customize approved domains for your use case

## Troubleshooting

**Problem:** Import errors

```bash
pip install --upgrade mcp httpx pydantic pydantic-settings python-dotenv
```

**Problem:** No results found

- Check internet connection
- Verify approved domains in `.env`
- Check `logs/audit.log` for detailed errors

**Problem:** Claude Desktop doesn't show the tool

- Verify config file path is correct
- Restart Claude Desktop completely
- Check MCP server starts: `python -m secure_web_search_mcp`

## Support

Questions? Check:
- [README.md](README.md) - Architecture overview
- [INSTALLATION.md](INSTALLATION.md) - Detailed setup guide
- `logs/audit.log` - See what's happening

---

**You're all set!** 🚀 Your MCP server is now protecting LLM web access with enterprise-grade security controls.
