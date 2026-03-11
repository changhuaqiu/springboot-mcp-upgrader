#!/usr/bin/env python3
"""
Scan Spring Boot controllers and suggest MCP tool conversions.
Usage: python3 scan_controllers.py --source-dir <path> --output <file>
"""
import argparse
import re
from pathlib import Path
from typing import List, Dict, Tuple


def scan_controllers(source_dir: str) -> List[Dict[str, any]]:
    """Scan for Spring Boot controllers and extract endpoints."""
    controllers = []

    controller_files = Path(source_dir).rglob('**/*Controller.java')

    for file_path in controller_files:
        with open(file_path, 'r') as f:
            content = f.read()

            # Extract class name
            class_match = re.search(r'public\s+class\s+(\w+).*Controller', content)
            if not class_match:
                continue

            class_name = class_match.group(1)

            # Extract request mappings
            endpoints = []

            # Find all @GetMapping, @PostMapping, @PutMapping, @DeleteMapping
            for mapping in ['GetMapping', 'PostMapping', 'PutMapping', 'DeleteMapping']:
                pattern = rf'@{mapping}\s*\([^)]*\)\s+public\s+(\w+\s+\w+(?:<[^>]+>)?\s+(\w+))'
                for match in re.finditer(pattern, content):
                    method = match.group(1)
                    return_type = match.group(2)
                    endpoint = f"{class_name}.{method}"

                    # Extract parameters
                    params = []
                    param_pattern = rf'@PathVariable\s+(\w+\s+\w+)|@RequestBody\s+(\w+\s+\w+)|@RequestParam\s+(?:value\s*=\s*"([^"]+)"\s*)?(\w+\s+\w+)'
                    for param_match in re.finditer(param_pattern, content[match.start():match.start()+500]):
                        params.append(param_match.group(1) or param_match.group(2))

                    endpoints.append({
                        'method': method,
                        'type': return_type,
                        'mapping': mapping.lower().replace('mapping', ''),
                        'parameters': params,
                        'file': str(file_path.relative_to(source_dir))
                    })

            if endpoints:
                controllers.append({
                    'class_name': class_name,
                    'file': str(file_path.relative_to(source_dir)),
                    'endpoints': endpoints
                })

    return controllers


def generate_tool_suggestion(controller: Dict, endpoint: Dict) -> str:
    """Generate MCP tool annotation for an endpoint."""
    method_name = endpoint['method']
    mapping = endpoint['mapping']

    # Generate description from method name
    description = f"{endpoint['type']} {mapping.replace('_', ' ')}"

    return f'''    @Tool(
        name = "{method_name}",
        description = "{description}"
    )'''


def generate_mcp_tool_class(controller: Dict) -> str:
    """Generate a new MCP tool class for a controller."""
    class_name = controller['class_name']
    package_match = re.search(r'package\s+([^;]+)', controller.get('content', ''))
    package_name = package_match.group(1) if package_match else 'com.example'

    result = f'''package {package_name}.mcp;

import org.springframework.ai.mcp.server.annotation.*;
import org.springframework.stereotype.*;
import {package_name}.service.{class_name.replace('Controller', '')}Service;
import {package_name}.model.*;

@Service
public class {class_name}McpService {'''

    for endpoint in controller['endpoints']:
        result += '\n\n' + generate_tool_suggestion(controller, endpoint)

    result += '''
}'''

    return result


def main():
    parser = argparse.ArgumentParser(description='Scan controllers and suggest MCP tools')
    parser.add_argument('--source-dir', required=True,
                       help='Source directory of Spring Boot project')
    parser.add_argument('--output', default='mcp-tools-suggestions.md',
                       help='Output file for suggestions')
    args = parser.parse_args()

    source_dir = Path(args.source_dir)
    if not source_dir.exists():
        print(f"Error: Source directory not found: {args.source_dir}")
        return

    # Scan controllers
    controllers = scan_controllers(args.source_dir)

    if not controllers:
        print("No controllers found in the project")
        return

    # Generate suggestions
    output = ['# MCP Tool Conversion Suggestions\n']
    output.append(f'Found {len(controllers)} controller(s)\n')

    for controller in controllers:
        output.append(f'\n## {controller["class_name"]}\n')
        output.append(f'**File:** `{controller["file"]}`\n')
        output.append(f'**Endpoints:** {len(controller["endpoints"])}\n\n')

        output.append('### Suggested MCP Tools:\n')
        for endpoint in controller['endpoints']:
            output.append('```java')
            output.append(generate_tool_suggestion(controller, endpoint))
            output.append('```\n')

        # Generate full service class
        output.append('\n### Suggested MCP Service Class:\n')
        output.append('```java')
        output.append(generate_mcp_tool_class(controller))
        output.append('```\n')

    # Write output
    with open(args.output, 'w') as f:
        f.write('\n'.join(output))

    print(f"Found {len(controllers)} controller(s) with {sum(len(c['endpoints']) for c in controllers)} endpoints")
    print(f"Suggestions written to: {args.output}")


if __name__ == '__main__':
    main()
