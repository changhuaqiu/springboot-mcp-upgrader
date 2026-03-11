# MCP Annotation Reference for Spring Boot

## Overview

This document provides complete reference for MCP (Model Context Protocol) annotations available in Spring AI.

## @Tool Annotation

Mark a method as an MCP tool that can be called by AI models.

### Signature

```java
@Tool(
    name = "toolName",              // Required: Tool identifier
    description = "Tool description", // Required: What the tool does
    parameters = {...}                 // Optional: Define parameters schema
)
```

### Required Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | String | Unique identifier for the tool |
| `description` | String | Human-readable description of what the tool does |

### Optional Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `parameters` | Object | JSON Schema defining tool parameters |

### Example

```java
@Tool(
    name = "createOrder",
    description = "Create a new order with customer and product information"
)
public ToolResponse createOrder(
    @ToolParam("customerId") Long customerId,
    @ToolParam("productId") Long productId,
    @ToolParam("quantity") Integer quantity
) {
    Order order = orderService.create(customerId, productId, quantity);
    return ToolResponse.success(order);
}
```

### Advanced: Custom Parameters Schema

```java
@Tool(
    name = "searchProducts",
    description = "Search products with filters",
    parameters = {
        "type": "object",
        "properties": {
            "category": {
                "type": "string",
                "description": "Product category",
                "enum": ["electronics", "clothing", "books"]
            },
            "minPrice": {
                "type": "number",
                "description": "Minimum price"
            },
            "maxPrice": {
                "type": "number",
                "description": "Maximum price"
            }
        },
        "required": ["category"]
    }
)
public ToolResponse searchProducts(
    @ToolParam("category") String category,
    @ToolParam("minPrice") Double minPrice,
    @ToolParam("maxPrice") Double maxPrice
) {
    List<Product> products = productService.search(category, minPrice, maxPrice);
    return ToolResponse.success(products);
}
```

## @Resource Annotation

Mark a class/interface as an MCP resource for AI models to read.

### Signature

```java
@Resource(
    name = "resourceName",           // Required: Resource identifier
    uri = "mcp://resourceName",   // Required: Resource URI
    mimeType = "application/json"      // Required: Response MIME type
)
```

### Required Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | String | Unique identifier for the resource |
| `uri` | String | Unique URI for the resource (e.g., `mcp://users`) |
| `mimeType` | String | MIME type of resource data |

### Optional Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `description` | String | Human-readable description |

### Example

```java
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

@Resource(
    name = "users",
    uri = "mcp://users",
    mimeType = "application/json",
    description = "User database records"
)
public interface UserMcpResource extends ResourceDescriptor<User> {

    @ListTemplate(
        value = {
            @ListTemplate(
                name = "all-users",
                description = "Get all users"
            ),
            @ListTemplate(
                name = "active-users",
                description = "Get only active users"
            )
        }
    )
    List<User> list(String templateId, ResourceContext context);

    @ReadTemplate
    User read(String uri, ResourceContext context);
}
```

### Resource Context

The `ResourceContext` provides additional information:

```java
public interface ResourceContext {
    /** Template ID being used */
    String getTemplateId();

    /** Request parameters from the AI model */
    Map<String, Object> getParams();

    /** Authentication information */
    Authentication getAuthentication();

    /** Locale information */
    Locale getLocale();
}
```

## @Prompt Annotation

Mark a method as an MCP prompt template.

### Signature

```java
@Prompt(
    name = "promptName",               // Required: Prompt identifier
    description = "Prompt description"  // Required: What the prompt generates
    template = "Template text..."       // Optional: Prompt template
    parameters = {...}                   // Optional: Parameter definitions
)
```

### Required Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | String | Unique identifier for the prompt |
| `description` | String | Human-readable description |

### Optional Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `template` | String | The prompt template text |
| `parameters` | Object | Parameter schema for the template |

### Example

```java
@Service
public class PromptService {

    @Prompt(
        name = "userAnalysis",
        description = "Generate user activity analysis"
    )
    public String analyzeUser(@PromptParam("userId") Long userId) {
        User user = userRepository.findById(userId);

        return String.format(
            "Analyze user %s (ID: %d) activity patterns. " +
            "Consider their login history, orders placed (%d), " +
            "and total spending (%.2f). Provide insights.",
            user.getName(),
            user.getId(),
            user.getOrderCount(),
            user.getTotalSpent()
        );
    }
}
```

## @ListTemplate Annotation

Define a list operation template for resources.

### Signature

```java
@ListTemplate(
    name = "templateName",           // Required: Template identifier
    description = "Template description"  // Required: What this list does
    parameters = {...}                    // Optional: Parameter definitions
)
```

### Example

```java
@Resource(
    name = "users",
    uri = "mcp://users",
    mimeType = "application/json"
)
public interface UserMcpResource extends ResourceDescriptor<User> {

    @ListTemplate(
        name = "all-users",
        description = "Get all users in the system",
        parameters = {
            "activeOnly": {
                "type": "boolean",
                "description": "Filter only active users"
            }
        }
    )
    List<User> list(String templateId, ResourceContext context);

    @ListTemplate(
        name = "users-by-role",
        description = "Get users filtered by role",
        parameters = {
            "role": {
                "type": "string",
                "enum": ["admin", "user", "guest"]
            }
        }
    )
    List<User> listByRole(String templateId, ResourceContext context);
}
```

