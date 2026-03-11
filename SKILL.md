---
name: springboot-mcp-upgrader
description: Upgrade existing Spring Boot projects to support MCP (Model Context Protocol) capabilities. This skill should be used when users want to add MCP server functionality to Spring Boot applications, enabling AI models (like Claude) to connect and interact with their services through standardized tools and resources.
---

# Spring Boot MCP Upgrader

## About This Skill

This skill transforms existing Spring Boot applications into MCP (Model Context Protocol) servers, enabling AI models to connect and interact with your services through standardized tools and resources.

## When to Use This Skill

Use this skill when:
- User has an existing Spring Boot application
- User wants to enable AI model connectivity via MCP
- User needs to expose existing APIs as MCP tools
- User wants to expose data as MCP resources
- User wants to add MCP server capabilities to Spring Boot

## MCP Core Concepts

### MCP Server

An MCP server provides three types of capabilities:

| Capability | Description | Spring Boot Mapping |
|-------------|-------------|----------------------|
| **Tools** | Callable functions AI can execute | REST endpoints / Service methods |
| **Resources** | Readable data structures | Database entities / Cache data |
| **Prompts** | Reusable prompt templates | Chatbot templates / Query patterns |

### Communication Protocol

MCP uses **JSON-RPC 2.0** over multiple transports:

| Transport | Description | Use Case |
|-----------|-------------|-----------|
| **STDIO** | Standard input/output | Local development |
| **SSE** | Server-Sent Events | Real-time updates |
| **HTTP** | HTTP transport | Remote server |

## Skill Workflow

### Step 1: Analyze Existing Spring Boot Project

Scan the project structure and identify:

| Item | What to Look For |
|-------|-----------------|
| Spring Boot version | Needs Spring Boot 3.x |
| Java version | Needs JDK 17+ |
| Existing REST controllers | Candidates for MCP tools |
| Service layer | Business logic to expose |
| Repository layer | Candidates for MCP resources |
| Build system | Maven or Gradle |
| Dependencies | Spring AI support check |

```bash
# Check Spring Boot version
grep -r "spring-boot-starter-parent" pom.xml

# Check Java version
javac -version

# Find REST controllers
find src -name "*Controller.java"
```

### Step 2: Add MCP Dependencies

Add Spring AI MCP dependencies to build file.

**For Maven (pom.xml):**

```xml
<dependencyManagement>
    <dependencies>
        <dependency>
            <groupId>org.springframework.ai</groupId>
            <artifactId>spring-ai-bom</artifactId>
            <version>1.0.0-M5</version>
            <type>pom</type>
            <scope>import</scope>
        </dependency>
    </dependencies>
</dependencyManagement>

<dependencies>
    <!-- MCP Server Dependencies -->
    <dependency>
        <groupId>org.springframework.ai</groupId>
        <artifactId>spring-ai-mcp-server-spring-boot-starter</artifactId>
    </dependency>

    <!-- Optional: For resource management -->
    <dependency>
        <groupId>org.springframework.ai</groupId>
        <artifactId>spring-ai-mcp-server-resource-spring-boot-starter</artifactId>
    </dependency>

    <!-- Optional: For prompt management -->
    <dependency>
        <groupId>org.springframework.ai</groupId>
        <artifactId>spring-ai-mcp-server-prompt-spring-boot-starter</artifactId>
    </dependency>
</dependencies>
```

**For Gradle (build.gradle):**

```gradle
dependencyManagement {
    imports {
        mavenBom "org.springframework.ai:spring-ai-bom:1.0.0-M5"
    }
}

dependencies {
    // MCP Server Dependencies
    implementation 'org.springframework.ai:spring-ai-mcp-server-spring-boot-starter'

    // Optional: For resource management
    implementation 'org.springframework.ai:spring-ai-mcp-server-resource-spring-boot-starter'

    // Optional: For prompt management
    implementation 'org.springframework.ai:spring-ai-mcp-server-prompt-spring-boot-starter'
}
```

### Step 3: Configure MCP Server

Add MCP configuration to `application.yml` or `application.properties`:

