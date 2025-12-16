# Secure Web Search MCP Server

An MCP (Model Context Protocol) server that provides secure web search capabilities with:

- **Domain Filtering**: Only search approved/whitelisted domains
- **Rate Limiting**: Prevent abuse with per-client rate limits
- **Audit Logging**: Complete audit trail of all searches
- **Multi-Tenancy**: Different permission levels per client
- **Graceful Degradation**: Handles failures without crashing
- **Content Sanitization**: Removes potentially harmful content

## Architecture

```
┌──────────────┐
│ LLM Client   │
└──────┬───────┘
       │ MCP Protocol (JSON-RPC)
       ↓
┌──────────────────────────────────┐
│ Secure Web Search MCP Server     │
│  ├─ Domain Filter                │
│  ├─ Rate Limiter                 │
│  ├─ Audit Logger                 │
│  └─ Content Sanitizer            │
└──────┬───────────────────────────┘
       │ HTTP/HTTPS
       ↓
┌──────────────┐
│ Search APIs  │
│ (Approved    │
│  domains)    │
└──────────────┘
```

## Quick Installation

### Option 1: Automated Setup (Recommended)

**Windows:**
```bash
setup.bat
```

**macOS/Linux:**
```bash
./setup.sh
```

The setup script will:
- Create virtual environment
- Install dependencies
- Create .env from template
- Set up logs directory

### Option 2: Manual Installation

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows: venv\Scripts\activate
# macOS/Linux: source venv/bin/activate

# Install dependencies
pip install -e .

# Copy environment template
cp .env.example .env
```

See [INSTALLATION.md](INSTALLATION.md) for detailed instructions.

## Configuration

Create a `.env` file:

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

# Search API configuration
SEARCH_API_KEY=your_api_key_here
SEARCH_API_URL=https://api.search.example.com
```

## Usage

### Running the Server

```bash
python -m secure_web_search_mcp
```

### Connecting from Claude Desktop

Add to your Claude Desktop config:

```json
{
  "mcpServers": {
    "secure-web-search": {
      "command": "python",
      "args": ["-m", "secure_web_search_mcp"],
      "env": {
        "APPROVED_DOMAINS": "wikipedia.org,github.com"
      }
    }
  }
}
```

## Features

### 1. Domain Filtering

Only searches approved domains. Attempts to search unapproved domains are rejected and logged.

### 2. Rate Limiting

- Standard employees: 100 requests/minute
- Executives: 1000 requests/minute
- Contractors: 50 requests/minute

### 3. Audit Logging

Every search generates a compliance record:

```json
{
  "timestamp": "2025-12-10T12:00:00Z",
  "client_id": "emp_12345",
  "query": "python best practices",
  "results_count": 10,
  "policy_version": "v1.0.0",
  "status": "success"
}
```

### 4. Multi-Tenancy

Client IDs determine access level:
- `exec_*`: Executive access
- `emp_*`: Standard employee access
- `contractor_*`: Restricted access

## Security Features

- **Principle of Least Privilege**: Only exposes necessary tools
- **Defense in Depth**: Multiple validation layers
- **Fail Secure**: Denies access on errors
- **Complete Audit Trail**: All actions logged
- **Content Sanitization**: Removes scripts, iframes, and potentially harmful content

## License

MIT
