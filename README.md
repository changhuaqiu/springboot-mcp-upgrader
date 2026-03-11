# Spring Boot MCP Upgrader

A Claude Code skill that upgrades existing Spring Boot applications to support MCP (Model Context Protocol) capabilities, enabling AI models like Claude to connect and interact with your services.

## Overview

MCP (Model Context Protocol) is an open standard released by Anthropic that enables seamless integration between Large Language Models (LLMs) and external data sources and tools.

This skill helps you transform your existing Spring Boot application into an MCP server, making your services accessible to AI models like Claude Desktop.

## Why MCP?

| Advantage | Description |
|-------------|-------------|
| **Standard Protocol** | Universal interface for AI model integration |
| **Three Core Capabilities** | Tools (callable functions), Resources (readable data), Prompts (templates) |
| **Multiple Transports** | STDIO, SSE, HTTP for different use cases |
| **Type Safety** | Java annotations provide compile-time validation |
| **Spring AI Integration** | Native Spring Boot 3.x support |

## Features

- ✅ **Automatic Dependency Addition** - Add MCP dependencies to Maven/Gradle
- ✅ **Controller Scanning** - Suggest MCP tool conversions
- ✅ **Annotation Reference** - Complete MCP annotation guide
- ✅ **Configuration Generation** - Generate MCP config files
- ✅ **Transport Support** - STDIO (development), HTTP (production)

## Installation

```bash
git clone https://github.com/yourusername/springboot-mcp-upgrader.git ~/.claude/skills/springboot-mcp-upgrader
```

## Supported Scenarios

### ✅ Fully Supported (~85% of Spring Boot cases)

| Scenario | MCP Implementation | Difficulty |
|-----------|-----------------|-------------|
| REST API calls | `@Tool` annotation | ⭐ Simple |
| Database queries | `@Resource` + JPA | ⭐ Simple |
| CRUD operations | Tools + Resources | ⭐ Simple |
| Business logic | Service methods → Tools | ⭐ Simple |
| File operations | Tools wrapper | ⭐ Simple |
| External service calls | Tools with HTTP client | ⭐ Simple |
| Data export | Tools processing export | ⭐ Simple |
| Report generation | Tools composition | ⭐⭐ Medium |
| Template-based queries | `@Prompt` annotation | ⭐⭐ Medium |

### ⚠️ Partially Supported (~10%)

| Scenario | Limitations |
|-----------|---------------|
| File upload/download | Binary stream handling required |
| WebSocket real-time | MCP doesn't support WebSocket directly |
| Long-running tasks | MCP has timeout limits |
| Streaming responses | JSON-RPC doesn't support streaming |

### ❌ Not Suitable (~5%)

| Scenario | Reason |
|-----------|--------|
| GUI interactions | MCP is programmatic interface |
| Visual feedback | No visualization capability |
| Complex async workflows | MCP is synchronous |
| Human-in-the-loop operations | MCP is designed for automation |

## Quick Start

### Step 1: Add MCP Dependencies

```bash
# Scan your project and add MCP dependencies
python3 scripts/scan_controllers.py --source-dir ./src/main/java

# Add dependencies to build file
python3 scripts/add_mcp_dependencies.py --type maven --file pom.xml
```

### Step 2: Configure MCP Server

Add to `application.yml`:

```yaml
spring:
  mcp:
    server:
      name: My App MCP Server
      version: 1.0.0
      transport:
        type: stdio  # Use 'http' for production
      tools:
        enabled: true
        scan-package: com.example.myapp.controller
      resources:
        enabled: true
        scan-package: com.example.myapp.repository
```

### Step 3: Add MCP Annotations

Convert existing controllers:

```java
// Before
@GetMapping("/users/{id}")
public User getUser(@PathVariable Long id) {
    return userService.findById(id);
}

// After - Add @Tool annotation
@Tool(
    name = "getUser",
    description = "Get a user by ID"
)
@GetMapping("/mcp/users/{id}")
public ToolResponse getUserByTool(@PathVariable Long id) {
    User user = userService.findById(id);
    return ToolResponse.success(user);
}
```

### Step 4: Build and Run

```bash
# Build the project
mvn clean package

# Run the application
java -jar target/my-app.jar
```

### Step 5: Connect with MCP Client

Configure Claude Desktop or other MCP clients:

```json
{
  "mcpServers": {
    "my-springboot-app": {
      "transport": {
        "type": "stdio",
        "command": "java",
        "args": ["-jar", "target/my-app.jar"]
      }
    }
  }
}
```

## Project Structure After Upgrade

```
my-springboot-app/
├── src/main/java/com/example/myapp/
│   ├── controller/
│   │   ├── UserController.java        # + @Tool annotations
│   │   └── McpHealthController.java   # NEW: MCP health
│   ├── service/
│   │   ├── UserService.java
│   │   └── UserMcpService.java      # NEW: MCP service
│   ├── repository/
│   │   ├── UserRepository.java        # + @Resource annotation
│   │   └── OrderRepository.java        # + @Resource annotation
│   └── config/
│       └── McpServerConfig.java       # NEW: MCP config
├── src/main/resources/
│   ├── application.yml                  # + MCP config
│   └── mcp-config.json                # NEW: Client config
└── pom.xml                                 # + MCP dependencies
```

## Testing

### Use MCP Inspector

1. Install [MCP Inspector](https://modelcontextprotocol.io/inspector/)
2. Start your Spring Boot application
3. Connect via Inspector:
   - STDIO: Use command configuration
   - HTTP: Enter server URL
4. Test tools and resources

### Unit Testing

```java
@SpringBootTest
@AutoConfigureMcpServer
class McpToolTest {

    @Test
    void testToolExecution() {
        ToolCallRequest request = new ToolCallRequest();
        request.setName("getUser");
        request.setArguments(Map.of("userId", 1L));

        ToolCallResponse response = toolExecutor.execute(request);

        assertTrue(response.isSuccess());
    }
}
```

## Documentation

- [MCP Specification](https://modelcontextprotocol.github.io/specification/)
- [MCP Chinese](https://mcpcn.com/)
- [Spring AI MCP Docs](https://docs.spring.io/spring-ai/reference/mcp/)
- [MCP Inspector](https://modelcontextprotocol.io/inspector/)
- [Spring AI MCP Blog](https://spring.io/blog/2025/09/16/spring-ai-mcp-intro-blog)