```yaml
# application.yml
spring:
  application:
    name: my-mcp-app
  mcp:
    server:
      # Server information
      name: My Application MCP Server
      version: 1.0.0
      description: MCP server for my Spring Boot application

      # Transport configuration
      transport:
        type: stdio  # or sse, http

      # Tool configuration
      tools:
        enabled: true
        scan-package: com.example.myapp.controller

      # Resource configuration
      resources:
        enabled: true
        scan-package: com.example.myapp.repository

      # Prompt configuration
      prompts:
        enabled: true
        scan-package: com.example.myapp.prompt

      # CORS configuration (if using HTTP transport)
      cors:
        enabled: true
        allowed-origins: "*"

# Logging
logging:
  level:
    org.springframework.ai.mcp: DEBUG
```

### Step 4: Expose Controllers as MCP Tools

Convert existing REST controllers to MCP tools using annotations:

```java
package com.example.myapp.controller;

import org.springframework.ai.mcp.server.annotation.Tool;
import org.springframework.ai.mcp.server.core.Tool;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api")
public class UserController {

    // Existing REST endpoint
    @GetMapping("/users/{id}")
    public User getUser(@PathVariable Long id) {
        return userService.findById(id);
    }

    // Convert to MCP Tool
    @Tool(
        name = "getUser",
        description = "Get a user by ID"
    )
    @GetMapping("/mcp/users/{id}")
    public ToolResponse getUserByTool(@PathVariable Long id) {
        User user = userService.findById(id);
        return ToolResponse.success(user);
    }

    @Tool(
        name = "createUser",
        description = "Create a new user"
    )
    @PostMapping("/mcp/users")
    public ToolResponse createUserByTool(@RequestBody CreateUserRequest request) {
        User user = userService.create(request);
        return ToolResponse.success(user);
    }

    @Tool(
        name = "listUsers",
        description = "List all users with optional filtering"
    )
    @GetMapping("/mcp/users")
    public ToolResponse listUsersByTool(
        @RequestParam(required = false) Integer page,
        @RequestParam(required = false) Integer size
    ) {
        List<User> users = userService.findAll(page, size);
        return ToolResponse.success(users);
    }
}
```

### Step 5: Expose Repositories as MCP Resources

Convert JPA repositories to MCP resources:

```java
package com.example.myapp.repository;

import org.springframework.ai.mcp.server.annotation.Resource;
import org.springframework.ai.mcp.server.resource.*;
import org.springframework.data.jpa.repository.JpaRepository;

import jakarta.persistence.*;
import java.util.List;

@Entity
@Table(name = "users")
public class User {
    @Id
    private Long id;

    private String name;
    private String email;
    // getters and setters
}

@Repository
public interface UserRepository extends JpaRepository<User, Long> {
}

// Expose as MCP Resource
@Resource(
    name = "users",
    description = "User database",
    uri = "mcp://users"
    mimeType = "application/json"
)
public interface UserMcpResource extends ResourceDescriptor<User> {

    @ListTemplates(
        value = {
            @ListTemplate(
                name = "all-users",
                description = "Get all users"
            ),
            @ListTemplate(
                name = "users-by-page",
                description = "Get users by page number"
            )
        }
    )
    List<User> list(String templateId, ResourceContext context);

    @ReadTemplate
    User read(String uri, ResourceContext context);
}
```

### Step 6: Create MCP Service Implementation

Implement MCP service for custom operations:

```java
package com.example.myapp.service;

import org.springframework.ai.mcp.server.annotation.*;
import org.springframework.ai.mcp.server.core.*;
import org.springframework.stereotype.Service;

@Service
public class UserMcpService {

    @Tool(
        name = "searchUsers",
        description = "Search users by name or email"
    )
    public ToolResponse searchUsers(@ToolParam("query") String query) {
        List<User> results = userRepository.findBySearch(query);
        return ToolResponse.success(results);
    }

    @Tool(
        name = "exportUsers",
        description = "Export users to CSV format"
    )
    public ToolResponse exportUsers(@ToolParam("format") String format) {
        // Implementation
        return ToolResponse.success(exportPath);
    }

    @Prompt(
        name = "user-analysis",
        description = "Template for user data analysis"
    )
    public String userAnalysisPrompt(@PromptParam("userId") Long userId) {
        User user = userRepository.findById(userId);
        return String.format(
            "Analyze the following user data: %s. " +
            "Provide insights about user activity, " +
            "engagement patterns, and recommendations.",
            user
        );
    }
}
```

