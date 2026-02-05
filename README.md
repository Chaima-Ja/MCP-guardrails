# MCP Guardrails

Enterprise-grade security gateway for Model Context Protocol (MCP). Multi-layered protection with DLP, UEBA, policy-based access control, and comprehensive audit logging for AI assistant integrations.

## Features

- **Bidirectional Safety**: Validates both user inputs and agent responses
- **Multi-Stage Validation**: Rate limiting → Rule-based validation → Fine-tuned LLM analysis
- **Data Loss Prevention**: Detects and redacts sensitive information
- **Access Control**: Policy-based authorization (ABAC) for MCP tool calls
- **Behavior Analytics**: UEBA for anomaly detection
- **Audit Logging**: Complete action logging to MongoDB
- **Platform Integration**: Claude Desktop and GitHub Copilot adapters

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Start the Guardian API server
python src/guardian_kernel.py

# Or start MCP Guardrails server
python mcp_guardrails_server.py
```

## Architecture

- **Middleware**: `src/middleware/` - Core orchestration and platform adapters
- **Plugins**: `src/plugins/` - Input/response validation and RAG/MCP processors
- **MCP Guardrails**: `src/mcp_guardrails/` - Security modules (DLP, UEBA, ACL, Audit)
- **Database**: MongoDB (logging), Redis (caching/rate limiting), ChromaDB (vector search)

## API Endpoints

- `POST /guardian/input` - Validate user input
- `POST /guardian/response` - Validate agent response
- `POST /guardian/rag` - Process RAG-fetched data
- `POST /guardian/mcp` - Process MCP-connected data
- `GET /health` - Health check

## License

See LICENSE file for details.

