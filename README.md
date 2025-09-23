# Project Structure Generator

A professional, feature-rich Python tool for creating project folder structures and files from text-based architecture definitions. Generate complete project scaffolds with intelligent file templates, custom configurations, and interactive CLI support.

![Python](https://img.shields.io/badge/python-3.7+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Version](https://img.shields.io/badge/version-1.0.0-brightgreen.svg)

## ✨ Features

- **📁 Universal Structure Support**: Parse any text-based folder structure format
- **🎨 Smart File Generation**: Automatic content generation based on file extensions
- **🔧 Custom Templates**: YAML/JSON configuration for personalized file templates
- **🖥️ Interactive CLI**: User-friendly command-line interface with guided workflows
- **📊 Project Analysis**: Detailed insights into project structure and composition
- **🏗️ Built-in Templates**: Pre-configured templates for popular project types
- **🔍 Dry Run Mode**: Preview changes before actual generation
- **📝 Comprehensive Logging**: Detailed progress tracking and error reporting

## 🚀 Quick Start

### Installation

```bash
# Basic installation
pip install project-structure-generator

# With interactive CLI support
pip install project-structure-generator[interactive]

# Development installation
git clone https://github.com/yourusername/project-structure-generator.git
cd project-structure-generator
pip install -e .[dev,interactive]
```

### Basic Usage

1. **Create a structure definition file** (e.g., `my-project.txt`):

```
my-awesome-app/
├── src/
│   ├── main/
│   │   ├── java/com/example/app/
│   │   │   ├── Application.java         # Main application class
│   │   │   ├── controller/
│   │   │   │   └── ApiController.java   # REST API controller
│   │   │   └── service/
│   │   │       └── BusinessService.java # Business logic
│   │   └── resources/
│   │       └── application.yml          # Configuration file
│   └── test/
│       └── java/com/example/app/
│           └── ApplicationTest.java     # Unit tests
├── Dockerfile                           # Container definition
├── pom.xml                              # Maven build file
└── README.md                            # Project documentation
```

2. **Generate the project structure**:

```bash
# Basic generation
python -m project_generator my-project.txt

# With custom output directory
python -m project_generator my-project.txt -o /path/to/output

# Preview first (dry run)
python -m project_generator my-project.txt --dry-run

# With verbose output
python -m project_generator my-project.txt --verbose
```
## Or using this quick start command but make sure to update "my-project.txt" with your Structure
```bash
python generate_structure.py my-project.txt
```

## 🎯 Advanced Usage

### Interactive Mode

Launch the interactive CLI for guided project creation:

```bash
# Start interactive mode
python -m cli_interface interactive

# Or use the installed command
psg interactive
```

The interactive mode provides:
- **Project type selection** (Java, Python, React, Node.js, Microservices)
- **Step-by-step structure building**
- **Real-time preview**
- **Custom template configuration**

### Command Line Interface

The enhanced CLI provides several powerful commands:

```bash
# Generate project structure
psg generate structure.txt --config templates.yml

# Create sample structure files
psg samples

# Analyze existing structure
psg analyze structure.txt --report

# Create custom template configuration
psg config --format yaml

# Interactive project builder
psg interactive
```

### Custom Templates

Create a template configuration file to customize file generation:

```yaml
# template_config.yml
variables:
  author: "John Doe"
  company: "Acme Corp"
  license: "MIT"
  version: "1.0.0"

templates:
  ".java":
    template: |
      package {package};

      /**
       * {description}
       * 
       * @author {author}
       * @version {version}
       */
      public class {class_name} {
          
          public {class_name}() {
              // TODO: Implement constructor
          }
          
      }
    description: "Java class template"
    variables:
      package: "com.example"

  ".py":
    template: |
      """
      {description}

      Author: {author}
      License: {license}
      """


      def main():
          """Main function."""
          pass


      if __name__ == "__main__":
          main()
    description: "Python module template"
```

Use with:

```bash
psg generate structure.txt --config template_config.yml
```

## 📊 Project Analysis

Analyze your project structures to gain insights:

```bash
# Basic analysis
psg analyze structure.txt

# Generate detailed report
psg analyze structure.txt --report
```

Analysis provides:
- **File type distribution**
- **Programming language detection**
- **Project type identification**
- **Structure depth metrics**
- **Detailed composition report**

## 🏗️ Built-in Project Templates

The tool includes templates for popular project types:

### Java Spring Boot Application
```
my-spring-app/
├── src/main/java/com/example/app/
│   ├── Application.java
│   ├── controller/ApiController.java
│   ├── service/BusinessService.java
│   └── repository/DataRepository.java
├── src/main/resources/application.yml
├── src/test/java/com/example/app/
├── pom.xml
└── README.md
```

### Python Web Service
```
my-python-service/
├── app/
│   ├── main.py
│   ├── api/routes.py
│   ├── core/config.py
│   ├── models/user.py
│   └── services/user_service.py
├── tests/test_api.py
├── requirements.txt
├── Dockerfile
└── README.md
```

### React Frontend Application
```
my-react-app/
├── public/index.html
├── src/
│   ├── App.js
│   ├── components/common/Header.js
│   ├── hooks/useApi.js
│   ├── services/api.js
│   └── styles/globals.css
├── package.json
└── README.md
```

## 📋 Structure Definition Format

The tool supports flexible structure definition formats:

### Tree Format (Recommended)
```
project-name/
├── folder1/
│   ├── subfolder/
│   │   └── file.txt                     # Optional comment
│   └── another-file.py                  # Python module
└── folder2/
    └── config.yml                       # Configuration
```

### Simple Indented Format
```
project-name/
    src/
        main/
            Application.java             # Main class
            utils/
                Helper.java              # Utility class
    test/
        ApplicationTest.java             # Test class
    README.md                            # Documentation
```

### Mixed Format
```
my-project/
├── src/main/java/com/example/
│   ├── Application.java
│   └── controller/
│       └── ApiController.java
├── pom.xml
└── README.md
```

## 🔧 Configuration Options

### Global Configuration

Create a global configuration file in your home directory:

```yaml
# ~/.psg_config.yml
default_author: "Your Name"
default_license: "MIT"
default_company: "Your Company"

project_templates:
  java: "~/.psg_templates/java_template.txt"
  python: "~/.psg_templates/python_template.txt"

output_preferences:
  default_directory: "~/Projects"
  create_git_repo: true
  create_virtual_env: true  # For Python projects
```

### Environment Variables

```bash
export PSG_AUTHOR="Your Name"
export PSG_LICENSE="MIT"
export PSG_DEFAULT_OUTPUT="~/Projects"
export PSG_VERBOSE=true
```

## 🧪 Examples

### Example 1: gRPC Java Service

**Structure Definition** (`grpc-service.txt`):
```
grpc-crud-api/
├── src/main/java/com/example/grpc/
│   ├── GrpcCrudApiApplication.java      # Main application
│   ├── controller/GrpcUserServiceImpl.java
│   ├── service/UserServiceImpl.java
│   ├── repository/UserRepository.java
│   ├── entity/UserEntity.java
│   └── exception/GlobalExceptionHandler.java
├── src/main/proto/user.proto            # Protocol buffer
├── src/main/resources/application.yml
├── docker-compose.yml
├── Dockerfile
├── pom.xml
└── README.md
```

**Generation Command**:
```bash
psg generate grpc-service.txt --project-name my-grpc-service --verbose
```

### Example 2: Microservices Architecture

**Structure Definition** (`microservices.txt`):
```
microservices-platform/
├── services/
│   ├── user-service/
│   │   ├── src/main/java/com/platform/user/
│   │   ├── Dockerfile
│   │   └── pom.xml
│   ├── order-service/
│   │   ├── src/main/java/com/platform/order/
│   │   ├── Dockerfile
│   │   └── pom.xml
│   └── payment-service/
│       ├── src/main/java/com/platform/payment/
│       ├── Dockerfile
│       └── pom.xml
├── api-gateway/
│   ├── src/main/java/com/platform/gateway/
│   ├── Dockerfile
│   └── pom.xml
├── infrastructure/
│   ├── kubernetes/
│   │   ├── deployments/
│   │   └── services/
│   └── terraform/main.tf
├── docker-compose.yml
└── README.md
```

**Generation with Custom Templates**:
```bash
psg generate microservices.txt \
  --config enterprise_templates.yml \
  --output ~/workspace \
  --project-name payment-platform
```

### Example 3: Python Machine Learning Project

**Structure Definition** (`ml-project.txt`):
```
ml-classification-project/
├── data/
│   ├── raw/                             # Raw data files
│   ├── processed/                       # Processed data
│   └── external/                        # External datasets
├── notebooks/
│   ├── 01-data-exploration.ipynb        # EDA notebook
│   ├── 02-data-preprocessing.ipynb      # Data cleaning
│   └── 03-model-training.ipynb          # Model development
├── src/
│   ├── __init__.py
│   ├── data/
│   │   ├── __init__.py
│   │   └── data_loader.py               # Data loading utilities
│   ├── features/
│   │   ├── __init__.py
│   │   └── feature_engineering.py       # Feature engineering
│   ├── models/
│   │   ├── __init__.py
│   │   ├── train_model.py               # Training pipeline
│   │   └── predict_model.py             # Prediction pipeline
│   └── visualization/
│       ├── __init__.py
│       └── visualize.py                 # Visualization utilities
├── tests/
│   ├── __init__.py
│   ├── test_data_loader.py
│   └── test_models.py
├── models/                              # Trained model artifacts
├── reports/
│   └── figures/                         # Generated graphics
├── requirements.txt
├── setup.py
├── Makefile
└── README.md
```

## 🛠️ API Reference

### ProjectStructureGenerator Class

```python
from project_generator import ProjectStructureGenerator

generator = ProjectStructureGenerator(
    base_path="./output",
    dry_run=False,
    verbose=True
)

# Parse structure from text
nodes = generator.parse_structure(structure_text)

# Generate the project
success = generator.generate_structure(nodes, project_name="my-project")
```

### TemplateManager Class

```python
from config_templates import TemplateManager

# Initialize with custom config
template_manager = TemplateManager(config_path="templates.yml")

# Get template for file extension
template_config = template_manager.get_template(".py")

# Expand template with variables
content = template_manager.expand_template(
    template_config.template,
    {"class_name": "MyClass", "author": "John Doe"}
)
```

### ProjectAnalyzer Class

```python
from config_templates import ProjectAnalyzer

analyzer = ProjectAnalyzer()

# Analyze parsed structure
analysis = analyzer.analyze_structure(nodes)
print(f"Project type: {analysis['project_type']}")
print(f"Languages: {analysis['languages_detected']}")

# Generate detailed report
analyzer.generate_report(nodes, output_path="analysis.md")
```

## 🧪 Testing

Run the test suite:

```bash
# Install development dependencies
pip install -e .[dev]

# Run all tests
pytest

# Run tests with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_project_generator.py

# Run with verbose output
pytest -v
```

### Test Structure

```
tests/
├── test_project_generator.py           # Core generator tests
├── test_template_manager.py            # Template system tests
├── test_cli_interface.py               # CLI interface tests
├── test_project_analyzer.py            # Analysis functionality tests
├── fixtures/
│   ├── sample_structures/              # Test structure files
│   └── expected_outputs/               # Expected generation results
└── conftest.py                         # Test configuration
```

## 📚 Best Practices

### Structure Definition Guidelines

1. **Use Consistent Indentation**: Stick to either spaces or tabs
2. **Add Meaningful Comments**: Describe the purpose of files and folders
3. **Group Related Items**: Organize similar files together
4. **Use Clear Naming**: Choose descriptive file and folder names
5. **Follow Conventions**: Use established patterns for your technology stack

### Template Design

1. **Keep Templates Simple**: Focus on essential boilerplate
2. **Use Variables Wisely**: Make templates flexible but not overly complex
3. **Include Documentation**: Add comments and docstrings
4. **Follow Standards**: Adhere to language-specific conventions
5. **Test Templates**: Verify generated code compiles and runs

### Project Organization

```yaml
# Good structure organization
my-project/
├── docs/                               # Documentation
├── src/                                # Source code
├── tests/                              # Test files
├── scripts/                            # Utility scripts
├── config/                             # Configuration files
├── docker/                             # Docker-related files
└── .github/                            # GitHub workflows
```

## 🔍 Troubleshooting

### Common Issues

**Issue**: "No valid structure found in file"
```bash
# Solution: Check file encoding and format
file -I structure.txt
# Ensure UTF-8 encoding and proper line endings
```

**Issue**: "Permission denied when creating files"
```bash
# Solution: Check directory permissions
ls -la /path/to/output
chmod 755 /path/to/output
```

**Issue**: "Template variable not found"
```bash
# Solution: Check template configuration
psg config --format yaml  # Create default config
# Edit the config to include missing variables
```

**Issue**: "Interactive mode not available"
```bash
# Solution: Install interactive dependencies
pip install project-structure-generator[interactive]
```

### Debug Mode

Enable debug logging for detailed troubleshooting:

```bash
export PSG_DEBUG=true
psg generate structure.txt --verbose
```

### Log Files

Logs are written to:
- **Linux/macOS**: `~/.psg/logs/psg.log`
- **Windows**: `%USERPROFILE%\.psg\logs\psg.log`

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

### Development Setup

```bash
# Fork and clone the repository
git clone https://github.com/yourusername/project-structure-generator.git
cd project-structure-generator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e .[dev,interactive]

# Run tests
pytest

# Run linting
flake8 *.py
black *.py

# Run type checking
mypy *.py
```

### Contribution Guidelines

1. **Fork the repository**
2. **Create a feature branch**: `git checkout -b feature/amazing-feature`
3. **Write tests** for your changes
4. **Run the test suite**: `pytest`
5. **Follow code style**: Use `black` and `flake8`
6. **Update documentation** as needed
7. **Submit a pull request**

## 📖 Changelog

### Version 1.0.0 (2024-01-XX)
- ✨ Initial release
- 📁 Universal structure parsing
- 🎨 Smart file generation
- 🔧 Custom template system
- 🖥️ Interactive CLI interface
- 📊 Project analysis features
- 🏗️ Built-in project templates
- 📝 Comprehensive documentation

## 🔗 Links

- **Documentation**: [https://project-structure-generator.readthedocs.io/](https://project-structure-generator.readthedocs.io/)
- **PyPI Package**: [https://pypi.org/project/project-structure-generator/](https://pypi.org/project/project-structure-generator/)
- **GitHub Repository**: [https://github.com/yourusername/project-structure-generator](https://github.com/yourusername/project-structure-generator)
- **Issue Tracker**: [https://github.com/yourusername/project-structure-generator/issues](https://github.com/yourusername/project-structure-generator/issues)

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Inspired by modern project scaffolding tools
- Built with Python's powerful standard library
- Uses `inquirer` for interactive CLI experience
- Leverages `PyYAML` for configuration management

## 💡 Support

- 📖 **Documentation**: Check our comprehensive docs
- 🐛 **Bug Reports**: Use GitHub Issues
- 💬 **Discussions**: Join GitHub Discussions
- 📧 **Email**: contact@project-structure-generator.com

---

**Made with ❤️ by the Project Structure Generator team (Shady Ahmed)**