### Step 7: Generate MCP Server Configuration

Create MCP server startup configuration:

```java
package com.example.myapp.config;

import org.springframework.ai.mcp.server.annotation.*;
import org.springframework.context.annotation.*;

@Configuration
@EnableMcpServer
public class McpServerConfig {

    @Bean
    public McpServerInfo mcpServerInfo() {
        return McpServerInfo.builder()
            .name("My Spring Boot MCP Server")
            .version("1.0.0")
            .description("MCP server for Spring Boot application")
            .build();
    }
}
```

### Step 8: Add MCP Health Endpoint

Add health check for MCP server:

```java
package com.example.myapp.controller;

import org.springframework.ai.mcp.server.core.*;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/mcp")
public class McpHealthController {

    @GetMapping("/health")
    public McpServerInfo health() {
        return McpServerInfo.builder()
            .name("My Spring Boot MCP Server")
            .version("1.0.0")
            .capabilities(new McpCapabilities()
                .tools(true)
                .resources(true)
                .prompts(true)
            )
            .build();
    }

    @GetMapping("/tools")
    public McpToolsResponse listTools() {
        // Return available tools
        return toolsService.getAllTools();
    }

    @GetMapping("/resources")
    public McpResourcesResponse listResources() {
        // Return available resources
        return resourceService.getAllResources();
    }
}
```

### Step 9: Generate MCP Client Configuration

Generate configuration file for MCP clients (like Claude Desktop):

**mcp-config.json:**

```json
{
  "mcpServers": {
    "my-springboot-app": {
      "transport": {
        "type": "stdio",
        "command": "java",
        "args": [
          "-jar",
          "target/my-app-1.0.0.jar"
        ]
      }
    }
  }
}
```

**For HTTP transport:**

```json
{
  "mcpServers": {
    "my-springboot-app": {
      "transport": {
        "type": "http",
        "url": "http://localhost:8080/mcp"
      }
    }
  }
}
```

### Step 10: Test MCP Integration

Test the MCP server functionality:

```bash
# Start the application
mvn spring-boot:run

# Test health endpoint
curl http://localhost:8080/mcp/health

# Test tool invocation
# MCP Inspector (https://modelcontextprotocol.io/inspector)
# Use MCP Inspector to connect and test your MCP server
```

## Generated Project Structure

After applying the skill, the project structure will be:

```
my-springboot-app/
├── src/
│   ├── main/
│   │   ├── java/
│   │   │   └── com/example/myapp/
│   │   │       ├── controller/
│   │   │       │   ├── UserController.java       # Existing + @Tool annotations
│   │   │       │   ├── OrderController.java      # Existing + @Tool annotations
│   │   │       │   └── McpHealthController.java # NEW: MCP health endpoint
│   │   │       ├── service/
│   │   │       │   ├── UserService.java
│   │   │       │   ├── OrderService.java
│   │   │       │   └── UserMcpService.java       # NEW: MCP service
│   │   │       ├── repository/
│   │   │       │   ├── UserRepository.java    # Existing + @Resource annotation
│   │   │       │   └── OrderRepository.java    # Existing + @Resource annotation
│   │   │       └── config/
│   │   │           └── McpServerConfig.java   # NEW: MCP configuration
│   │   └── resources/
│   │       ├── application.yml               # Updated with MCP config
│   │       └── mcp-config.json           # NEW: Client configuration
│   └── test/
│       └── java/
│           └── com/example/myapp/
│               ├── McpToolControllerTest.java    # NEW: MCP tool tests
│               └── McpResourceControllerTest.java # NEW: MCP resource tests
├── pom.xml                                   # Updated with MCP dependencies
└── README.md                                   # Updated with MCP usage
```

## Common Conversion Patterns

### REST Controller to MCP Tool

| REST Pattern | MCP Tool |
|-------------|------------|
| `GET /users/{id}` | `@Tool name="getUser"` |
| `POST /users` | `@Tool name="createUser"` |
| `GET /users` | `@Tool name="listUsers"` |
| `DELETE /users/{id}` | `@Tool name="deleteUser"` |

### Repository to MCP Resource

