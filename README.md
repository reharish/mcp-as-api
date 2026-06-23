# MCP-as-API

MCP-as-API is a lightweight gateway that exposes Model Context Protocol (MCP) servers as traditional HTTP/REST APIs.

## U may think this project is pointless. Hear my Frustration.

> Because apparently getting access to a REST API now requires a OAuth flow, client id, client secret, region, scopes, aadhar card and my blood sample.

This project was not born from a grand architectural vision.

It was born from my frustration.

I kept running into services where consuming the official REST API meant navigating OAuth flows, registering applications, configuring scopes, requesting permissions, dealing with regions, waiting for approvals, and reading documentation that somehow managed to make a simple API call feel like applying for a mortgage.


Then, I noticed something interesting.

The same organizations often provided an MCP server.
A few clicks later, the MCP server had access to everything I needed.

No OAuth dance.
No client secret management.
No enterprise paperwork.
No ritual sacrifice.

At some point I stopped asking why and started writing code.

The result is MCP-as-API.


## Who Is This For?

* Automation engineers
* Test engineers
* Backend developers
* DevOps engineers
* SREs
* People who just want to call a tool and move on with their day
* If your application understands REST but doesn't understand MCP, this project exists for you.

---

## Who Is This Not For?

People who enjoy configuring OAuth permissions for three hours to make a single API request.

---

## What It Does

```text
Your Application
       |
       | HTTP / REST
       v
+------------------+
|   MCP-as-API     |
+------------------+
       |
       | MCP
       v
+------------------+
|   MCP Server     |
+------------------+
```
---

## Features

* Multi-server MCP gateway
* Supports local stdio MCP servers
* Supports remote SSE MCP servers
* Automatic tool discovery
* REST endpoints for tools, resources, and prompts
* Optional API key protection
* FastAPI-powered OpenAPI documentation
* Pydantic validation using the official MCP SDK
* Lightweight and easy to deploy

---

## Why?

Because many existing systems already know how to call APIs.

They do not know how to speak MCP.

Rewriting automation frameworks, backend services, and integration pipelines to support MCP is often unnecessary when all they really need is an HTTP endpoint.

This gateway allows existing infrastructure to consume MCP capabilities without modification.

---

## Installation

### Requirements

* Python 3.12+
* uv (recommended)

### Setup

```bash
git clone <repository>
cd mcp-as-api

uv venv
source .venv/bin/activate

uv pip install -r requirements.txt
```

---

## Configuration

Create a `mcp-config.json` file.

The format is compatible with Claude Desktop configurations while also supporting remote SSE endpoints.

```json
{
  "mcpServers": {
    "fetch": {
      "command": "uvx",
      "args": [
        "mcp-server-fetch"
      ]
    },
    "custom-remote": {
      "url": "http://localhost:8001/sse"
    }
  }
}
```

---

## Running

```bash
python main.py
```

Default address:

```text
http://127.0.0.1:8000
```

Custom configuration:

```bash
export HOST=0.0.0.0
export PORT=8080
export API_KEY=my-secret-key

python main.py
```

---

## API Endpoints

### List Servers

```http
GET /servers
```

Returns all configured MCP servers and their current connection status.

---

### List Tools

```http
GET /servers/{server_id}/tools
```

Returns all tools exposed by the selected MCP server.

---

### Execute Tool

```http
POST /servers/{server_id}/tools/{tool_name}
```

Request:

```json
{
  "arguments": {
    "url": "https://example.com"
  }
}
```

Response:

```json
{
  "content": [
    {
      "type": "text",
      "text": "..."
    }
  ],
  "isError": false
}
```

---

### List Resources

```http
GET /servers/{server_id}/resources
```

Returns all resources exposed by the server.

---

### List Prompts

```http
GET /servers/{server_id}/prompts
```

Returns all prompts exposed by the server.

---

## Interactive Documentation

Once running:

```text
http://127.0.0.1:8000/docs
```

Swagger UI is automatically generated and allows testing endpoints directly from the browser.

ReDoc is also available:

```text
http://127.0.0.1:8000/redoc
```

---

## Security

API key protection is optional.

When enabled:

```bash
export API_KEY=my-secret-key
```

All requests must include:

```http
X-API-Key: my-secret-key
```

---

## Final Notes

MCP is becoming a common integration layer for AI systems.
REST is still the language spoken by almost everything else.

MCP-as-API bridges those worlds.

It is not revolutionary.

It is not trying to replace MCP.

It simply lets existing systems consume MCP servers through the most boring and universally supported interface ever invented:

HTTP.
