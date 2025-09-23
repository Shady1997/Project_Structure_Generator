import os
import sys

# === Special file contents ===
special_files = {
    'pom.xml': """<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>

    <groupId>org.example</groupId>
    <artifactId>untitled</artifactId>
    <version>1.0-SNAPSHOT</version>

    <properties>
        <maven.compiler.source>22</maven.compiler.source>
        <maven.compiler.target>22</maven.compiler.target>
        <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
    </properties>

</project>
""",
    '.gitignore': """.gradle
build/
!gradle/wrapper/gradle-wrapper.jar
!**/src/main/**/build/
!**/src/test/**/build/
.kotlin

### IntelliJ IDEA ###
.idea/modules.xml
.idea/jarRepositories.xml
.idea/compiler.xml
.idea/libraries/
*.iws
*.iml
*.ipr
out/
!**/src/main/**/out/
!**/src/test/**/out/

### Eclipse ###
.apt_generated
.classpath
.factorypath
.project
.settings
.springBeans
.sts4-cache
bin/
!**/src/main/**/bin/
!**/src/test/**/bin/

### NetBeans ###
/nbproject/private/
/nbbuild/
/dist/
/nbdist/
/.nb-gradle/

### VS Code ###
.vscode/

### Mac OS ###
.DS_Store
""",
    'build.gradle': """plugins { 
    id("java")
}

group = "org.example"
version = "1.0-SNAPSHOT"

repositories {
    mavenCentral()
}

dependencies {
    testImplementation(platform("org.junit:junit-bom:5.10.0"))
    testImplementation("org.junit.jupiter:junit-jupiter")
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
}

tasks.test {
    useJUnitPlatform()
}
""",
    'build.gradle.kts': """plugins { 
    id("java")
}

group = "org.example"
version = "1.0-SNAPSHOT"

repositories {
    mavenCentral()
}

dependencies {
    testImplementation(platform("org.junit:junit-bom:5.10.0"))
    testImplementation("org.junit.jupiter:junit-jupiter")
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
}

tasks.test {
    useJUnitPlatform()
}
""",
    'settings.gradle': 'rootProject.name = ""\n',
    'settings.gradle.kts': 'rootProject.name = ""\n',
    'gradlew': """#!/bin/sh
APP_HOME=$(cd "${0%/*}" && pwd)
CLASSPATH=$APP_HOME/gradle/wrapper/gradle-wrapper.jar
exec java -classpath "$CLASSPATH" org.gradle.wrapper.GradleWrapperMain "$@"
""",
    'gradlew.bat': """@echo off
set DIR=%~dp0
set APP_HOME=%DIR%
set CLASSPATH=%APP_HOME%\\gradle\\wrapper\\gradle-wrapper.jar
java -classpath "%CLASSPATH%" org.gradle.wrapper.GradleWrapperMain %*
"""
}


# === Generate Java file content with package and optional main ===
def generate_java_code(file_path, class_name):
    package_name = ""
    norm_path = os.path.normpath(file_path)
    path_parts = norm_path.split(os.sep)

    if "java" in path_parts:
        java_index = path_parts.index("java")
        package_parts = path_parts[java_index + 1:-1]
        if package_parts:
            package_name = ".".join(package_parts)

    code_lines = []

    if package_name:
        code_lines.append(f"package {package_name};\n")

    code_lines.append(f"public class {class_name} {{")
    if class_name.lower().endswith("application") or class_name.lower() == "main":
        code_lines.append("    public static void main(String[] args) {")
        code_lines.append('        System.out.println("Hello, world!");')
        code_lines.append("    }")
    code_lines.append("}")
    return "\n".join(code_lines)


# === Parse project structure from tree-like input ===
def parse_structure(structure_text):
    lines = structure_text.strip().split('\n')
    stack = []
    base_path = ""
    path_stack = []

    for line in lines:
        stripped = line.lstrip('│└├─ ')
        depth = (len(line) - len(stripped)) // 4
        clean_line = stripped.split('#')[0].strip()

        if not clean_line:
            continue

        # Adjust path stack to current depth
        if depth >= len(path_stack):
            path_stack.append(clean_line)
        else:
            path_stack = path_stack[:depth] + [clean_line]

        current_path = os.path.join(*path_stack)

        # Skip paths where a file is already in the middle of the stack
        if any("." in p for p in path_stack[:-1]):
            continue

        if not base_path:
            base_path = current_path
            os.makedirs(base_path, exist_ok=True)
            continue

        is_file = '.' in os.path.basename(clean_line) or clean_line.lower() == 'dockerfile'

        if is_file:
            dir_path = os.path.dirname(current_path)
            if dir_path:
                os.makedirs(dir_path, exist_ok=True)
            filename = os.path.basename(current_path)

            # Handle .java files
            if filename.endswith(".java"):
                class_name = filename.replace(".java", "")
                content = generate_java_code(current_path, class_name)

            # Handle known files with custom content
            else:
                content = special_files.get(filename, f"// {filename}\n")

            # Write file
            with open(current_path, 'w', encoding='utf-8') as f:
                f.write(content)

        else:
            os.makedirs(current_path, exist_ok=True)

    print(f"\n✅ Project structure created under: {base_path}\n")


# === Load structure from file ===
# === Main entry point ===
def main():
    if len(sys.argv) < 2:
        print("❌ Usage: python -m project_generator <structure-file.txt>")
        return

    structure_file = sys.argv[1]

    if not os.path.exists(structure_file):
        print(f"❌ File not found: {structure_file}")
        return

    with open(structure_file, 'r', encoding='utf-8') as file:
        structure_content = file.read()
        parse_structure(structure_content)


if __name__ == "__main__":
    main()
