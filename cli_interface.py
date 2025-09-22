#!/usr/bin/env python3
"""
Enhanced CLI Interface for Project Structure Generator

Provides advanced command-line functionality with interactive features.
"""

import os
import sys
import argparse
import inquirer
from pathlib import Path
from typing import List, Dict, Any, Optional
import json
import yaml
from datetime import datetime

from project_generator import ProjectStructureGenerator, FileNode
from config_templates import TemplateManager, ProjectAnalyzer, create_sample_structures


class InteractiveCLI:
    """Interactive command-line interface for the project generator."""
    
    def __init__(self):
        self.generator = None
        self.template_manager = None
        self.analyzer = ProjectAnalyzer()
    
    def run_interactive_mode(self):
        """Run the interactive mode for project generation."""
        print("🚀 Welcome to Project Structure Generator")
        print("=" * 50)
        
        # Main menu
        questions = [
            inquirer.List(
                'action',
                message="What would you like to do?",
                choices=[
                    ('Generate project from structure file', 'generate'),
                    ('Create sample structure files', 'samples'),
                    ('Analyze existing structure file', 'analyze'),
                    ('Create custom template configuration', 'config'),
                    ('Interactive project builder', 'builder'),
                    ('Exit', 'exit')
                ]
            )
        ]
        
        answers = inquirer.prompt(questions)
        action = answers['action']
        
        if action == 'generate':
            self.interactive_generate()
        elif action == 'samples':
            self.create_samples()
        elif action == 'analyze':
            self.interactive_analyze()
        elif action == 'config':
            self.create_template_config()
        elif action == 'builder':
            self.interactive_builder()
        else:
            print("Goodbye! 👋")
    
    def interactive_generate(self):
        """Interactive project generation."""
        questions = [
            inquirer.Path(
                'structure_file',
                message="Select structure definition file",
                path_type=inquirer.Path.FILE,
                exists=True
            ),
            inquirer.Path(
                'output_dir',
                message="Select output directory",
                path_type=inquirer.Path.DIRECTORY,
                default='.'
            ),
            inquirer.Text(
                'project_name',
                message="Enter project name (optional)"
            ),
            inquirer.Path(
                'config_file',
                message="Select template configuration file (optional)",
                path_type=inquirer.Path.FILE,
                exists=True,
                default=None
            ),
            inquirer.Confirm(
                'dry_run',
                message="Perform dry run (preview only)?",
                default=True
            ),
            inquirer.Confirm(
                'verbose',
                message="Enable verbose output?",
                default=False
            )
        ]
        
        answers = inquirer.prompt(questions)
        
        # Initialize components
        self.template_manager = TemplateManager(
            Path(answers['config_file']) if answers['config_file'] else None
        )
        
        self.generator = ProjectStructureGenerator(
            base_path=answers['output_dir'],
            dry_run=answers['dry_run'],
            verbose=answers['verbose']
        )
        
        # Override template generation if custom config provided
        if self.template_manager.custom_templates:
            self.generator._generate_file_content = self._custom_file_content
        
        # Process structure
        try:
            structure_text = Path(answers['structure_file']).read_text(encoding='utf-8')
            nodes = self.generator.parse_structure(structure_text)
            
            if not nodes:
                print("❌ No valid structure found in file")
                return
            
            # Show preview
            print(f"\n📊 Structure Analysis:")
            analysis = self.analyzer.analyze_structure(nodes)
            print(f"  - Total items: {analysis['total_items']}")
            print(f"  - Directories: {analysis['directories']}")
            print(f"  - Files: {analysis['files']}")
            print(f"  - Project type: {analysis['project_type']}")
            print(f"  - Languages: {', '.join(analysis['languages_detected'])}")
            
            # Confirm generation
            if not answers['dry_run']:
                confirm = inquirer.prompt([
                    inquirer.Confirm('proceed', message="Proceed with generation?", default=True)
                ])
                
                if not confirm['proceed']:
                    print("Generation cancelled.")
                    return
            
            # Generate structure
            success = self.generator.generate_structure(
                nodes, 
                answers['project_name'] if answers['project_name'] else None
            )
            
            if success:
                print("✅ Project structure generated successfully!")
                
                # Offer to create analysis report
                report_question = inquirer.prompt([
                    inquirer.Confirm(
                        'create_report', 
                        message="Create analysis report?", 
                        default=True
                    )
                ])
                
                if report_question['create_report']:
                    output_dir = Path(answers['output_dir'])
                    project_name = answers['project_name'] or 'generated_project'
                    report_path = output_dir / project_name / 'PROJECT_ANALYSIS.md'
                    self.analyzer.generate_report(nodes, report_path)
                    print(f"📊 Analysis report created: {report_path}")
            else:
                print("❌ Failed to generate project structure")
                
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def _custom_file_content(self, node: FileNode) -> str:
        """Generate file content using custom templates."""
        file_extension = Path(node.name).suffix.lower()
        template_config = self.template_manager.get_template(file_extension)
        
        if template_config:
            # Prepare variables for template expansion
            variables = {
                'filename': node.name,
                'file_path': node.path,
                'class_name': Path(node.name).stem,
                'package': '/'.join(node.path.split('/')[:-1]).replace('/', '.'),
                'description': node.comment or f"Generated {node.name}",
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                **template_config.variables
            }
            
            return self.template_manager.expand_template(
                template_config.template, 
                variables
            )
        
        # Fallback to default generator
        return self.generator._generate_file_content(node)
    
    def create_samples(self):
        """Create sample structure files."""
        print("\n📁 Creating sample structure files...")
        create_sample_structures()
        
        samples_dir = Path("sample_structures")
        print(f"✅ Sample files created in: {samples_dir.absolute()}")
        
        # List created files
        for file in samples_dir.glob("*.txt"):
            print(f"  - {file.name}")
        
        print("\n💡 You can use these files as templates for your own projects!")
    
    def interactive_analyze(self):
        """Interactive structure analysis."""
        questions = [
            inquirer.Path(
                'structure_file',
                message="Select structure file to analyze",
                path_type=inquirer.Path.FILE,
                exists=True
            ),
            inquirer.Confirm(
                'save_report',
                message="Save detailed analysis report?",
                default=True
            )
        ]
        
        answers = inquirer.prompt(questions)
        
        try:
            # Parse structure
            structure_text = Path(answers['structure_file']).read_text(encoding='utf-8')
            generator = ProjectStructureGenerator()
            nodes = generator.parse_structure(structure_text)
            
            if not nodes:
                print("❌ No valid structure found in file")
                return
            
            # Perform analysis
            analysis = self.analyzer.analyze_structure(nodes)
            
            # Display results
            print("\n📊 Structure Analysis Results")
            print("=" * 40)
            print(f"Total Items: {analysis['total_items']}")
            print(f"Directories: {analysis['directories']}")
            print(f"Files: {analysis['files']}")
            print(f"Maximum Depth: {analysis['max_depth']}")
            print(f"Project Type: {analysis['project_type']}")
            print(f"Languages: {', '.join(analysis['languages_detected'])}")
            
            print("\nFile Types Distribution:")
            for ext, count in sorted(analysis['file_types'].items()):
                percentage = (count / analysis['files']) * 100 if analysis['files'] > 0 else 0
                print(f"  {ext}: {count} files ({percentage:.1f}%)")
            
            # Save report if requested
            if answers['save_report']:
                report_path = Path(answers['structure_file']).parent / 'analysis_report.md'
                self.analyzer.generate_report(nodes, report_path)
                print(f"\n📄 Detailed report saved to: {report_path}")
                
        except Exception as e:
            print(f"❌ Error analyzing structure: {e}")
    
    def create_template_config(self):
        """Create custom template configuration."""
        questions = [
            inquirer.List(
                'format',
                message="Select configuration format",
                choices=['YAML', 'JSON']
            ),
            inquirer.Path(
                'output_path',
                message="Enter output file path",
                default='template_config.yml'
            )
        ]
        
        answers = inquirer.prompt(questions)
        
        output_path = Path(answers['output_path'])
        
        # Ensure correct extension
        if answers['format'] == 'YAML' and not output_path.suffix.lower() in ['.yml', '.yaml']:
            output_path = output_path.with_suffix('.yml')
        elif answers['format'] == 'JSON' and not output_path.suffix.lower() == '.json':
            output_path = output_path.with_suffix('.json')
        
        try:
            template_manager = TemplateManager()
            template_manager.save_default_config(output_path)
            print(f"✅ Template configuration created: {output_path}")
            print("💡 Edit this file to customize your templates!")
            
        except Exception as e:
            print(f"❌ Error creating configuration: {e}")
    
    def interactive_builder(self):
        """Interactive project structure builder."""
        print("\n🏗️  Interactive Project Builder")
        print("Build your project structure step by step")
        print("-" * 40)
        
        # Project basics
        questions = [
            inquirer.Text('project_name', message="Project name", validate=lambda _, x: len(x) > 0),
            inquirer.List(
                'project_type',
                message="Project type",
                choices=[
                    'Java Spring Boot Application',
                    'Python Web Service',
                    'React Frontend Application',
                    'Node.js API',
                    'Microservices Architecture',
                    'Custom Structure'
                ]
            )
        ]
        
        answers = inquirer.prompt(questions)
        
        if answers['project_type'] == 'Custom Structure':
            self._build_custom_structure(answers['project_name'])
        else:
            self._build_template_structure(answers['project_name'], answers['project_type'])
    
    def _build_template_structure(self, project_name: str, project_type: str):
        """Build structure from predefined template."""
        templates = {
            'Java Spring Boot Application': self._java_spring_template,
            'Python Web Service': self._python_web_template,
            'React Frontend Application': self._react_template,
            'Node.js API': self._nodejs_template,
            'Microservices Architecture': self._microservices_template
        }
        
        template_func = templates.get(project_type)
        if template_func:
            structure = template_func(project_name)
            self._preview_and_generate_structure(structure, project_name)
    
    def _build_custom_structure(self, project_name: str):
        """Build custom structure interactively."""
        print("\n🔧 Custom Structure Builder")
        print("Add directories and files one by one")
        
        structure_lines = [f"{project_name}/"]
        
        while True:
            questions = [
                inquirer.List(
                    'action',
                    message="What to add?",
                    choices=[
                        ('Add directory', 'dir'),
                        ('Add file', 'file'),
                        ('Preview and generate', 'generate'),
                        ('Cancel', 'cancel')
                    ]
                )
            ]
            
            answer = inquirer.prompt(questions)
            
            if answer['action'] == 'cancel':
                break
            elif answer['action'] == 'generate':
                structure = '\n'.join(structure_lines)
                self._preview_and_generate_structure(structure, project_name)
                break
            else:
                item = self._add_structure_item(answer['action'])
                if item:
                    structure_lines.append(item)
                    print(f"✅ Added: {item}")
    
    def _add_structure_item(self, item_type: str) -> Optional[str]:
        """Add a single structure item."""
        questions = [
            inquirer.Text('name', message=f"Enter {item_type} name"),
            inquirer.Text('path', message="Enter parent path (e.g., src/main)", default=""),
            inquirer.Text('comment', message="Enter comment (optional)", default="")
        ]
        
        answers = inquirer.prompt(questions)
        
        if not answers['name']:
            return None
        
        # Build the structure line
        path_parts = []
        if answers['path']:
            path_parts = answers['path'].split('/')
        
        indent = "│   " * len(path_parts) + "├── "
        name = answers['name']
        if item_type == 'dir':
            name += "/"
        
        comment = f"  # {answers['comment']}" if answers['comment'] else ""
        
        return f"{indent}{name}{comment}"
    
    def _preview_and_generate_structure(self, structure: str, project_name: str):
        """Preview and optionally generate the structure."""
        print("\n👀 Preview:")
        print("-" * 30)
        print(structure)
        print("-" * 30)
        
        questions = [
            inquirer.Confirm('generate', message="Generate this structure?", default=True),
            inquirer.Path(
                'output_dir',
                message="Output directory",
                path_type=inquirer.Path.DIRECTORY,
                default='.'
            ),
            inquirer.Confirm('dry_run', message="Dry run first?", default=True)
        ]
        
        answers = inquirer.prompt(questions)
        
        if answers['generate']:
            generator = ProjectStructureGenerator(
                base_path=answers['output_dir'],
                dry_run=answers['dry_run'],
                verbose=True
            )
            
            nodes = generator.parse_structure(structure)
            success = generator.generate_structure(nodes, project_name)
            
            if success and not answers['dry_run']:
                print("✅ Structure generated successfully!")
            elif success:
                confirm = inquirer.prompt([
                    inquirer.Confirm('final_generate', message="Proceed with actual generation?")
                ])
                
                if confirm['final_generate']:
                    generator.dry_run = False
                    generator.generate_structure(nodes, project_name)
                    print("✅ Structure generated successfully!")
    
    # Template methods for different project types
    def _java_spring_template(self, project_name: str) -> str:
        return f"""{project_name}/
├── src/
│   ├── main/
│   │   ├── java/com/example/{project_name.lower()}/
│   │   │   ├── Application.java                 # Main application class
│   │   │   ├── controller/
│   │   │   │   └── ApiController.java           # REST controllers
│   │   │   ├── service/
│   │   │   │   └── BusinessService.java         # Business logic
│   │   │   ├── repository/
│   │   │   │   └── DataRepository.java          # Data access layer
│   │   │   ├── model/
│   │   │   │   └── Entity.java                  # Data models
│   │   │   └── config/
│   │   │       └── AppConfig.java               # Configuration
│   │   └── resources/
│   │       ├── application.yml                  # App configuration
│   │       └── static/                          # Static resources
│   └── test/
│       └── java/com/example/{project_name.lower()}/
│           └── ApplicationTests.java            # Unit tests
├── target/                                      # Build output
├── pom.xml                                      # Maven configuration
├── Dockerfile                                   # Container definition
└── README.md                                    # Project documentation"""
    
    def _python_web_template(self, project_name: str) -> str:
        return f"""{project_name}/
├── app/
│   ├── __init__.py
│   ├── main.py                                  # Application entry point
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py                            # API routes
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py                            # Configuration
│   │   └── database.py                          # Database setup
│   ├── models/
│   │   ├── __init__.py
│   │   └── user.py                              # Data models
│   └── services/
│       ├── __init__.py
│       └── user_service.py                      # Business logic
├── tests/
│   ├── __init__.py
│   └── test_api.py                              # API tests
├── requirements.txt                             # Dependencies
├── Dockerfile                                   # Container definition
├── docker-compose.yml                           # Docker services
└── README.md                                    # Documentation"""
    
    def _react_template(self, project_name: str) -> str:
        return f"""{project_name}/
├── public/
│   ├── index.html                               # Main HTML
│   └── favicon.ico                              # App icon
├── src/
│   ├── index.js                                 # Entry point
│   ├── App.js                                   # Main component
│   ├── components/
│   │   ├── common/
│   │   │   └── Header.js                        # Header component
│   │   └── pages/
│   │       └── Home.js                          # Home page
│   ├── hooks/
│   │   └── useApi.js                            # Custom hooks
│   ├── services/
│   │   └── api.js                               # API service
│   └── styles/
│       └── globals.css                          # Global styles
├── tests/
│   └── App.test.js                              # Component tests
├── package.json                                 # Dependencies
└── README.md                                    # Documentation"""
    
    def _nodejs_template(self, project_name: str) -> str:
        return f"""{project_name}/
├── src/
│   ├── app.js                                   # Express app setup
│   ├── server.js                                # Server entry point
│   ├── routes/
│   │   ├── index.js                             # Route definitions
│   │   └── api.js                               # API routes
│   ├── controllers/
│   │   └── userController.js                    # Request handlers
│   ├── models/
│   │   └── User.js                              # Data models
│   ├── middleware/
│   │   └── auth.js                              # Middleware functions
│   └── utils/
│       └── helpers.js                           # Utility functions
├── tests/
│   └── api.test.js                              # API tests
├── package.json                                 # Dependencies
├── .env.example                                 # Environment template
├── Dockerfile                                   # Container definition
└── README.md                                    # Documentation"""
    
    def _microservices_template(self, project_name: str) -> str:
        return f"""{project_name}/
├── services/
│   ├── user-service/
│   │   ├── src/
│   │   ├── Dockerfile
│   │   └── package.json
│   ├── order-service/
│   │   ├── src/
│   │   ├── Dockerfile
│   │   └── package.json
│   └── payment-service/
│       ├── src/
│       ├── Dockerfile
│       └── package.json
├── api-gateway/
│   ├── src/
│   ├── Dockerfile
│   └── package.json
├── shared/
│   └── common/
│       └── utils.js                             # Shared utilities
├── infrastructure/
│   ├── kubernetes/
│   │   ├── deployments/
│   │   └── services/
│   └── docker/
├── docker-compose.yml                           # Local development
├── docker-compose.prod.yml                      # Production
└── README.md                                    # Architecture docs"""


