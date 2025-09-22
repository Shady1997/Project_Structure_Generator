#!/usr/bin/env python3
"""
Fixed Project Structure Generator

A professional tool for creating project folder structures and files
based on text-based architecture definitions.

Author: Assistant
Version: 1.0.1 (Fixed)
"""

import os
import re
import sys
import argparse
import logging
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from datetime import datetime


@dataclass
class FileNode:
    """Represents a file or folder in the project structure."""
    name: str
    path: str
    is_file: bool
    comment: Optional[str] = None
    level: int = 0


class ProjectStructureGenerator:
    """Main class for generating project structures from text definitions."""
    
    def __init__(self, base_path: str = ".", dry_run: bool = False, verbose: bool = False):
        """
        Initialize the generator.
        
        Args:
            base_path: Base directory where the project will be created
            dry_run: If True, only show what would be created without actually creating
            verbose: Enable verbose logging
        """
        self.base_path = Path(base_path).resolve()
        self.dry_run = dry_run
        self.verbose = verbose
        self.setup_logging()
        
    def setup_logging(self):
        """Setup logging configuration."""
        level = logging.DEBUG if self.verbose else logging.INFO
        logging.basicConfig(
            level=level,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.StreamHandler(sys.stdout)
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def parse_structure(self, structure_text: str) -> List[FileNode]:
        """
        Parse the text-based structure definition.
        
        Args:
            structure_text: Multi-line string containing the project structure
            
        Returns:
            List of FileNode objects representing the parsed structure
        """
        lines = structure_text.strip().split('\n')
        nodes = []
        path_stack = []  # Stack to track current directory path
        
        for line_num, line in enumerate(lines, 1):
            try:
                node = self._parse_line(line, path_stack)
                if node:
                    nodes.append(node)
                    if self.verbose:
                        print(f"Parsed: {node.name} -> {node.path} (level: {node.level})")
            except Exception as e:
                self.logger.error(f"Error parsing line {line_num}: {line}")
                self.logger.error(f"Error details: {str(e)}")
                continue
                
        return nodes
    
    def _parse_line(self, line: str, path_stack: List[str]) -> Optional[FileNode]:
        """
        Parse a single line of the structure definition.
        
        Args:
            line: Single line from the structure text
            path_stack: Current path stack for tracking directory hierarchy
            
        Returns:
            FileNode object or None if line should be skipped
        """
        original_line = line
        line = line.rstrip()
        
        # Skip empty lines
        if not line.strip():
            return None
            
        # Extract comment if present
        comment = None
        if '#' in line:
            line_parts = line.split('#', 1)
            line = line_parts[0].rstrip()
            comment = line_parts[1].strip()
        
        # Skip lines that are just comments or tree symbols
        if not line.strip() or line.strip() in ['├──', '└──', '│']:
            return None
        
        # Calculate indentation level
        level = self._calculate_level(original_line)
        
        # Extract the actual name (remove tree symbols)
        name = self._extract_name(line)
        if not name:
            return None
        
        # Determine if it's a file or directory
        is_file = not name.endswith('/')
        if not is_file:
            name = name.rstrip('/')
        
        # Adjust path stack to current level
        # Remove directories from stack that are deeper than current level
        while len(path_stack) > level:
            path_stack.pop()
        
        # Build current path
        if level == 0:
            current_path = name
            path_stack = [name] if not is_file else []
        else:
            current_path = '/'.join(path_stack + [name])
            
            # Update path stack for directories
            if not is_file:
                # Add this directory to the path stack
                if len(path_stack) == level:
                    path_stack.append(name)
                else:
                    # This shouldn't happen with proper structure, but handle it
                    while len(path_stack) < level:
                        path_stack.append('')
                    if len(path_stack) > level:
                        path_stack[level] = name
                    else:
                        path_stack.append(name)
        
        return FileNode(
            name=name,
            path=current_path,
            is_file=is_file,
            comment=comment,
            level=level
        )
    
    def _calculate_level(self, line: str) -> int:
        """Calculate the indentation level of a line."""
        # Remove the actual content to focus on indentation
        stripped = line.lstrip()
        indent_part = line[:len(line) - len(stripped)]
        
        # Count tree symbols and indentation
        level = 0
        i = 0
        
        while i < len(indent_part):
            char = indent_part[i]
            
            if char == '├' or char == '└':
                level += 1
                # Skip the connecting characters
                while i < len(indent_part) and indent_part[i] in '├└─ ':
                    i += 1
                break
            elif char == '│':
                level += 1
                i += 1
            elif char == ' ':
                # Count spaces (typically 4 spaces = 1 level for non-tree format)
                space_count = 0
                while i < len(indent_part) and indent_part[i] == ' ':
                    space_count += 1
                    i += 1
                if space_count >= 4:
                    level += space_count // 4
                else:
                    level += 1  # Even small indentations count
            elif char == '\t':
                level += 1
                i += 1
            else:
                i += 1
        
        return level
    
    def _extract_name(self, line: str) -> str:
        """Extract the actual file/folder name from a line."""
        # Remove all tree drawing characters and extra spaces
        cleaned = re.sub(r'^[│├└─\s]*', '', line)
        cleaned = cleaned.strip()
        
        # Remove any remaining tree symbols that might be scattered
        cleaned = re.sub(r'[├└│─]+', '', cleaned)
        cleaned = cleaned.strip()
        
        return cleaned
    
    def generate_structure(self, nodes: List[FileNode], project_name: str = None) -> bool:
        """
        Generate the actual folder structure and files.
        
        Args:
            nodes: List of FileNode objects to create
            project_name: Optional project name (overrides the root directory)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Use the base path as project root
            project_root = self.base_path
            
            self.logger.info(f"Creating project structure at: {project_root}")
            
            if self.dry_run:
                self.logger.info("DRY RUN MODE - No files will be created")
                self._preview_structure(nodes, project_root)
                return True
            
            # Create project root directory
            project_root.mkdir(parents=True, exist_ok=True)
            
            # Sort nodes by level to create parent directories first
            nodes_sorted = sorted(nodes, key=lambda x: (x.level, not x.is_file))
            
            # Create directories first
            for node in nodes_sorted:
                if not node.is_file:
                    dir_path = project_root / node.path
                    dir_path.mkdir(parents=True, exist_ok=True)
                    self.logger.debug(f"Created directory: {dir_path}")
            
            # Create files
            for node in nodes_sorted:
                if node.is_file:
                    file_path = project_root / node.path
                    # Ensure parent directory exists
                    file_path.parent.mkdir(parents=True, exist_ok=True)
                    
                    # Create file with basic content based on extension
                    content = self._generate_file_content(node)
                    file_path.write_text(content, encoding='utf-8')
                    self.logger.debug(f"Created file: {file_path}")
            
            self.logger.info(f"Successfully created project structure with {len(nodes)} items")
            return True
            
        except Exception as e:
            self.logger.error(f"Error generating structure: {str(e)}")
            import traceback
            self.logger.error(traceback.format_exc())
            return False
    
    def _preview_structure(self, nodes: List[FileNode], project_root: Path):
        """Preview what would be created in dry run mode."""
        print(f"\nProject structure to be created at: {project_root}")
        print("=" * 60)
        
        for node in nodes:
            indent = "  " * node.level
            icon = "📄" if node.is_file else "📁"
            comment_str = f" # {node.comment}" if node.comment else ""
            print(f"{indent}{icon} {node.name} -> {node.path}{comment_str}")
        
        print("=" * 60)
        print(f"Total items: {len(nodes)}")
        print(f"Directories: {len([n for n in nodes if not n.is_file])}")
        print(f"Files: {len([n for n in nodes if n.is_file])}")
    
    def _generate_file_content(self, node: FileNode) -> str:
        """Generate basic content for files based on their extension."""
        file_extension = Path(node.name).suffix.lower()
        
        templates = {
            '.java': self._java_template,
            '.py': self._python_template,
            '.js': self._javascript_template,
            '.ts': self._typescript_template,
            '.md': self._markdown_template,
            '.yml': self._yaml_template,
            '.yaml': self._yaml_template,
            '.xml': self._xml_template,
            '.json': self._json_template,
            '.proto': self._proto_template,
            '.dockerfile': self._dockerfile_template,
        }
        
        template_func = templates.get(file_extension, self._default_template)
        return template_func(node)
    
    def _java_template(self, node: FileNode) -> str:
        """Generate Java file template."""
        class_name = Path(node.name).stem
        
        # Extract package name from path
        path_parts = node.path.split("/")
        package_name = "com.example"
        
        # Find java directory and extract package
        if "java" in path_parts:
            java_index = path_parts.index("java")
            if java_index < len(path_parts) - 1:
                package_parts = path_parts[java_index + 1:-1]  # Exclude filename
                if package_parts:
                    package_name = ".".join(package_parts)
        
        return f"""package {package_name};

/**
 * {node.comment or class_name}
 * 
 * Generated by Project Structure Generator
 * Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
 */
public class {class_name} {{
    
    // TODO: Implement class functionality
    
}}
"""
    
    def _python_template(self, node: FileNode) -> str:
        """Generate Python file template."""
        return f'''"""
{node.comment or node.name}

Generated by Project Structure Generator
Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""


# TODO: Implement module functionality


if __name__ == "__main__":
    pass
'''
    
    def _javascript_template(self, node: FileNode) -> str:
        """Generate JavaScript file template."""
        return f"""/**
 * {node.comment or node.name}
 * 
 * Generated by Project Structure Generator
 * Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
 */

// TODO: Implement functionality

module.exports = {{}};
"""
    
    def _typescript_template(self, node: FileNode) -> str:
        """Generate TypeScript file template."""
        return f"""/**
 * {node.comment or node.name}
 * 
 * Generated by Project Structure Generator
 * Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
 */

// TODO: Implement functionality

export {{}};
"""
    
    def _markdown_template(self, node: FileNode) -> str:
        """Generate Markdown file template."""
        title = Path(node.name).stem.replace('_', ' ').replace('-', ' ').title()
        return f"""# {title}

{node.comment or 'Documentation for ' + title}

Generated by Project Structure Generator  
Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Overview

TODO: Add project overview

## Usage

TODO: Add usage instructions

## Contributing

TODO: Add contribution guidelines
"""
    
    def _yaml_template(self, node: FileNode) -> str:
        """Generate YAML file template."""
        return f"""# {node.comment or node.name}
# Generated by Project Structure Generator
# Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

# TODO: Add YAML configuration
"""
    
    def _xml_template(self, node: FileNode) -> str:
        """Generate XML file template."""
        return f"""<?xml version="1.0" encoding="UTF-8"?>
<!-- {node.comment or node.name} -->
<!-- Generated by Project Structure Generator -->
<!-- Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} -->

<!-- TODO: Add XML content -->
"""
    
    def _json_template(self, node: FileNode) -> str:
        """Generate JSON file template."""
        return f"""{{
  "_comment": "{node.comment or node.name}",
  "_generated": "Project Structure Generator",
  "_created": "{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
}}
"""
    
    def _proto_template(self, node: FileNode) -> str:
        """Generate Protocol Buffer file template."""
        return f"""syntax = "proto3";

// {node.comment or node.name}
// Generated by Project Structure Generator
// Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

option java_multiple_files = true;
option java_package = "com.example.grpc";

// TODO: Define protocol buffer messages and services
"""
    
    def _dockerfile_template(self, node: FileNode) -> str:
        """Generate Dockerfile template."""
        return f"""# {node.comment or node.name}
# Generated by Project Structure Generator
# Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

FROM openjdk:11-jre-slim

# TODO: Add Dockerfile instructions
WORKDIR /app
COPY . .

EXPOSE 8080

CMD ["echo", "TODO: Add startup command"]
"""
    
    def _default_template(self, node: FileNode) -> str:
        """Generate default file template."""
        return f"""# {node.comment or node.name}
# Generated by Project Structure Generator
# Created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

# TODO: Add file content
"""


def main():
    """Main entry point for the command-line interface."""
    parser = argparse.ArgumentParser(
        description="Generate project folder structures from text-based definitions",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python project_generator.py structure.txt
  python project_generator.py structure.txt -o /path/to/output
  python project_generator.py structure.txt --dry-run
  python project_generator.py structure.txt -p my-project --verbose
        """
    )
    
    parser.add_argument("structure_file", help="Path to the structure definition file")
    parser.add_argument("-o", "--output", default=".", 
                       help="Output directory (default: current directory)")
    parser.add_argument("-p", "--project-name", 
                       help="Project name (overrides first directory in structure)")
    parser.add_argument("--dry-run", action="store_true", 
                       help="Show what would be created without actually creating")
    parser.add_argument("-v", "--verbose", action="store_true", 
                       help="Enable verbose output")
    
    args = parser.parse_args()
    
    # Check if structure file exists
    structure_file = Path(args.structure_file)
    if not structure_file.exists():
        print(f"Error: Structure file '{structure_file}' not found")
        sys.exit(1)
    
    # Read structure definition
    try:
        structure_text = structure_file.read_text(encoding='utf-8')
    except Exception as e:
        print(f"Error reading structure file: {e}")
        sys.exit(1)
    
    # Create generator and process structure
    generator = ProjectStructureGenerator(
        base_path=args.output,
        dry_run=args.dry_run,
        verbose=args.verbose
    )
    
    nodes = generator.parse_structure(structure_text)
    if not nodes:
        print("Error: No valid structure found in file")
        sys.exit(1)
    
    success = generator.generate_structure(nodes, args.project_name)
    if not success:
        print("Error: Failed to generate project structure")
        sys.exit(1)
    
    print("Project structure generated successfully!")


if __name__ == "__main__":
    main()