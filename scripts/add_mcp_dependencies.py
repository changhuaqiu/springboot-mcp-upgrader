#!/usr/bin/env python3
"""
Add MCP dependencies to Spring Boot build files.
Usage: python3 add_mcp_dependencies.py --type maven|gradle --file <path>
"""
import argparse
import re
from pathlib import Path


MCP_DEPENDENCIES_MAVEN = '''    <!-- MCP Server Dependencies -->
    <dependency>
        <groupId>org.springframework.ai</groupId>
        <artifactId>spring-ai-mcp-server-spring-boot-starter</artifactId>
    </dependency>

    <!-- Optional: Resource Management -->
    <dependency>
        <groupId>org.springframework.ai</groupId>
        <artifactId>spring-ai-mcp-server-resource-spring-boot-starter</artifactId>
    </dependency>

    <!-- Optional: Prompt Management -->
    <dependency>
        <groupId>org.springframework.ai</groupId>
        <artifactId>spring-ai-mcp-server-prompt-spring-boot-starter</artifactId>
    </dependency>'''

MCP_DEPENDENCY_MANAGEMENT_MAVEN = '''  <dependencyManagement>
    <dependencies>
      <dependency>
          <groupId>org.springframework.ai</groupId>
          <artifactId>spring-ai-bom</artifactId>
          <version>1.0.0-M5</version>
          <type>pom</type>
          <scope>import</scope>
      </dependency>
    </dependencies>
  </dependencyManagement>'''

MCP_DEPENDENCIES_GRADLE = '''    // MCP Server Dependencies
    implementation 'org.springframework.ai:spring-ai-mcp-server-spring-boot-starter'

    // Optional: Resource Management
    implementation 'org.springframework.ai:spring-ai-mcp-server-resource-spring-boot-starter'

    // Optional: Prompt Management
    implementation 'org.springframework.ai:spring-ai-mcp-server-prompt-spring-boot-starter''

MCP_DEPENDENCY_MANAGEMENT_GRADLE = '''dependencyManagement {
    imports {
        mavenBom "org.springframework.ai:spring-ai-bom:1.0.0-M5"
    }
}'''


def add_to_pom(file_path: str):
    """Add MCP dependencies to pom.xml."""
    with open(file_path, 'r') as f:
        content = f.read()

    # Check if dependencies already exist
    if 'spring-ai-mcp-server' in content:
        print("MCP dependencies already present in pom.xml")
        return False

    # Add dependency management
    if '<dependencyManagement>' not in content:
        # Find <project> tag and add after it
        content = content.replace(
            '<project>',
            '<project>\n' + MCP_DEPENDENCY_MANAGEMENT_MAVEN
        )

    # Add dependencies
    if '<dependencies>' in content:
        content = content.replace(
            '<dependencies>',
            '<dependencies>\n' + MCP_DEPENDENCIES_MAVEN
        )
    else:
        # Add new dependencies section
        content = content.replace(
            '</project>',
            '  <dependencies>\n' + MCP_DEPENDENCIES_MAVEN + '  </dependencies>\n</project>'
        )

    with open(file_path, 'w') as f:
        f.write(content)

    return True


def add_to_gradle(file_path: str):
    """Add MCP dependencies to build.gradle."""
    with open(file_path, 'r') as f:
        content = f.read()

    # Check if dependencies already exist
    if 'spring-ai-mcp-server' in content:
        print("MCP dependencies already present in build.gradle")
        return False

    # Add dependency management
    if 'dependencyManagement' not in content:
        content = content.replace(
            'plugins {',
            MCP_DEPENDENCY_MANAGEMENT_GRADLE + '\n\nplugins {'
        )

    # Add dependencies
    content = content.replace(
        'dependencies {',
        'dependencies {\n' + MCP_DEPENDENCIES_GRADLE
    )

    with open(file_path, 'w') as f:
        f.write(content)

    return True


def main():
    parser = argparse.ArgumentParser(description='Add MCP dependencies to Spring Boot project')
    parser.add_argument('--type', required=True,
                       choices=['maven', 'gradle'],
                       help='Build system type')
    parser.add_argument('--file', required=True,
                       help='Path to build file (pom.xml or build.gradle)')
    args = parser.parse_args()

    file_path = Path(args.file)

    if not file_path.exists():
        print(f"Error: File not found: {args.file}")
        return

    success = False
    if args.type == 'maven':
        success = add_to_pom(args.file)
    elif args.type == 'gradle':
        success = add_to_gradle(args.file)

    if success:
        print(f"Successfully added MCP dependencies to {args.file}")
        print("Next steps:")
        print("  1. Review and modify application.yml configuration")
        print("  2. Add @Tool annotations to your controllers")
        print("  3. Run: mvn clean install or gradle build")


if __name__ == '__main__':
    main()