def enhanced_cli():
    """Enhanced command-line interface with interactive features."""
    parser = argparse.ArgumentParser(
        description="Professional Project Structure Generator",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic usage
  python cli.py generate structure.txt

  # With custom templates and dry run
  python cli.py generate structure.txt --config templates.yml --dry-run

  # Interactive mode
  python cli.py interactive

  # Create sample structures
  python cli.py samples

  # Analyze structure file
  python cli.py analyze structure.txt

  # Create template configuration
  python cli.py config --format yaml
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Generate command
    generate_parser = subparsers.add_parser('generate', help='Generate project structure')
    generate_parser.add_argument('structure_file', help='Structure definition file')
    generate_parser.add_argument('-o', '--output', default='.', help='Output directory')
    generate_parser.add_argument('-p', '--project-name', help='Project name')
    generate_parser.add_argument('-c', '--config', help='Template configuration file')
    generate_parser.add_argument('--dry-run', action='store_true', help='Preview only')
    generate_parser.add_argument('-v', '--verbose', action='store_true', help='Verbose output')
    
    # Interactive command
    subparsers.add_parser('interactive', help='Run interactive mode')
    
    # Samples command
    subparsers.add_parser('samples', help='Create sample structure files')
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Analyze structure file')
    analyze_parser.add_argument('structure_file', help='Structure file to analyze')
    analyze_parser.add_argument('--report', action='store_true', help='Generate detailed report')
    
    # Config command
    config_parser = subparsers.add_parser('config', help='Create template configuration')
    config_parser.add_argument('--format', choices=['yaml', 'json'], default='yaml', 
                              help='Configuration format')
    config_parser.add_argument('-o', '--output', default='template_config.yml',
                              help='Output file path')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        if args.command == 'interactive':
            cli = InteractiveCLI()
            cli.run_interactive_mode()
            
        elif args.command == 'generate':
            handle_generate_command(args)
            
        elif args.command == 'samples':
            handle_samples_command()
            
        elif args.command == 'analyze':
            handle_analyze_command(args)
            
        elif args.command == 'config':
            handle_config_command(args)
            
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user. Goodbye! 👋")
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


def handle_generate_command(args):
    """Handle the generate command."""
    structure_file = Path(args.structure_file)
    if not structure_file.exists():
        print(f"❌ Structure file '{structure_file}' not found")
        sys.exit(1)
    
    # Initialize template manager if config provided
    template_manager = None
    if args.config:
        config_path = Path(args.config)
        if config_path.exists():
            template_manager = TemplateManager(config_path)
        else:
            print(f"⚠️ Configuration file '{config_path}' not found, using defaults")
    
    # Initialize generator
    generator = ProjectStructureGenerator(
        base_path=args.output,
        dry_run=args.dry_run,
        verbose=args.verbose
    )
    
    # Override template generation if custom config provided
    if template_manager and template_manager.custom_templates:
        original_method = generator._generate_file_content
        
        def custom_file_content(node):
            file_extension = Path(node.name).suffix.lower()
            template_config = template_manager.get_template(file_extension)
            
            if template_config:
                variables = {
                    'filename': node.name,
                    'file_path': node.path,
                    'class_name': Path(node.name).stem,
                    'package': '/'.join(node.path.split('/')[:-1]).replace('/', '.'),
                    'description': node.comment or f"Generated {node.name}",
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    **template_config.variables
                }
                
                return template_manager.expand_template(template_config.template, variables)
            
            return original_method(node)
        
        generator._generate_file_content = custom_file_content
    
    # Read and parse structure
    try:
        structure_text = structure_file.read_text(encoding='utf-8')
        nodes = generator.parse_structure(structure_text)
        
        if not nodes:
            print("❌ No valid structure found in file")
            sys.exit(1)
        
        # Generate structure
        success = generator.generate_structure(nodes, args.project_name)
        
        if success:
            print("✅ Project structure generated successfully!")
        else:
            print("❌ Failed to generate project structure")
            sys.exit(1)
            
    except Exception as e:
        print(f"❌ Error processing structure file: {e}")
        sys.exit(1)


def handle_samples_command():
    """Handle the samples command."""
    print("📁 Creating sample structure files...")
    create_sample_structures()
    
    samples_dir = Path("sample_structures")
    print(f"✅ Sample files created in: {samples_dir.absolute()}")
    
    print("\nAvailable samples:")
    for file in samples_dir.glob("*.txt"):
        print(f"  - {file.name}")
    
    print("\n💡 Use these files as templates with:")
    print("    python cli.py generate sample_structures/<filename>")


def handle_analyze_command(args):
    """Handle the analyze command."""
    structure_file = Path(args.structure_file)
    if not structure_file.exists():
        print(f"❌ Structure file '{structure_file}' not found")
        sys.exit(1)
    
    try:
        # Parse structure
        structure_text = structure_file.read_text(encoding='utf-8')
        generator = ProjectStructureGenerator()
        nodes = generator.parse_structure(structure_text)
        
        if not nodes:
            print("❌ No valid structure found in file")
            sys.exit(1)
        
        # Analyze structure
        analyzer = ProjectAnalyzer()
        analysis = analyzer.analyze_structure(nodes)
        
        # Display results
        print("\n📊 Structure Analysis Results")
        print("=" * 40)
        print(f"📁 Total Items: {analysis['total_items']}")
        print(f"📂 Directories: {analysis['directories']}")
        print(f"📄 Files: {analysis['files']}")
        print(f"📏 Maximum Depth: {analysis['max_depth']}")
        print(f"🏗️ Project Type: {analysis['project_type']}")
        print(f"💻 Languages: {', '.join(analysis['languages_detected']) if analysis['languages_detected'] else 'None detected'}")
        
        if analysis['file_types']:
            print("\n📊 File Types Distribution:")
            for ext, count in sorted(analysis['file_types'].items(), key=lambda x: x[1], reverse=True):
                percentage = (count / analysis['files']) * 100 if analysis['files'] > 0 else 0
                print(f"  {ext:>8}: {count:>3} files ({percentage:>5.1f}%)")
        
        # Generate detailed report if requested
        if args.report:
            report_path = structure_file.parent / f"{structure_file.stem}_analysis.md"
            analyzer.generate_report(nodes, report_path)
            print(f"\n📄 Detailed report saved to: {report_path}")
            
    except Exception as e:
        print(f"❌ Error analyzing structure: {e}")
        sys.exit(1)


def handle_config_command(args):
    """Handle the config command."""
    output_path = Path(args.output)
    
    # Ensure correct extension based on format
    if args.format == 'yaml' and not output_path.suffix.lower() in ['.yml', '.yaml']:
        output_path = output_path.with_suffix('.yml')
    elif args.format == 'json' and not output_path.suffix.lower() == '.json':
        output_path = output_path.with_suffix('.json')
    
    try:
        template_manager = TemplateManager()
        template_manager.save_default_config(output_path)
        
        print(f"✅ Template configuration created: {output_path}")
        print("\n📝 Configuration includes:")
        print("  - Global variables (author, company, license, version)")
        print("  - Custom templates for Python, Java, and Markdown files")
        print("  - Template variable expansion support")
        print("\n💡 Edit the file to customize templates for your needs!")
        print(f"    Use with: python cli.py generate structure.txt --config {output_path}")
        
    except Exception as e:
        print(f"❌ Error creating configuration: {e}")
        sys.exit(1)


if __name__ == "__main__":
    # Check if inquirer is available for interactive mode
    try:
        import inquirer
        enhanced_cli()
    except ImportError:
        print("❌ Interactive mode requires 'inquirer' package")
        print("Install it with: pip install inquirer")
        print("Using basic CLI mode...")
        
        # Fallback to basic CLI
        from project_generator import main
        main()