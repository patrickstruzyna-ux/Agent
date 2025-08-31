#!/usr/bin/env python3
"""
Desktop Application Generator

This module provides functionality to generate desktop applications
using various frameworks like Tkinter, PyQt, Java Swing, JavaFX, WPF, and WinForms.
"""

import os
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import logging
from pathlib import Path

from .interfaces import (
    ICodeGenerator, CodeGenerationRequest, CodeGenerationResult,
    Language, ProjectType
)
from .config import ConfigurationManager

@dataclass
class DesktopFramework:
    """Represents a desktop application framework."""
    name: str
    language: str
    dependencies: List[str]
    templates: Dict[str, str]
    build_config: Dict[str, Any]

class DesktopApplicationGenerator(ICodeGenerator):
    """Generator for desktop applications using various frameworks."""
    
    def __init__(self, config_manager: Optional[ConfigurationManager] = None):
        """Initialize the desktop application generator."""
        self.config_manager = config_manager or ConfigurationManager()
        self.frameworks = self._initialize_frameworks()
        self.supported_frameworks = {name: framework for name, framework in self.frameworks.items()}
        self.logger = logging.getLogger(__name__)
    
    def _initialize_frameworks(self) -> Dict[str, DesktopFramework]:
        """Initialize supported desktop frameworks."""
        return {
            'tkinter': DesktopFramework(
                name='Tkinter',
                language='Python',
                dependencies=['tkinter'],
                templates=self._get_tkinter_templates(),
                build_config={'type': 'python', 'entry_point': 'main.py'}
            ),
            'pyqt': DesktopFramework(
                name='PyQt',
                language='Python',
                dependencies=['PyQt5>=5.15.0'],
                templates=self._get_pyqt_templates(),
                build_config={'type': 'python', 'entry_point': 'main.py'}
            ),
            'swing': DesktopFramework(
                name='Java Swing',
                language='Java',
                dependencies=['java>=8'],
                templates=self._get_swing_templates(),
                build_config={'type': 'maven', 'entry_point': 'src/main/java/Main.java'}
            ),
            'javafx': DesktopFramework(
                name='JavaFX',
                language='Java',
                dependencies=['javafx>=11'],
                templates=self._get_javafx_templates(),
                build_config={'type': 'maven', 'entry_point': 'src/main/java/Main.java'}
            ),
            'wpf': DesktopFramework(
                name='WPF',
                language='C#',
                dependencies=['.NET>=6.0'],
                templates=self._get_wpf_templates(),
                build_config={'type': 'dotnet', 'entry_point': 'Program.cs'}
            ),
            'winforms': DesktopFramework(
                name='Windows Forms',
                language='C#',
                dependencies=['.NET>=6.0'],
                templates=self._get_winforms_templates(),
                build_config={'type': 'dotnet', 'entry_point': 'Program.cs'}
            )
        }
    
    def generate_code(self, request: CodeGenerationRequest) -> CodeGenerationResult:
        """Generate desktop application code based on the request."""
        try:
            # Get context data
            context = request.context or {}
            requirements = context.get('requirements', [])
            
            # Detect framework from requirements or description
            framework_name = None
            if isinstance(requirements, list) and requirements:
                # Try to find framework in requirements list
                for req in requirements:
                    if req in self.frameworks:
                        framework_name = req
                        break
            
            if not framework_name:
                framework_name = self._detect_desktop_framework(request.prompt)
            
            if not framework_name or framework_name not in self.frameworks:
                return CodeGenerationResult(
                    success=False,
                    error_message=f"Unsupported or undetected desktop framework: {framework_name}",
                    code="",
                    files={},
                    metadata={}
                )
            
            # Generate the desktop application
            result = self.generate_desktop_app(
                project_name=context.get('project_name', 'DesktopApp'),
                description=context.get('description', request.prompt),
                framework_name=framework_name,
                output_dir=context.get('output_directory', './output'),
                features=context.get('features', [])
            )
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error generating desktop application: {str(e)}")
            return CodeGenerationResult(
                success=False,
                error_message=f"Error generating desktop application: {str(e)}",
                code="",
                files={},
                metadata={}
            )
    
    def supports_project_type(self, project_type: ProjectType) -> bool:
        """Check if this generator supports the given project type."""
        return project_type == ProjectType.DESKTOP_APP
    
    def supports_language(self, language: Language) -> bool:
        """Check if this generator supports the given language."""
        supported_languages = {Language.PYTHON, Language.JAVA, Language.CSHARP}
        return language in supported_languages
    
    def _detect_desktop_framework(self, description: str) -> Optional[str]:
        """Detect desktop framework from description."""
        description_lower = description.lower()
        
        framework_keywords = {
            'tkinter': ['tkinter', 'tk'],
            'pyqt': ['pyqt', 'qt'],
            'swing': ['swing', 'java swing'],
            'javafx': ['javafx', 'java fx'],
            'wpf': ['wpf', 'windows presentation foundation'],
            'winforms': ['winforms', 'windows forms', 'win forms']
        }
        
        for framework, keywords in framework_keywords.items():
            if any(keyword in description_lower for keyword in keywords):
                return framework
        
        # Default based on common patterns
        if 'python' in description_lower:
            return 'tkinter'
        elif 'java' in description_lower:
            return 'swing'
        elif 'c#' in description_lower or 'csharp' in description_lower or 'windows' in description_lower:
            return 'wpf'
        
        return 'tkinter'  # Default fallback
    
    def _extract_project_name(self, project_name: str) -> str:
        """Extract and clean project name."""
        # Remove special characters and spaces
        clean_name = ''.join(c for c in project_name if c.isalnum())
        return clean_name or 'DesktopApp'
    
    def generate_desktop_app(self, project_name: str, description: str, 
                           framework_name: str, output_dir: str, 
                           features: List[str] = None) -> CodeGenerationResult:
        """Generate a desktop application with the specified framework."""
        try:
            framework = self.frameworks.get(framework_name.lower())
            if not framework:
                return CodeGenerationResult(
                    success=False,
                    message=f"Framework '{framework_name}' not supported",
                    files={},
                    metadata={}
                )
            
            clean_project_name = self._extract_project_name(project_name)
            features = features or []
            
            # Generate files from templates
            generated_files = {}
            
            for file_name, template in framework.templates.items():
                content = template.replace('{{PROJECT_NAME}}', clean_project_name)
                content = content.replace('{{DESCRIPTION}}', description)
                content = content.replace('{{FRAMEWORK}}', framework.name)
                
                # Handle project-specific file naming
                if framework_name in ['wpf', 'winforms'] and file_name.endswith('.csproj'):
                    file_name = f"{clean_project_name}.csproj"
                
                file_path = os.path.join(output_dir, file_name)
                generated_files[file_path] = content
            
            return CodeGenerationResult(
                success=True,
                code=f"Successfully generated {framework.name} desktop application",
                files=generated_files,
                metadata={
                    'framework': framework.name,
                    'language': framework.language,
                    'project_name': clean_project_name,
                    'features': features,
                    'build_config': framework.build_config
                }
            )
            
        except Exception as e:
            return CodeGenerationResult(
                success=False,
                error_message=f"Error generating desktop application: {str(e)}",
                code="",
                files={},
                metadata={}
            )
    
    def get_framework_info(self, framework_name: str) -> Dict[str, Any]:
        """Get information about a specific framework."""
        framework = self.frameworks.get(framework_name.lower())
        if not framework:
            return {}
        
        return {
            'name': framework.name,
            'language': framework.language,
            'dependencies': framework.dependencies,
            'build_config': framework.build_config,
            'templates': list(framework.templates.keys())
        }
    
    def list_supported_frameworks(self) -> List[str]:
        """List all supported desktop frameworks."""
        return list(self.frameworks.keys())
    
    def get_project_structure(self, framework_name: str) -> Dict[str, Any]:
        """Get the project structure for a specific framework."""
        framework = self.frameworks.get(framework_name.lower())
        if not framework:
            return {}
        
        structure = {
            "name": framework.name,
            "language": framework.language,
            "files": list(framework.templates.keys()),
            "dependencies": framework.dependencies,
            "build_config": framework.build_config
        }
        
        return structure
    
    def _get_tkinter_templates(self) -> Dict[str, str]:
        """Get Tkinter application templates."""
        return {
            'main.py': '''#!/usr/bin/env python3
"""
{{PROJECT_NAME}} - {{DESCRIPTION}}
Built with {{FRAMEWORK}}
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os

class {{PROJECT_NAME}}App:
    def __init__(self, root):
        self.root = root
        self.root.title("{{PROJECT_NAME}}")
        self.root.geometry("800x600")
        
        self.create_widgets()
        self.create_menu()
    
    def create_widgets(self):
        """Create the main widgets."""
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="{{PROJECT_NAME}}", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Input section
        ttk.Label(main_frame, text="Input:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.input_entry = ttk.Entry(main_frame, width=50)
        self.input_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5)
        self.input_entry.bind("<Return>", lambda e: self.process_input())
        
        # Text area
        ttk.Label(main_frame, text="Output:").grid(row=2, column=0, sticky=(tk.W, tk.N), pady=5)
        
        text_frame = ttk.Frame(main_frame)
        text_frame.grid(row=2, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        self.text_area = tk.Text(text_frame, wrap=tk.WORD, width=60, height=20)
        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.text_area.yview)
        self.text_area.configure(yscrollcommand=scrollbar.set)
        
        self.text_area.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Process", command=self.process_input).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear", command=self.clear_text).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Exit", command=self.root.quit).pack(side=tk.LEFT, padx=5)
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        text_frame.columnconfigure(0, weight=1)
        text_frame.rowconfigure(0, weight=1)
    
    def create_menu(self):
        """Create the menu bar."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="New", command=self.new_file, accelerator="Ctrl+N")
        file_menu.add_command(label="Open", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Save", command=self.save_file, accelerator="Ctrl+S")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit, accelerator="Ctrl+Q")
        
        # Bind keyboard shortcuts
        self.root.bind("<Control-n>", lambda e: self.new_file())
        self.root.bind("<Control-o>", lambda e: self.open_file())
        self.root.bind("<Control-s>", lambda e: self.save_file())
        self.root.bind("<Control-q>", lambda e: self.root.quit())
    
    def process_input(self):
        """Process the input text."""
        text = self.input_entry.get().strip()
        if text:
            self.text_area.insert(tk.END, f"Processed: {text}\n")
            self.input_entry.delete(0, tk.END)
            self.text_area.see(tk.END)
    
    def clear_text(self):
        """Clear the text area."""
        self.text_area.delete(1.0, tk.END)
    
    def new_file(self):
        """Create a new file."""
        self.text_area.delete(1.0, tk.END)
        messagebox.showinfo("New File", "New file created")
    
    def open_file(self):
        """Open a file."""
        file_path = filedialog.askopenfilename(
            title="Open File",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    content = file.read()
                    self.text_area.delete(1.0, tk.END)
                    self.text_area.insert(1.0, content)
                messagebox.showinfo("File Opened", f"Opened: {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not open file: {str(e)}")
    
    def save_file(self):
        """Save the current content to a file."""
        file_path = filedialog.asksaveasfilename(
            title="Save File",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if file_path:
            try:
                content = self.text_area.get(1.0, tk.END)
                with open(file_path, 'w', encoding='utf-8') as file:
                    file.write(content)
                messagebox.showinfo("File Saved", f"Saved: {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Could not save file: {str(e)}")

def main():
    """Main function to run the application."""
    root = tk.Tk()
    app = {{PROJECT_NAME}}App(root)
    root.mainloop()

if __name__ == "__main__":
    main()
''',
            'requirements.txt': '''# No external dependencies required for Tkinter
# Tkinter is included with Python standard library
''',
            'README.md': '''
# {{PROJECT_NAME}}

{{DESCRIPTION}}

This is a desktop application built with Tkinter.

## Requirements

- Python 3.6 or higher
- Tkinter (included with Python)

## Running the Application

```bash
python main.py
```

## Features

- Simple and intuitive GUI
- File operations (New, Open, Save)
- Text processing capabilities
- Cross-platform compatibility
- Keyboard shortcuts

## Usage

1. Launch the application
2. Enter text in the input field
3. Press Enter or click "Process" to add it to the text area
4. Use the File menu to open/save files
5. Use keyboard shortcuts for quick actions

## Keyboard Shortcuts

- Ctrl+N: New file
- Ctrl+O: Open file
- Ctrl+S: Save file
- Ctrl+Q: Exit application

## License

This project is open source and available under the MIT License.
'''
        }
    
    def _get_pyqt_templates(self) -> Dict[str, str]:
        """Get PyQt application templates."""
        return {
            'main.py': '''#!/usr/bin/env python3
"""
{{PROJECT_NAME}} - {{DESCRIPTION}}
Built with {{FRAMEWORK}}
"""

import sys
from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

class {{PROJECT_NAME}}MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("{{PROJECT_NAME}}")
        self.setGeometry(100, 100, 800, 600)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        
        # Title
        title = QLabel("{{PROJECT_NAME}}")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Input
        input_layout = QHBoxLayout()
        input_layout.addWidget(QLabel("Input:"))
        self.input_line = QLineEdit()
        self.input_line.returnPressed.connect(self.process_input)
        input_layout.addWidget(self.input_line)
        layout.addLayout(input_layout)
        
        # Text area
        self.text_area = QTextEdit()
        layout.addWidget(self.text_area)
        
        # Buttons
        button_layout = QHBoxLayout()
        process_btn = QPushButton("Process")
        process_btn.clicked.connect(self.process_input)
        clear_btn = QPushButton("Clear")
        clear_btn.clicked.connect(self.clear_text)
        
        button_layout.addWidget(process_btn)
        button_layout.addWidget(clear_btn)
        layout.addLayout(button_layout)
        
        self.create_menu_bar()
        self.statusBar().showMessage("Ready")
    
    def create_menu_bar(self):
        menubar = self.menuBar()
        file_menu = menubar.addMenu('File')
        
        new_action = QAction('New', self)
        new_action.setShortcut('Ctrl+N')
        new_action.triggered.connect(self.new_file)
        file_menu.addAction(new_action)
        
        open_action = QAction('Open', self)
        open_action.setShortcut('Ctrl+O')
        open_action.triggered.connect(self.open_file)
        file_menu.addAction(open_action)
        
        save_action = QAction('Save', self)
        save_action.setShortcut('Ctrl+S')
        save_action.triggered.connect(self.save_file)
        file_menu.addAction(save_action)
        
        file_menu.addSeparator()
        exit_action = QAction('Exit', self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
    
    def process_input(self):
        text = self.input_line.text().strip()
        if text:
            self.text_area.append(f"Processed: {text}")
            self.input_line.clear()
    
    def clear_text(self):
        self.text_area.clear()
    
    def new_file(self):
        self.text_area.clear()
    
    def open_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Open File", "", "Text Files (*.txt)")
        if file_path:
            with open(file_path, 'r') as file:
                self.text_area.setPlainText(file.read())
    
    def save_file(self):
        file_path, _ = QFileDialog.getSaveFileName(self, "Save File", "", "Text Files (*.txt)")
        if file_path:
            with open(file_path, 'w') as file:
                file.write(self.text_area.toPlainText())

def main():
    app = QApplication(sys.argv)
    window = {{PROJECT_NAME}}MainWindow()
    window.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()
''',
            'requirements.txt': '''PyQt5>=5.15.0
''',
            'README.md': '''
# {{PROJECT_NAME}}

{{DESCRIPTION}}

Built with PyQt5.

## Requirements

- Python 3.7+
- PyQt5

## Installation

```bash
pip install -r requirements.txt
```

## Running

```bash
python main.py
```
'''
        }
    
    def _get_swing_templates(self) -> Dict[str, str]:
        """Get Java Swing application templates."""
        return {
            'src/main/java/Main.java': '''import javax.swing.*;
import java.awt.*;
import java.awt.event.*;

public class Main extends JFrame {
    private JTextField inputField;
    private JTextArea textArea;
    
    public Main() {
        setTitle("{{PROJECT_NAME}}");
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setSize(800, 600);
        setLocationRelativeTo(null);
        
        initComponents();
    }
    
    private void initComponents() {
        setLayout(new BorderLayout());
        
        // Title
        JLabel title = new JLabel("{{PROJECT_NAME}}", JLabel.CENTER);
        title.setFont(new Font("Arial", Font.BOLD, 16));
        add(title, BorderLayout.NORTH);
        
        // Center panel
        JPanel centerPanel = new JPanel(new BorderLayout());
        
        // Input panel
        JPanel inputPanel = new JPanel(new FlowLayout());
        inputPanel.add(new JLabel("Input:"));
        inputField = new JTextField(30);
        inputField.addActionListener(e -> processInput());
        inputPanel.add(inputField);
        centerPanel.add(inputPanel, BorderLayout.NORTH);
        
        // Text area
        textArea = new JTextArea();
        textArea.setEditable(false);
        JScrollPane scrollPane = new JScrollPane(textArea);
        centerPanel.add(scrollPane, BorderLayout.CENTER);
        
        add(centerPanel, BorderLayout.CENTER);
        
        // Button panel
        JPanel buttonPanel = new JPanel(new FlowLayout());
        JButton processBtn = new JButton("Process");
        processBtn.addActionListener(e -> processInput());
        JButton clearBtn = new JButton("Clear");
        clearBtn.addActionListener(e -> textArea.setText(""));
        
        buttonPanel.add(processBtn);
        buttonPanel.add(clearBtn);
        add(buttonPanel, BorderLayout.SOUTH);
    }
    
    private void processInput() {
        String text = inputField.getText().trim();
        if (!text.isEmpty()) {
            textArea.append("Processed: " + text + "\n");
            inputField.setText("");
        }
    }
    
    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            new Main().setVisible(true);
        });
    }
}
''',
            'pom.xml': '''<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 
         http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>
    
    <groupId>com.example</groupId>
    <artifactId>{{PROJECT_NAME}}</artifactId>
    <version>1.0.0</version>
    <packaging>jar</packaging>
    
    <properties>
        <maven.compiler.source>11</maven.compiler.source>
        <maven.compiler.target>11</maven.compiler.target>
        <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
    </properties>
    
    <build>
        <plugins>
            <plugin>
                <groupId>org.apache.maven.plugins</groupId>
                <artifactId>maven-compiler-plugin</artifactId>
                <version>3.8.1</version>
            </plugin>
        </plugins>
    </build>
</project>
''',
            'README.md': '''
# {{PROJECT_NAME}}

{{DESCRIPTION}}

Built with Java Swing.

## Requirements

- Java 11+
- Maven

## Building

```bash
mvn compile
```

## Running

```bash
mvn exec:java -Dexec.mainClass="Main"
```
'''
        }
    
    def _get_javafx_templates(self) -> Dict[str, str]:
        """Get JavaFX application templates."""
        return {
            'src/main/java/Main.java': '''import javafx.application.Application;
import javafx.geometry.Insets;
import javafx.scene.Scene;
import javafx.scene.control.*;
import javafx.scene.layout.*;
import javafx.stage.Stage;

public class Main extends Application {
    private TextField inputField;
    private TextArea textArea;
    
    @Override
    public void start(Stage primaryStage) {
        primaryStage.setTitle("{{PROJECT_NAME}}");
        
        VBox root = new VBox(10);
        root.setPadding(new Insets(10));
        
        // Title
        Label title = new Label("{{PROJECT_NAME}}");
        title.setStyle("-fx-font-size: 16px; -fx-font-weight: bold;");
        
        // Input
        HBox inputBox = new HBox(5);
        inputBox.getChildren().addAll(new Label("Input:"), inputField = new TextField());
        inputField.setOnAction(e -> processInput());
        
        // Text area
        textArea = new TextArea();
        textArea.setEditable(false);
        
        // Buttons
        HBox buttonBox = new HBox(5);
        Button processBtn = new Button("Process");
        processBtn.setOnAction(e -> processInput());
        Button clearBtn = new Button("Clear");
        clearBtn.setOnAction(e -> textArea.clear());
        buttonBox.getChildren().addAll(processBtn, clearBtn);
        
        root.getChildren().addAll(title, inputBox, textArea, buttonBox);
        
        Scene scene = new Scene(root, 800, 600);
        primaryStage.setScene(scene);
        primaryStage.show();
    }
    
    private void processInput() {
        String text = inputField.getText().trim();
        if (!text.isEmpty()) {
            textArea.appendText("Processed: " + text + "\n");
            inputField.clear();
        }
    }
    
    public static void main(String[] args) {
        launch(args);
    }
}
''',
            'pom.xml': '''<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 
         http://maven.apache.org/xsd/maven-4.0.0.xsd">
    <modelVersion>4.0.0</modelVersion>
    
    <groupId>com.example</groupId>
    <artifactId>{{PROJECT_NAME}}</artifactId>
    <version>1.0.0</version>
    
    <properties>
        <maven.compiler.source>11</maven.compiler.source>
        <maven.compiler.target>11</maven.compiler.target>
        <javafx.version>17.0.2</javafx.version>
    </properties>
    
    <dependencies>
        <dependency>
            <groupId>org.openjfx</groupId>
            <artifactId>javafx-controls</artifactId>
            <version>${javafx.version}</version>
        </dependency>
    </dependencies>
    
    <build>
        <plugins>
            <plugin>
                <groupId>org.apache.maven.plugins</groupId>
                <artifactId>maven-compiler-plugin</artifactId>
                <version>3.8.1</version>
            </plugin>
            <plugin>
                <groupId>org.openjfx</groupId>
                <artifactId>javafx-maven-plugin</artifactId>
                <version>0.0.8</version>
                <configuration>
                    <mainClass>Main</mainClass>
                </configuration>
            </plugin>
        </plugins>
    </build>
</project>
''',
            'README.md': '''
# {{PROJECT_NAME}}

{{DESCRIPTION}}

Built with JavaFX.

## Requirements

- Java 11+
- Maven

## Running

```bash
mvn javafx:run
```
'''
        }
    
    def _get_wpf_templates(self) -> Dict[str, str]:
        """Get WPF application templates."""
        return {
            '{{PROJECT_NAME}}.csproj': '''<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>WinExe</OutputType>
    <TargetFramework>net6.0-windows</TargetFramework>
    <UseWPF>true</UseWPF>
  </PropertyGroup>
</Project>
''',
            'App.xaml': '''<Application x:Class="{{PROJECT_NAME}}.App"
             xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
             xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
             StartupUri="MainWindow.xaml">
    <Application.Resources>
    </Application.Resources>
</Application>
''',
            'App.xaml.cs': '''using System.Windows;

namespace {{PROJECT_NAME}}
{
    public partial class App : Application
    {
    }
}
''',
            'MainWindow.xaml': '''<Window x:Class="{{PROJECT_NAME}}.MainWindow"
        xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
        xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml"
        Title="{{PROJECT_NAME}}" Height="600" Width="800">
    <Grid Margin="10">
        <Grid.RowDefinitions>
            <RowDefinition Height="Auto"/>
            <RowDefinition Height="Auto"/>
            <RowDefinition Height="*"/>
            <RowDefinition Height="Auto"/>
        </Grid.RowDefinitions>
        
        <TextBlock Grid.Row="0" Text="{{PROJECT_NAME}}" FontSize="16" FontWeight="Bold" 
                   HorizontalAlignment="Center" Margin="0,0,0,20"/>
        
        <StackPanel Grid.Row="1" Orientation="Horizontal" Margin="0,0,0,10">
            <TextBlock Text="Input:" VerticalAlignment="Center" Margin="0,0,10,0"/>
            <TextBox x:Name="InputTextBox" Width="300" KeyDown="InputTextBox_KeyDown"/>
        </StackPanel>
        
        <TextBox Grid.Row="2" x:Name="OutputTextBox" IsReadOnly="True" 
                 TextWrapping="Wrap" VerticalScrollBarVisibility="Auto"/>
        
        <StackPanel Grid.Row="3" Orientation="Horizontal" HorizontalAlignment="Center" Margin="0,10,0,0">
            <Button Content="Process" Click="ProcessButton_Click" Margin="0,0,10,0" Padding="10,5"/>
            <Button Content="Clear" Click="ClearButton_Click" Padding="10,5"/>
        </StackPanel>
    </Grid>
</Window>
''',
            'MainWindow.xaml.cs': '''using System.Windows;
using System.Windows.Input;

namespace {{PROJECT_NAME}}
{
    public partial class MainWindow : Window
    {
        public MainWindow()
        {
            InitializeComponent();
        }
        
        private void ProcessButton_Click(object sender, RoutedEventArgs e)
        {
            ProcessInput();
        }
        
        private void ClearButton_Click(object sender, RoutedEventArgs e)
        {
            OutputTextBox.Clear();
        }
        
        private void InputTextBox_KeyDown(object sender, KeyEventArgs e)
        {
            if (e.Key == Key.Enter)
            {
                ProcessInput();
            }
        }
        
        private void ProcessInput()
        {
            string input = InputTextBox.Text.Trim();
            if (!string.IsNullOrEmpty(input))
            {
                OutputTextBox.AppendText($"Processed: {input}\n");
                InputTextBox.Clear();
                OutputTextBox.ScrollToEnd();
            }
        }
    }
}
''',
            'README.md': '''
# {{PROJECT_NAME}}

{{DESCRIPTION}}

Built with WPF.

## Requirements

- .NET 6.0+
- Windows

## Running

```bash
dotnet run
```
'''
        }
    
    def _get_winforms_templates(self) -> Dict[str, str]:
        """Get Windows Forms application templates."""
        return {
            '{{PROJECT_NAME}}.csproj': '''<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <OutputType>WinExe</OutputType>
    <TargetFramework>net6.0-windows</TargetFramework>
    <UseWindowsForms>true</UseWindowsForms>
  </PropertyGroup>
</Project>
''',
            'Program.cs': '''using System;
using System.Windows.Forms;

namespace {{PROJECT_NAME}}
{
    static class Program
    {
        [STAThread]
        static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new MainForm());
        }
    }
}
''',
            'MainForm.cs': '''using System;
using System.Drawing;
using System.Windows.Forms;

namespace {{PROJECT_NAME}}
{
    public partial class MainForm : Form
    {
        private TextBox inputTextBox;
        private TextBox outputTextBox;
        private Button processButton;
        private Button clearButton;
        
        public MainForm()
        {
            InitializeComponent();
        }
        
        private void InitializeComponent()
        {
            this.Text = "{{PROJECT_NAME}}";
            this.Size = new Size(800, 600);
            this.StartPosition = FormStartPosition.CenterScreen;
            
            // Title
            Label titleLabel = new Label()
            {
                Text = "{{PROJECT_NAME}}",
                Font = new Font("Arial", 16, FontStyle.Bold),
                Location = new Point(20, 20),
                Size = new Size(760, 30),
                TextAlign = ContentAlignment.MiddleCenter
            };
            
            // Input
            Label inputLabel = new Label()
            {
                Text = "Input:",
                Location = new Point(20, 70),
                Size = new Size(50, 23)
            };
            
            inputTextBox = new TextBox()
            {
                Location = new Point(80, 70),
                Size = new Size(680, 23)
            };
            inputTextBox.KeyDown += InputTextBox_KeyDown;
            
            // Output
            outputTextBox = new TextBox()
            {
                Location = new Point(20, 110),
                Size = new Size(740, 400),
                Multiline = true,
                ReadOnly = true,
                ScrollBars = ScrollBars.Vertical
            };
            
            // Buttons
            processButton = new Button()
            {
                Text = "Process",
                Location = new Point(300, 530),
                Size = new Size(80, 30)
            };
            processButton.Click += ProcessButton_Click;
            
            clearButton = new Button()
            {
                Text = "Clear",
                Location = new Point(400, 530),
                Size = new Size(80, 30)
            };
            clearButton.Click += ClearButton_Click;
            
            // Add controls
            this.Controls.AddRange(new Control[] {
                titleLabel, inputLabel, inputTextBox, outputTextBox, processButton, clearButton
            });
        }
        
        private void ProcessButton_Click(object sender, EventArgs e)
        {
            ProcessInput();
        }
        
        private void ClearButton_Click(object sender, EventArgs e)
        {
            outputTextBox.Clear();
        }
        
        private void InputTextBox_KeyDown(object sender, KeyEventArgs e)
        {
            if (e.KeyCode == Keys.Enter)
            {
                ProcessInput();
            }
        }
        
        private void ProcessInput()
        {
            string input = inputTextBox.Text.Trim();
            if (!string.IsNullOrEmpty(input))
            {
                outputTextBox.AppendText($"Processed: {input}\r\n");
                inputTextBox.Clear();
            }
        }
    }
}
''',
            'README.md': '''
# {{PROJECT_NAME}}

{{DESCRIPTION}}

Built with Windows Forms.

## Requirements

- .NET 6.0+
- Windows

## Running

```bash
dotnet run
```
'''
        }


# Example usage:
if __name__ == "__main__":
    generator = DesktopApplicationGenerator()
    
    # Example: Generate a Tkinter application
    request = CodeGenerationRequest(
        project_name="MyDesktopApp",
        description="A simple desktop application",
        project_type=ProjectType.DESKTOP_APP,
        language=Language.PYTHON,
        output_directory="./output",
        requirements={
            "framework": "tkinter",
            "features": ["file_operations", "text_processing"]
        }
    )
    
    result = generator.generate_code(request)
    print(f"Generated {len(result.files)} files for Tkinter application")