## @ReadTemplate Annotation

Define a read operation template for resources.

### Signature

```java
@ReadTemplate
User read(String uri, ResourceContext context);
```

### Example

```java
@Resource(
    name = "orders",
    uri = "mcp://orders",
    mimeType = "application/json"
)
public interface OrderMcpResource extends ResourceDescriptor<Order> {

    @ReadTemplate
    Order read(String uri, ResourceContext context);
}
```

## @ToolParam Annotation

Mark a method parameter as a tool parameter.

### Signature

```java
@ToolParam(
    name = "paramName",              // Required: Parameter name
    description = "Parameter description", // Optional: What this parameter does
    required = true/false,               // Optional: Is this required?
    defaultValue = "default value"        // Optional: Default value
)
```

### Example

```java
@Tool(
    name = "updateUser",
    description = "Update user information"
)
public ToolResponse updateUser(
    @ToolParam(
        name = "userId",
        description = "ID of user to update",
        required = true
    ) Long userId,
    @ToolParam(
        name = "name",
        description = "New user name",
        required = false
    ) String name,
    @ToolParam(
        name = "email",
        description = "New email address",
        required = false
    ) String email
) {
    User updated = userService.update(userId, name, email);
    return ToolResponse.success(updated);
}
```

## @PromptParam Annotation

Mark a method parameter as a prompt parameter.

### Signature

```java
@PromptParam(
    name = "paramName",              // Required: Parameter name
    description = "Parameter description"  // Optional: What this parameter does
)
```

## Complete Example: Combining All Annotations

```java
package com.example.myapp.mcp;

import org.springframework.ai.mcp.server.annotation.*;
import org.springframework.stereotype.*;
import org.springframework.web.bind.annotation.*;
import com.example.myapp.entity.*;
import com.example.myapp.repository.*;

@Service
public class UserMcpService {

    @Autowired
    private UserRepository userRepository;

    @Autowired
    private OrderRepository orderRepository;

    // Tool: Get user by ID
    @Tool(
        name = "getUser",
        description = "Get a user by their ID"
    )
    public ToolResponse getUser(@ToolParam("userId") Long userId) {
        User user = userRepository.findById(userId)
            .orElseThrow(() -> new RuntimeException("User not found"));
        return ToolResponse.success(user);
    }

    // Tool: Create user
    @Tool(
        name = "createUser",
        description = "Create a new user"
    )
    public ToolResponse createUser(
        @ToolParam(name = "name", required = true) String name,
        @ToolParam(name = "email", required = true) String email
    ) {
        User user = new User(name, email);
        user = userRepository.save(user);
        return ToolResponse.success(user);
    }

    // Prompt: User analysis template
    @Prompt(
        name = "analyzeUserActivity",
        description = "Analyze user activity and provide insights"
    )
    public String analyzeActivity(@PromptParam("userId") Long userId) {
        User user = userRepository.findById(userId)
            .orElseThrow(() -> new RuntimeException("User not found"));
        Long orderCount = orderRepository.countByUserId(userId);

        return String.format(
            "User %s has placed %d orders. " +
            "Provide analysis of their purchasing patterns " +
            "and recommendations based on order history.",
            user.getName(),
            orderCount
        );
    }
}

// Resource: User database
@Resource(
    name = "users",
    uri = "mcp://users",
    mimeType = "application/json",
    description = "User database with CRUD operations"
)
public interface UserMcpResource extends ResourceDescriptor<User> {

    @ListTemplate(
        name = "all-users",
        description = "Get all users"
    )
    List<User> list(String templateId, ResourceContext context);

    @ListTemplate(
        name = "active-users",
        description = "Get only active users"
    )
    List<User> listActive(String templateId, ResourceContext context);

    @ReadTemplate
    User read(String uri, ResourceContext context);
}
```

## Configuration Annotations

### @EnableMcpServer

Enable MCP server functionality in the application.

```java
@Configuration
@EnableMcpServer
public class McpServerConfig {
    // Configuration beans
}
```

### @AutoConfigureMcpServer

For testing - automatically configure MCP server.

```java
@SpringBootTest
@AutoConfigureMcpServer
class McpServerTest {
    // Test configuration
}
```

## Best Practices

1. **Use descriptive names** - `getCustomerOrders` vs `getData`
2. **Provide clear descriptions** - Help AI understand what tools do
3. **Define parameter schemas** - Use JSON Schema for complex parameters
4. **Handle errors gracefully** - Return `ToolResponse.error()` with meaningful messages
5. **Use resource contexts** - Leverage context for authenticated requests
6. **Template common operations** - Use `@ListTemplate` for repeated queries
7. **Version your tools** - Include version in tool names when needed
