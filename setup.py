# setup.py
#!/usr/bin/env python3
"""
Setup script for Project Structure Generator
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read the README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

# Read requirements
requirements = []
requirements_file = this_directory / "requirements.txt"
if requirements_file.exists():
    with open(requirements_file) as f:
        requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

setup(
    name="project-structure-generator",
    version="1.0.0",
    description="Professional tool for creating project folder structures from text-based definitions",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Your Name",
    author_email="your.email@example.com",
    url="https://github.com/yourusername/project-structure-generator",
    packages=find_packages(),
    include_package_data=True,
    install_requires=requirements,
    extras_require={
        'interactive': ['inquirer>=3.1.0'],
        'dev': [
            'pytest>=7.0.0',
            'pytest-cov>=4.0.0',
            'black>=22.0.0',
            'flake8>=5.0.0',
            'mypy>=1.0.0',
            'sphinx>=5.0.0',
            'sphinx-rtd-theme>=1.0.0',
        ]
    },
    entry_points={
        'console_scripts': [
            'psg=cli_interface:enhanced_cli',
            'project-generator=project_generator:main',
        ],
    },
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Software Development :: Code Generators",
        "Topic :: Utilities",
    ],
    python_requires=">=3.7",
    keywords="project structure generator scaffold boilerplate template",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/project-structure-generator/issues",
        "Source": "https://github.com/yourusername/project-structure-generator",
        "Documentation": "https://project-structure-generator.readthedocs.io/",
    },
)