| JPA Pattern | MCP Resource |
|------------|---------------|
| `JpaRepository<User, Long>` | `@Resource name="users"` |
| `@Entity` table | `@Resource uri="mcp://users"` |
| Query methods | `@ListTemplate` |

## Transport Types

### STDIO Transport (Recommended for Development)

**Configuration:**
```yaml
spring:
  mcp:
    server:
      transport:
        type: stdio
```

**Usage:**
```json
{
  "mcpServers": {
    "my-app": {
      "transport": {
        "type": "stdio",
        "command": "java",
        "args": ["-jar", "target/app.jar"]
      }
    }
  }
}
```

### HTTP Transport (Recommended for Production)

**Configuration:**
```yaml
spring:
  mcp:
    server:
      transport:
        type: http
        cors:
          enabled: true
          allowed-origins: "*"
```

**Usage:**
```json
{
  "mcpServers": {
    "my-app": {
      "transport": {
        "type": "http",
        "url": "http://localhost:8080/mcp"
      }
    }
  }
}
```

## Testing

### Unit Testing

```java
@SpringBootTest
@AutoConfigureMcpServer
class McpToolControllerTest {

    @Autowired
    private McpToolExecutor toolExecutor;

    @Test
    void testGetUserTool() {
        ToolCallRequest request = new ToolCallRequest();
        request.setName("getUser");
        request.setArguments(Map.of("id", 1L));

        ToolCallResponse response = toolExecutor.execute(request);

        assertTrue(response.isSuccess());
        assertNotNull(response.getContent());
    }
}
```

### Integration Testing with MCP Inspector

1. Install [MCP Inspector](https://modelcontextprotocol.io/inspector)
2. Connect to your MCP server:
   - For STDIO: Use the command configuration
   - For HTTP: Enter the server URL
3. Test tools and resources
4. Verify responses match expectations

## Common Use Cases

### Use Case 1: Database Query via MCP

Expose existing database queries as MCP tools:

```
Convert my JPA repository methods to MCP tools
that allow AI models to query and analyze
the database content directly.
```

### Use Case 2: Business Logic Exposure

Expose existing service methods as MCP tools:

```
Convert my business service methods to MCP tools
for complex operations like order processing,
report generation, or data transformation.
```

### Use Case 3: Real-time Data Access

Expose real-time data streams as MCP resources:

```
Convert my cache or streaming data to MCP resources
that AI models can subscribe to and monitor
in real-time.
```

## Troubleshooting

### Issue: MCP annotations not recognized

**Solutions:**
- Verify `@EnableMcpServer` is present
- Check Spring Boot version (3.x required)
- Ensure `spring-ai-mcp-server-spring-boot-starter` dependency is included
- Restart the application

### Issue: Tools not appearing in MCP Inspector

**Solutions:**
- Check `spring.mcp.server.tools.scan-package` configuration
- Verify tool classes have `@Tool` annotation
- Ensure components are in the scanned package
- Check application logs for errors

### Issue: Resource subscription not working

**Solutions:**
- Verify `@Resource` annotation is present
- Check `spring.mcp.server.resources.scan-package` configuration
- Ensure resource classes are in the scanned package
- For HTTP transport, verify CORS is enabled

## Bundled Resources

### Scripts (`scripts/`)

- `add_mcp_dependencies.py` - Add MCP dependencies to build file
- `generate_mcp_config.py` - Generate MCP configuration files
- `scan_controllers.py` - Scan and suggest MCP tool conversions

### References (`references/`)

- `mcp-annotation-reference.md` - Complete annotation reference
- `spring-ai-mcp-guide.md` - Spring AI MCP documentation
- `mcp-client-setup.md` - Client configuration guide
- `mcp-testing-guide.md` - Testing with MCP Inspector

## References

- [MCP Specification](https://modelcontextprotocol.github.io/specification/)
- [MCP Chinese Documentation](https://mcpcn.com/)
- [Spring AI MCP Documentation](https://docs.spring.io/spring-ai/reference/mcp/)
- [SpringbootSampleMCPServer](https://github.com/mishravivek-ms/SpringbootSampleMCPServer)
- [Spring AI MCP Intro Blog](https://spring.io/blog/2025/09/16/spring-ai-mcp-intro-blog)
