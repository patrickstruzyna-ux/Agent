import unittest
import sys
import os

# Add the src directory to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'src')))

from codegenerator import generate_code

class TestCodeGenerator(unittest.TestCase):

    def test_generate_hello_world(self):
        self.assertEqual(generate_code("hello world"), 'print("Hello, World!")')

    def test_generate_web_app(self):
        html_code = """<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n    <meta charset=\"UTF-8\">\n    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">\n    <title>Web App</title>\n    <link rel=\"stylesheet\" href=\"style.css\">\n</head>\n<body>\n    <h1>Hello, Web App!</h1>\n    <script src=\"script.js\"></script>\n</body>\n</html>"""
        css_code = """body {\n    font-family: Arial, sans-serif;\n    background-color: #f0f0f0;\n    color: #333;\n}\n"""
        js_code = """console.log(\"Hello from JavaScript!");\n"""
        expected_output = f"<!-- index.html -->\n{html_code}// style.css\n{css_code}// script.js\n{js_code}"
        self.assertEqual(generate_code("web app"), expected_output)

    def test_generate_desktop_app_python(self):
        expected_output = """# main.py\nimport tkinter as tk\nfrom tkinter import ttk\n\nclass Application(tk.Tk):\n    def __init__(self):\n        super().__init__()\n        self.title("Python Desktop App")\n        self.geometry("400x300")\n\n        label = ttk.Label(self, text="Hello from your Python Desktop App!")\n        label.pack(pady=20)\n\nif __name__ == "__main__":\n    app = Application()\n    app.mainloop()\n"""
        self.assertEqual(generate_code("desktop app python"), expected_output)

    def test_generate_desktop_app_java(self):
        expected_output = """// Main.java\npublic class Main {\n    public static void main(String[] args) {\n        System.out.println(\"Hello from your Java Desktop App!\");\n    }\n}\n"""
        self.assertEqual(generate_code("desktop app java"), expected_output)

    def test_generate_desktop_app_csharp(self):
        expected_output = """// Program.cs\nusing System;\n\nnamespace DesktopApp\n{\n    class Program\n    {\n        static void Main(string[] args)\n        {\n            Console.WriteLine(\"Hello from your C# Desktop App!\");\n        }\n    }\n}\n"""
        self.assertEqual(generate_code("desktop app c#"), expected_output)

    def test_generate_mobile_app_react_native(self):
        expected_output = """// App.js\nimport React from 'react';\nimport { StyleSheet, Text, View } from 'react-native';\n\nexport default function App() {\n  return (\n    <View style={styles.container}>\n      <Text>Hello from your React Native App!</Text>\n    </View>\n  );\n}\n\nconst styles = StyleSheet.create({\n  container: {\n    flex: 1,\n    backgroundColor: '#fff',\n    alignItems: 'center',\n    justifyContent: 'center',\n  },\n});\n"""
        self.assertEqual(generate_code("mobile app react native"), expected_output)

    def test_local_processing_message(self):
        expected_output = "// Code generated for: test local processing\n// All code generation is performed locally."
        self.assertEqual(generate_code("test local processing"), expected_output)

if __name__ == "__main__":
    unittest.main()