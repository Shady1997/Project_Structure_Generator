"""
Configuration and Template Management System

Handles custom templates, configuration files, and template expansion.
"""

import json
import yaml
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass, field
import logging


@dataclass
class TemplateConfig:
    """Configuration for custom file templates."""
    extension: str
    template: str
    variables: Dict[str, Any] = field(default_factory=dict)
    description: str = ""


class TemplateManager:
    """Manages file templates and configuration."""
    
    def __init__(self, config_path: Optional[Path] = None):
        """
        Initialize template manager.
        
        Args:
            config_path: Path to custom configuration file
        """
        self.logger = logging.getLogger(__name__)
        self.config_path = config_path
        self.custom_templates: Dict[str, TemplateConfig] = {}
        self.global_variables: Dict[str, Any] = {}
        
        if config_path and config_path.exists():
            self.load_config(config_path)
    
    def load_config(self, config_path: Path):
        """Load configuration from file."""
        try:
            if config_path.suffix.lower() in ['.yml', '.yaml']:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = yaml.safe_load(f)
            else:
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
            
            self._parse_config(config)
            self.logger.info(f"Loaded configuration from {config_path}")
            
        except Exception as e:
            self.logger.error(f"Error loading configuration: {e}")
    
    def _parse_config(self, config: Dict[str, Any]):
        """Parse configuration dictionary."""
        # Load global variables
        self.global_variables = config.get('variables', {})
        
        # Load custom templates
        templates = config.get('templates', {})
        for ext, template_config in templates.items():
            if isinstance(template_config, str):
                # Simple string template
                self.custom_templates[ext] = TemplateConfig(
                    extension=ext,
                    template=template_config
                )
            else:
                # Detailed template configuration
                self.custom_templates[ext] = TemplateConfig(
                    extension=ext,
                    template=template_config.get('template', ''),
                    variables=template_config.get('variables', {}),
                    description=template_config.get('description', '')
                )
    
    def get_template(self, file_extension: str) -> Optional[TemplateConfig]:
        """Get template configuration for file extension."""
        return self.custom_templates.get(file_extension)
    
    def expand_template(self, template: str, variables: Dict[str, Any]) -> str:
        """Expand template with variables."""
        try:
            # Combine global and local variables
            all_vars = {**self.global_variables, **variables}
            return template.format(**all_vars)
        except KeyError as e:
            self.logger.warning(f"Template variable not found: {e}")
            return template
        except Exception as e:
            self.logger.error(f"Error expanding template: {e}")
            return template
    
    def save_default_config(self, output_path: Path):
        """Save a default configuration file."""
        default_config = {
            "variables": {
                "author": "Your Name",
                "company": "Your Company",
                "license": "MIT",
                "version": "1.0.0"
            },
            "templates": {
                ".py": {
                    "template": '''"""
{description}

Author: {author}
License: {license}
Version: {version}
"""


def main():
    """Main function."""
    pass


if __name__ == "__main__":
    main()
''',
                    "description": "Python module template",
                    "variables": {
                        "description": "Python module"
                    }
                },
                ".java": {
                    "template": '''package {package};

/**
 * {description}
 * 
 * @author {author}
 * @version {version}
 */
public class {class_name} {{
    
    /**
     * Constructor for {class_name}.
     */
    public {class_name}() {{
        // TODO: Implement constructor
    }}
    
}}
''',
                    "description": "Java class template"
                },
                ".md": {
                    "template": '''# {title}

{description}

## Overview

TODO: Add overview

## Installation

TODO: Add installation instructions

## Usage

TODO: Add usage examples

## License

This project is licensed under the {license} License.

## Author

{author}
''',
                    "description": "Markdown documentation template"
                }
            }
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            if output_path.suffix.lower() in ['.yml', '.yaml']:
                yaml.dump(default_config, f, default_flow_style=False, indent=2)
            else:
                json.dump(default_config, f, indent=2)


class ProjectAnalyzer:
    """Analyzes project structures and provides insights."""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def analyze_structure(self, nodes: List) -> Dict[str, Any]:
        """
        Analyze the parsed project structure.
        
        Args:
            nodes: List of FileNode objects
            
        Returns:
            Analysis results dictionary
        """
        analysis = {
            'total_items': len(nodes),
            'directories': 0,
            'files': 0,
            'file_types': {},
            'max_depth': 0,
            'languages_detected': set(),
            'project_type': 'Unknown'
        }
        
        for node in nodes:
            if node.is_file:
                analysis['files'] += 1
                
                # Analyze file extension
                ext = Path(node.name).suffix.lower()
                if ext:
                    analysis['file_types'][ext] = analysis['file_types'].get(ext, 0) + 1
                    
                    # Detect programming languages
                    lang = self._detect_language(ext)
                    if lang:
                        analysis['languages_detected'].add(lang)
            else:
                analysis['directories'] += 1
            
            # Track maximum depth
            analysis['max_depth'] = max(analysis['max_depth'], node.level)
        
        # Convert set to list for JSON serialization
        analysis['languages_detected'] = list(analysis['languages_detected'])
        
        # Detect project type
        analysis['project_type'] = self._detect_project_type(analysis)
        
        return analysis
    
    def _detect_language(self, extension: str) -> Optional[str]:
        """Detect programming language from file extension."""
        language_map = {
            '.py': 'Python',
            '.java': 'Java',
            '.js': 'JavaScript',
            '.ts': 'TypeScript',
            '.cpp': 'C++',
            '.c': 'C',
            '.cs': 'C#',
            '.go': 'Go',
            '.rs': 'Rust',
            '.php': 'PHP',
            '.rb': 'Ruby',
            '.swift': 'Swift',
            '.kt': 'Kotlin',
            '.scala': 'Scala',
            '.sh': 'Shell',
            '.sql': 'SQL',
            '.proto': 'Protocol Buffers'
        }
        return language_map.get(extension)
    
    def _detect_project_type(self, analysis: Dict[str, Any]) -> str:
        """Detect project type based on file analysis."""
        file_types = analysis.get('file_types', {})
        languages = set(analysis.get('languages_detected', []))
        
        # Web project detection
        if '.html' in file_types or '.css' in file_types or '.js' in file_types:
            if '.ts' in file_types:
                return 'TypeScript Web Application'
            return 'Web Application'
        
        # Mobile development
        if '.swift' in file_types or '.kt' in file_types:
            return 'Mobile Application'
        
        # Backend/API detection
        if 'Java' in languages:
            if '.proto' in file_types:
                return 'gRPC Java Service'
            return 'Java Application'
        
        if 'Python' in languages:
            if any(framework in str(file_types) for framework in ['flask', 'django', 'fastapi']):
                return 'Python Web Service'
            return 'Python Application'
        
        # DevOps/Infrastructure
        if 'dockerfile' in str(file_types).lower() or '.yml' in file_types:
            return 'Containerized Application'
        
        # Default based on primary language
        if languages:
            primary_lang = list(languages)[0]
            return f'{primary_lang} Project'
        
        return 'Mixed/Unknown Project'
    
    def generate_report(self, nodes: List, output_path: Path):
        """Generate a detailed analysis report."""
        analysis = self.analyze_structure(nodes)
        
        report = f"""# Project Structure Analysis Report

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Overview

- **Total Items**: {analysis['total_items']}
- **Directories**: {analysis['directories']}
- **Files**: {analysis['files']}
- **Maximum Depth**: {analysis['max_depth']}
- **Project Type**: {analysis['project_type']}

## Programming Languages Detected

{', '.join(analysis['languages_detected']) if analysis['languages_detected'] else 'None detected'}

## File Types Distribution

"""
        
        for ext, count in sorted(analysis['file_types'].items()):
            percentage = (count / analysis['files']) * 100 if analysis['files'] > 0 else 0
            report += f"- **{ext}**: {count} files ({percentage:.1f}%)\n"
        
        report += "\n## Project Structure\n\n```\n"
        
        # Add visual structure representation
        for node in nodes:
            indent = "  " * node.level
            icon = "📄" if node.is_file else "📁"
            comment_str = f" # {node.comment}" if node.comment else ""
            report += f"{indent}{icon} {node.name}{comment_str}\n"
        
        report += "```\n"
        
        output_path.write_text(report, encoding='utf-8')
        self.logger.info(f"Analysis report saved to {output_path}")


def create_sample_structures():
    """Create sample structure files for different project types."""
    samples = {
        'grpc-java-service.txt': '''grpc-crud-api/
├── src/
│   ├── main/
│   │   ├── java/com/example/grpc/
│   │   │   ├── GrpcCrudApiApplication.java      # Main application class
│   │   │   ├── controller/
│   │   │   │   └── GrpcUserServiceImpl.java     # gRPC service implementation
│   │   │   ├── service/
│   │   │   │   ├── UserBusinessService.java     # Business service interface
│   │   │   │   └── UserServiceImpl.java         # Business logic implementation
│   │   │   ├── repository/
│   │   │   │   └── UserRepository.java          # JPA repository
│   │   │   ├── entity/
│   │   │   │   └── UserEntity.java              # JPA entity
│   │   │   ├── mapper/
│   │   │   │   └── UserMapper.java              # Entity-Proto mapper
│   │   │   ├── exception/
│   │   │   │   ├── UserNotFoundException.java   # Custom exceptions
│   │   │   │   ├── UserAlreadyExistsException.java
│   │   │   │   └── GlobalExceptionHandler.java  # Global error handling
│   │   │   └── client/
│   │   │       └── GrpcClientTest.java          # Test client
│   │   ├── proto/
│   │   │   └── user.proto                       # Protocol buffer definition
│   │   └── resources/
│   │       └── application.yml                  # Application configuration
│   └── test/
│       └── java/com/example/grpc/service/
│           └── UserServiceTest.java             # Unit tests
├── target/generated-sources/protobuf/           # Generated gRPC classes
├── docker-compose.yml                           # Multi-service orchestration
├── Dockerfile                                   # Container definition
├── pom.xml                                      # Maven build configuration
└── README.md                                    # Project documentation''',

        'python-web-service.txt': '''python-web-service/
├── app/
│   ├── __init__.py                              # Package initialization
│   ├── main.py                                  # Application entry point
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py                          # Authentication routes
│   │   │   ├── users.py                         # User management routes
│   │   │   └── health.py                        # Health check routes
│   │   └── dependencies.py                      # Route dependencies
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py                            # Application configuration
│   │   ├── database.py                          # Database connection
│   │   ├── security.py                          # Security utilities
│   │   └── logging.py                           # Logging configuration
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py                              # Base model class
│   │   ├── user.py                              # User model
│   │   └── auth.py                              # Authentication models
│   ├── services/
│   │   ├── __init__.py
│   │   ├── user_service.py                      # User business logic
│   │   └── auth_service.py                      # Authentication service
│   └── utils/
│       ├── __init__.py
│       ├── validators.py                        # Input validation
│       └── helpers.py                           # Utility functions
├── tests/
│   ├── __init__.py
│   ├── conftest.py                              # Test configuration
│   ├── test_auth.py                             # Authentication tests
│   ├── test_users.py                            # User tests
│   └── test_utils.py                            # Utility tests
├── migrations/                                  # Database migrations
├── requirements.txt                             # Python dependencies
├── requirements-dev.txt                         # Development dependencies
├── docker-compose.yml                           # Docker services
├── Dockerfile                                   # Container definition
├── .env.example                                 # Environment variables template
├── .gitignore                                   # Git ignore rules
└── README.md                                    # Project documentation''',

        'react-frontend.txt': '''react-frontend/
├── public/
│   ├── index.html                               # Main HTML template
│   ├── favicon.ico                              # App favicon
│   └── manifest.json                            # PWA manifest
├── src/
│   ├── index.js                                 # Application entry point
│   ├── App.js                                   # Main App component
│   ├── App.css                                  # Global styles
│   ├── components/
│   │   ├── common/
│   │   │   ├── Header.js                        # Header component
│   │   │   ├── Footer.js                        # Footer component
│   │   │   ├── Loading.js                       # Loading spinner
│   │   │   └── Button.js                        # Reusable button
│   │   ├── auth/
│   │   │   ├── Login.js                         # Login form
│   │   │   ├── Register.js                      # Registration form
│   │   │   └── ProtectedRoute.js                # Route protection
│   │   └── dashboard/
│   │       ├── Dashboard.js                     # Main dashboard
│   │       ├── UserProfile.js                   # User profile
│   │       └── Settings.js                      # Settings page
│   ├── hooks/
│   │   ├── useAuth.js                           # Authentication hook
│   │   ├── useApi.js                            # API interaction hook
│   │   └── useLocalStorage.js                   # Local storage hook
│   ├── services/
│   │   ├── api.js                               # API service
│   │   ├── auth.js                              # Authentication service
│   │   └── storage.js                           # Storage utilities
│   ├── context/
│   │   ├── AuthContext.js                       # Authentication context
│   │   └── AppContext.js                        # Global app context
│   ├── utils/
│   │   ├── constants.js                         # App constants
│   │   ├── helpers.js                           # Utility functions
│   │   └── validators.js                        # Form validation
│   └── styles/
│       ├── globals.css                          # Global styles
│       ├── variables.css                        # CSS variables
│       └── components.css                       # Component styles
├── tests/
│   ├── components/
│   │   └── App.test.js                          # Component tests
│   └── utils/
│       └── helpers.test.js                      # Utility tests
├── package.json                                 # NPM dependencies
├── package-lock.json                            # Dependency lock file
├── .gitignore                                   # Git ignore rules
├── .env.example                                 # Environment variables
└── README.md                                    # Project documentation''',

        'microservices-architecture.txt': '''microservices-platform/
├── services/
│   ├── user-service/
│   │   ├── src/
│   │   │   └── main/java/com/platform/user/     # User service implementation
│   │   ├── Dockerfile                           # Service container
│   │   └── pom.xml                              # Maven configuration
│   ├── order-service/
│   │   ├── src/
│   │   │   └── main/java/com/platform/order/    # Order service implementation
│   │   ├── Dockerfile
│   │   └── pom.xml
│   ├── payment-service/
│   │   ├── src/
│   │   │   └── main/java/com/platform/payment/  # Payment service implementation
│   │   ├── Dockerfile
│   │   └── pom.xml
│   └── notification-service/
│       ├── src/
│       │   └── main/java/com/platform/notify/   # Notification service
│       ├── Dockerfile
│       └── pom.xml
├── api-gateway/
│   ├── src/
│   │   └── main/java/com/platform/gateway/      # API Gateway implementation
│   ├── Dockerfile
│   └── pom.xml
├── shared/
│   ├── common-lib/
│   │   └── src/main/java/com/platform/common/   # Shared utilities
│   └── proto-definitions/
│       ├── user.proto                           # User service protobuf
│       ├── order.proto                          # Order service protobuf
│       └── payment.proto                        # Payment service protobuf
├── infrastructure/
│   ├── kubernetes/
│   │   ├── namespaces/
│   │   ├── services/
│   │   ├── deployments/
│   │   └── ingress/
│   ├── terraform/
│   │   ├── modules/
│   │   ├── environments/
│   │   └── main.tf                              # Infrastructure as code
│   └── monitoring/
│       ├── prometheus/
│       ├── grafana/
│       └── jaeger/
├── docker-compose.yml                           # Local development setup
├── docker-compose.prod.yml                      # Production setup
└── README.md                                    # Architecture documentation'''
    }
    
    samples_dir = Path("sample_structures")
    samples_dir.mkdir(exist_ok=True)
    
    for filename, content in samples.items():
        (samples_dir / filename).write_text(content, encoding='utf-8')