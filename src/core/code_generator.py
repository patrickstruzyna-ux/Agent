"""Enhanced Code Generation Engine for the Agent system."""

import os
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import re
import logging
from pathlib import Path

from .interfaces import ICodeGenerator, CodeGenerationRequest, CodeGenerationResult, Language, ProjectType
from .config import ConfigurationManager
from .web_generator import WebApplicationGenerator
from .mobile_generator import MobileApplicationGenerator
from .game_generator import GameApplicationGenerator
from .code_review import CodeReviewAnalyzer, CodeReviewReport

# Create alias for backward compatibility
Config = ConfigurationManager


@dataclass
class CodeTemplate:
    """Template for code generation."""
    name: str
    language: Language
    project_type: ProjectType
    files: Dict[str, str]  # filename -> template content
    dependencies: List[str]
    metadata: Dict[str, Any]


class TemplateEngine:
    """Template engine for code generation."""
    
    def __init__(self):
        self.templates: Dict[str, CodeTemplate] = {}
        self._load_builtin_templates()
    
    def _load_builtin_templates(self):
        """Load built-in code templates."""
        # Python templates
        self.templates["python_hello_world"] = CodeTemplate(
            name="Python Hello World",
            language=Language.PYTHON,
            project_type=ProjectType.PYTHON_APP,
            files={
                "main.py": 'print("Hello, World!")\n'
            },
            dependencies=[],
            metadata={"description": "Simple Python hello world script"}
        )
        
        self.templates["python_function"] = CodeTemplate(
            name="Python Function",
            language=Language.PYTHON,
            project_type=ProjectType.PYTHON_APP,
            files={
                "functions.py": '''def add(a, b):
    """Add two numbers together."""
    return a + b


def multiply(a, b):
    """Multiply two numbers."""
    return a * b


def main():
    """Example usage."""
    result = add(5, 3)
    print(f"5 + 3 = {result}")
    
    result = multiply(4, 6)
    print(f"4 * 6 = {result}")


if __name__ == "__main__":
    main()
'''
            },
            dependencies=[],
            metadata={"description": "Python function template"}
        )
        
        self.templates["python_web_app"] = CodeTemplate(
            name="Python Web App",
            language=Language.PYTHON,
            project_type=ProjectType.WEB_APP,
            files={
                "app.py": '''from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/hello")
def api_hello():
    return {"message": "Hello from API!"}

if __name__ == "__main__":
    app.run(debug=True)
''',
                "templates/index.html": '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Python Web App</title>
    <link rel="stylesheet" href="{{ url_for('static', filename='style.css') }}">
</head>
<body>
    <div class="container">
        <h1>Welcome to Python Web App</h1>
        <p>This is a Flask-based web application.</p>
        <button onclick="fetchMessage()">Get Message</button>
        <div id="message"></div>
    </div>
    <script src="{{ url_for('static', filename='script.js') }}"></script>
</body>
</html>
''',
                "static/style.css": '''body {
    font-family: Arial, sans-serif;
    margin: 0;
    padding: 20px;
    background-color: #f5f5f5;
}

.container {
    max-width: 800px;
    margin: 0 auto;
    background: white;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

h1 {
    color: #333;
    text-align: center;
}

button {
    background-color: #007bff;
    color: white;
    border: none;
    padding: 10px 20px;
    border-radius: 4px;
    cursor: pointer;
}

button:hover {
    background-color: #0056b3;
}

#message {
    margin-top: 20px;
    padding: 10px;
    background-color: #e9ecef;
    border-radius: 4px;
}
''',
                "static/script.js": '''async function fetchMessage() {
    try {
        const response = await fetch('/api/hello');
        const data = await response.json();
        document.getElementById('message').textContent = data.message;
    } catch (error) {
        console.error('Error:', error);
        document.getElementById('message').textContent = 'Error fetching message';
    }
}
''',
                "requirements.txt": "Flask==2.3.3\n"
            },
            dependencies=["Flask"],
            metadata={"description": "Flask web application template"}
        )
        
        # Desktop App templates
        self.templates["python_desktop_app"] = CodeTemplate(
            name="Python Desktop App",
            language=Language.PYTHON,
            project_type=ProjectType.DESKTOP_APP,
            files={
                "main.py": '''import tkinter as tk
from tkinter import ttk, messagebox

class Application(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Python Desktop App")
        self.geometry("600x400")
        self.setup_ui()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="Desktop Application", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Input section
        ttk.Label(main_frame, text="Enter text:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.text_entry = ttk.Entry(main_frame, width=40)
        self.text_entry.grid(row=1, column=1, pady=5, padx=(10, 0))
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Process", command=self.process_text).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear", command=self.clear_text).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Exit", command=self.quit).pack(side=tk.LEFT, padx=5)
        
        # Output area
        ttk.Label(main_frame, text="Output:").grid(row=3, column=0, sticky=(tk.W, tk.N), pady=(10, 5))
        self.output_text = tk.Text(main_frame, height=10, width=60)
        self.output_text.grid(row=3, column=1, pady=(10, 0), padx=(10, 0))
        
        # Scrollbar for output
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.output_text.yview)
        scrollbar.grid(row=3, column=2, sticky=(tk.N, tk.S), pady=(10, 0))
        self.output_text.configure(yscrollcommand=scrollbar.set)
    
    def process_text(self):
        text = self.text_entry.get()
        if text:
            self.output_text.insert(tk.END, f"Processed: {text}\n")
            self.text_entry.delete(0, tk.END)
        else:
            messagebox.showwarning("Warning", "Please enter some text")
    
    def clear_text(self):
        self.output_text.delete(1.0, tk.END)

if __name__ == "__main__":
    app = Application()
    app.mainloop()
''',
                "requirements.txt": "# No external dependencies required for basic tkinter app\n"
            },
            dependencies=[],
            metadata={"description": "Python desktop application using tkinter"}
        )
        
        self.templates["java_desktop_app"] = CodeTemplate(
            name="Java Desktop App",
            language=Language.JAVA,
            project_type=ProjectType.DESKTOP_APP,
            files={
                "Main.java": '''import javax.swing.*;
import java.awt.*;
import java.awt.event.ActionEvent;
import java.awt.event.ActionListener;

public class Main extends JFrame {
    private JTextField textField;
    private JTextArea outputArea;
    
    public Main() {
        setTitle("Java Desktop Application");
        setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE);
        setSize(600, 400);
        setLocationRelativeTo(null);
        
        setupUI();
    }
    
    private void setupUI() {
        setLayout(new BorderLayout());
        
        // Top panel
        JPanel topPanel = new JPanel(new FlowLayout());
        topPanel.add(new JLabel("Enter text:"));
        textField = new JTextField(20);
        topPanel.add(textField);
        
        JButton processButton = new JButton("Process");
        processButton.addActionListener(new ProcessButtonListener());
        topPanel.add(processButton);
        
        JButton clearButton = new JButton("Clear");
        clearButton.addActionListener(e -> outputArea.setText(""));
        topPanel.add(clearButton);
        
        add(topPanel, BorderLayout.NORTH);
        
        // Center panel
        outputArea = new JTextArea();
        outputArea.setEditable(false);
        JScrollPane scrollPane = new JScrollPane(outputArea);
        add(scrollPane, BorderLayout.CENTER);
    }
    
    private class ProcessButtonListener implements ActionListener {
        @Override
        public void actionPerformed(ActionEvent e) {
            String text = textField.getText();
            if (!text.isEmpty()) {
                outputArea.append("Processed: " + text + "\n");
                textField.setText("");
            } else {
                JOptionPane.showMessageDialog(Main.this, "Please enter some text");
            }
        }
    }
    
    public static void main(String[] args) {
        SwingUtilities.invokeLater(() -> {
            new Main().setVisible(true);
        });
    }
}
'''
            },
            dependencies=[],
            metadata={"description": "Java desktop application using Swing"}
        )
        
        # Mobile App templates
        self.templates["react_native_app"] = CodeTemplate(
            name="React Native Mobile App",
            language=Language.JAVASCRIPT,
            project_type=ProjectType.MOBILE_APP,
            files={
                "App.js": '''import React, { useState } from 'react';
import {
  StyleSheet,
  Text,
  View,
  TextInput,
  TouchableOpacity,
  FlatList,
  Alert,
} from 'react-native';

const App = () => {
  const [task, setTask] = useState('');
  const [tasks, setTasks] = useState([]);
  
  const addTask = () => {
    if (task.trim()) {
      setTasks([...tasks, { id: Date.now().toString(), text: task, completed: false }]);
      setTask('');
    } else {
      Alert.alert('Error', 'Please enter a task');
    }
  };
  
  const toggleTask = (id) => {
    setTasks(tasks.map(t => 
      t.id === id ? { ...t, completed: !t.completed } : t
    ));
  };
  
  const deleteTask = (id) => {
    setTasks(tasks.filter(t => t.id !== id));
  };
  
  const renderTask = ({ item }) => (
    <View style={styles.taskItem}>
      <TouchableOpacity 
        style={[styles.taskText, item.completed && styles.completedTask]}
        onPress={() => toggleTask(item.id)}
      >
        <Text style={[styles.taskTextContent, item.completed && styles.completedText]}>
          {item.text}
        </Text>
      </TouchableOpacity>
      <TouchableOpacity 
        style={styles.deleteButton}
        onPress={() => deleteTask(item.id)}
      >
        <Text style={styles.deleteButtonText}>Delete</Text>
      </TouchableOpacity>
    </View>
  );
  
  return (
    <View style={styles.container}>
      <Text style={styles.title}>Task Manager</Text>
      
      <View style={styles.inputContainer}>
        <TextInput
          style={styles.input}
          placeholder="Enter a task..."
          value={task}
          onChangeText={setTask}
          onSubmitEditing={addTask}
        />
        <TouchableOpacity style={styles.addButton} onPress={addTask}>
          <Text style={styles.addButtonText}>Add</Text>
        </TouchableOpacity>
      </View>
      
      <FlatList
        data={tasks}
        renderItem={renderTask}
        keyExtractor={item => item.id}
        style={styles.taskList}
      />
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
    paddingTop: 50,
    paddingHorizontal: 20,
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    textAlign: 'center',
    marginBottom: 30,
    color: '#333',
  },
  inputContainer: {
    flexDirection: 'row',
    marginBottom: 20,
  },
  input: {
    flex: 1,
    borderWidth: 1,
    borderColor: '#ddd',
    padding: 10,
    borderRadius: 5,
    backgroundColor: 'white',
  },
  addButton: {
    backgroundColor: '#007bff',
    padding: 10,
    borderRadius: 5,
    marginLeft: 10,
    justifyContent: 'center',
  },
  addButtonText: {
    color: 'white',
    fontWeight: 'bold',
  },
  taskList: {
    flex: 1,
  },
  taskItem: {
    flexDirection: 'row',
    backgroundColor: 'white',
    padding: 15,
    marginBottom: 10,
    borderRadius: 5,
    alignItems: 'center',
  },
  taskText: {
    flex: 1,
  },
  taskTextContent: {
    fontSize: 16,
    color: '#333',
  },
  completedTask: {
    opacity: 0.6,
  },
  completedText: {
    textDecorationLine: 'line-through',
  },
  deleteButton: {
    backgroundColor: '#dc3545',
    padding: 8,
    borderRadius: 5,
  },
  deleteButtonText: {
    color: 'white',
    fontSize: 12,
  },
});

export default App;
''',
                "package.json": '''{
  "name": "TaskManagerApp",
  "version": "1.0.0",
  "main": "node_modules/expo/AppEntry.js",
  "scripts": {
    "start": "expo start",
    "android": "expo start --android",
    "ios": "expo start --ios",
    "web": "expo start --web"
  },
  "dependencies": {
    "expo": "~49.0.0",
    "react": "18.2.0",
    "react-native": "0.72.0"
  },
  "devDependencies": {
    "@babel/core": "^7.20.0"
  }
}
''',
                "app.json": '''{
  "expo": {
    "name": "Task Manager",
    "slug": "task-manager",
    "version": "1.0.0",
    "orientation": "portrait",
    "icon": "./assets/icon.png",
    "userInterfaceStyle": "light",
    "splash": {
      "image": "./assets/splash.png",
      "resizeMode": "contain",
      "backgroundColor": "#ffffff"
    },
    "assetBundlePatterns": [
      "**/*"
    ],
    "ios": {
      "supportsTablet": true
    },
    "android": {
      "adaptiveIcon": {
        "foregroundImage": "./assets/adaptive-icon.png",
        "backgroundColor": "#FFFFFF"
      }
    },
    "web": {
      "favicon": "./assets/favicon.png"
    }
  }
}
'''
            },
            dependencies=["expo", "react", "react-native"],
            metadata={"description": "React Native mobile app with Expo"}
        )
        
        # Blockchain templates
        self.templates["python_blockchain"] = CodeTemplate(
            name="Python Blockchain",
            language=Language.PYTHON,
            project_type=ProjectType.BLOCKCHAIN_APP,
            files={
                "blockchain.py": '''import hashlib
import json
from time import time
from typing import List, Dict, Any

class Block:
    def __init__(self, index: int, transactions: List[Dict], timestamp: float, previous_hash: str, nonce: int = 0):
        self.index = index
        self.transactions = transactions
        self.timestamp = timestamp
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.hash = self.calculate_hash()
    
    def calculate_hash(self) -> str:
        block_string = json.dumps({
            "index": self.index,
            "transactions": self.transactions,
            "timestamp": self.timestamp,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce
        }, sort_keys=True)
        return hashlib.sha256(block_string.encode()).hexdigest()
    
    def mine_block(self, difficulty: int):
        target = "0" * difficulty
        while self.hash[:difficulty] != target:
            self.nonce += 1
            self.hash = self.calculate_hash()
        print(f"Block mined: {self.hash}")

class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]
        self.difficulty = 2
        self.pending_transactions = []
        self.mining_reward = 100
    
    def create_genesis_block(self) -> Block:
        return Block(0, [], time(), "0")
    
    def get_latest_block(self) -> Block:
        return self.chain[-1]
    
    def mine_pending_transactions(self, mining_reward_address: str):
        reward_transaction = {
            "from": None,
            "to": mining_reward_address,
            "amount": self.mining_reward
        }
        self.pending_transactions.append(reward_transaction)
        
        block = Block(
            len(self.chain),
            self.pending_transactions,
            time(),
            self.get_latest_block().hash
        )
        block.mine_block(self.difficulty)
        
        print("Block successfully mined!")
        self.chain.append(block)
        self.pending_transactions = []
    
    def create_transaction(self, transaction: Dict[str, Any]):
        self.pending_transactions.append(transaction)
    
    def get_balance(self, address: str) -> float:
        balance = 0
        
        for block in self.chain:
            for transaction in block.transactions:
                if transaction.get("from") == address:
                    balance -= transaction.get("amount", 0)
                if transaction.get("to") == address:
                    balance += transaction.get("amount", 0)
        
        return balance
    
    def is_chain_valid(self) -> bool:
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]
            
            if current_block.hash != current_block.calculate_hash():
                return False
            
            if current_block.previous_hash != previous_block.hash:
                return False
        
        return True

# Example usage
if __name__ == "__main__":
    # Create blockchain
    my_blockchain = Blockchain()
    
    # Create transactions
    my_blockchain.create_transaction({"from": "address1", "to": "address2", "amount": 100})
    my_blockchain.create_transaction({"from": "address2", "to": "address1", "amount": 50})
    
    # Mine block
    print("Starting the miner...")
    my_blockchain.mine_pending_transactions("miner-address")
    
    # Check balances
    print(f"Balance of miner-address: {my_blockchain.get_balance('miner-address')}")
    print(f"Balance of address1: {my_blockchain.get_balance('address1')}")
    print(f"Balance of address2: {my_blockchain.get_balance('address2')}")
    
    # Validate blockchain
    print(f"Is blockchain valid? {my_blockchain.is_chain_valid()}")
''',
                "requirements.txt": "# No external dependencies required\n"
            },
            dependencies=[],
            metadata={"description": "Simple blockchain implementation in Python"}
        )
        
        # Game Development templates
        self.templates["python_game"] = CodeTemplate(
            name="Python Game",
            language=Language.PYTHON,
            project_type=ProjectType.GAME_APP,
            files={
                "game.py": '''import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
WIDTH = 800
HEIGHT = 600
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 50
        self.height = 50
        self.speed = 5
        self.rect = pygame.Rect(x, y, self.width, self.height)
    
    def update(self, keys):
        if keys[pygame.K_LEFT] and self.x > 0:
            self.x -= self.speed
        if keys[pygame.K_RIGHT] and self.x < WIDTH - self.width:
            self.x += self.speed
        if keys[pygame.K_UP] and self.y > 0:
            self.y -= self.speed
        if keys[pygame.K_DOWN] and self.y < HEIGHT - self.height:
            self.y += self.speed
        
        self.rect.x = self.x
        self.rect.y = self.y
    
    def draw(self, screen):
        pygame.draw.rect(screen, BLUE, self.rect)

class Enemy:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 30
        self.height = 30
        self.speed = 3
        self.rect = pygame.Rect(x, y, self.width, self.height)
        self.direction_x = random.choice([-1, 1])
        self.direction_y = random.choice([-1, 1])
    
    def update(self):
        self.x += self.speed * self.direction_x
        self.y += self.speed * self.direction_y
        
        # Bounce off walls
        if self.x <= 0 or self.x >= WIDTH - self.width:
            self.direction_x *= -1
        if self.y <= 0 or self.y >= HEIGHT - self.height:
            self.direction_y *= -1
        
        self.rect.x = self.x
        self.rect.y = self.y
    
    def draw(self, screen):
        pygame.draw.rect(screen, RED, self.rect)

class Collectible:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 20
        self.height = 20
        self.rect = pygame.Rect(x, y, self.width, self.height)
    
    def draw(self, screen):
        pygame.draw.rect(screen, YELLOW, self.rect)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Simple Python Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        
        self.player = Player(WIDTH // 2, HEIGHT // 2)
        self.enemies = []
        self.collectibles = []
        self.score = 0
        self.game_over = False
        
        # Create enemies
        for _ in range(5):
            x = random.randint(0, WIDTH - 30)
            y = random.randint(0, HEIGHT - 30)
            self.enemies.append(Enemy(x, y))
        
        # Create collectibles
        for _ in range(10):
            x = random.randint(0, WIDTH - 20)
            y = random.randint(0, HEIGHT - 20)
            self.collectibles.append(Collectible(x, y))
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r and self.game_over:
                    self.__init__()  # Restart game
        return True
    
    def update(self):
        if not self.game_over:
            keys = pygame.key.get_pressed()
            self.player.update(keys)
            
            # Update enemies
            for enemy in self.enemies:
                enemy.update()
                if self.player.rect.colliderect(enemy.rect):
                    self.game_over = True
            
            # Check collectible collisions
            for collectible in self.collectibles[:]:
                if self.player.rect.colliderect(collectible.rect):
                    self.collectibles.remove(collectible)
                    self.score += 10
            
            # Check win condition
            if not self.collectibles:
                self.game_over = True
    
    def draw(self):
        self.screen.fill(BLACK)
        
        if not self.game_over:
            self.player.draw(self.screen)
            
            for enemy in self.enemies:
                enemy.draw(self.screen)
            
            for collectible in self.collectibles:
                collectible.draw(self.screen)
        
        # Draw score
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        # Draw game over screen
        if self.game_over:
            if not self.collectibles:
                game_over_text = self.font.render("YOU WIN!", True, GREEN)
            else:
                game_over_text = self.font.render("GAME OVER!", True, RED)
            restart_text = self.font.render("Press R to restart", True, WHITE)
            
            game_over_rect = game_over_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20))
            restart_rect = restart_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 20))
            
            self.screen.blit(game_over_text, game_over_rect)
            self.screen.blit(restart_text, restart_rect)
        
        pygame.display.flip()
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
''',
                "requirements.txt": "pygame>=2.0.0\n"
            },
            dependencies=["pygame"],
            metadata={"description": "Simple 2D game using Pygame"}
        )
        
        # API templates
        self.templates["python_api"] = CodeTemplate(
            name="Python REST API",
            language=Language.PYTHON,
            project_type=ProjectType.PYTHON_APP,
            files={
                "main.py": '''from flask import Flask, jsonify, request
from flask_cors import CORS
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

# In-memory data store (use a database in production)
data_store = {
    "users": [],
    "posts": []
}

# Helper functions
def load_data():
    """Load data from file if it exists"""
    if os.path.exists('data.json'):
        with open('data.json', 'r') as f:
            return json.load(f)
    return data_store

def save_data():
    """Save data to file"""
    with open('data.json', 'w') as f:
        json.dump(data_store, f, indent=2)

def get_next_id(collection):
    """Get next available ID for a collection"""
    if not data_store[collection]:
        return 1
    return max(item['id'] for item in data_store[collection]) + 1

# Load data on startup
data_store.update(load_data())

# Routes
@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "message": "Welcome to the Python REST API",
        "version": "1.0.0",
        "endpoints": {
            "users": "/api/users",
            "posts": "/api/posts"
        }
    })

# User endpoints
@app.route('/api/users', methods=['GET'])
def get_users():
    return jsonify(data_store['users'])

@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = next((u for u in data_store['users'] if u['id'] == user_id), None)
    if user:
        return jsonify(user)
    return jsonify({"error": "User not found"}), 404

@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json()
    
    if not data or 'name' not in data or 'email' not in data:
        return jsonify({"error": "Name and email are required"}), 400
    
    # Check if email already exists
    if any(u['email'] == data['email'] for u in data_store['users']):
        return jsonify({"error": "Email already exists"}), 400
    
    user = {
        "id": get_next_id('users'),
        "name": data['name'],
        "email": data['email'],
        "created_at": datetime.now().isoformat()
    }
    
    data_store['users'].append(user)
    save_data()
    
    return jsonify(user), 201

@app.route('/api/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    user = next((u for u in data_store['users'] if u['id'] == user_id), None)
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    if 'name' in data:
        user['name'] = data['name']
    if 'email' in data:
        # Check if email already exists for another user
        if any(u['email'] == data['email'] and u['id'] != user_id for u in data_store['users']):
            return jsonify({"error": "Email already exists"}), 400
        user['email'] = data['email']
    
    user['updated_at'] = datetime.now().isoformat()
    save_data()
    
    return jsonify(user)

@app.route('/api/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    user = next((u for u in data_store['users'] if u['id'] == user_id), None)
    if not user:
        return jsonify({"error": "User not found"}), 404
    
    data_store['users'].remove(user)
    # Also remove user's posts
    data_store['posts'] = [p for p in data_store['posts'] if p['user_id'] != user_id]
    save_data()
    
    return jsonify({"message": "User deleted successfully"})

# Post endpoints
@app.route('/api/posts', methods=['GET'])
def get_posts():
    return jsonify(data_store['posts'])

@app.route('/api/posts/<int:post_id>', methods=['GET'])
def get_post(post_id):
    post = next((p for p in data_store['posts'] if p['id'] == post_id), None)
    if post:
        return jsonify(post)
    return jsonify({"error": "Post not found"}), 404

@app.route('/api/posts', methods=['POST'])
def create_post():
    data = request.get_json()
    
    if not data or 'title' not in data or 'content' not in data or 'user_id' not in data:
        return jsonify({"error": "Title, content, and user_id are required"}), 400
    
    # Check if user exists
    if not any(u['id'] == data['user_id'] for u in data_store['users']):
        return jsonify({"error": "User not found"}), 400
    
    post = {
        "id": get_next_id('posts'),
        "title": data['title'],
        "content": data['content'],
        "user_id": data['user_id'],
        "created_at": datetime.now().isoformat()
    }
    
    data_store['posts'].append(post)
    save_data()
    
    return jsonify(post), 201

@app.route('/api/posts/<int:post_id>', methods=['PUT'])
def update_post(post_id):
    post = next((p for p in data_store['posts'] if p['id'] == post_id), None)
    if not post:
        return jsonify({"error": "Post not found"}), 404
    
    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400
    
    if 'title' in data:
        post['title'] = data['title']
    if 'content' in data:
        post['content'] = data['content']
    
    post['updated_at'] = datetime.now().isoformat()
    save_data()
    
    return jsonify(post)

@app.route('/api/posts/<int:post_id>', methods=['DELETE'])
def delete_post(post_id):
    post = next((p for p in data_store['posts'] if p['id'] == post_id), None)
    if not post:
        return jsonify({"error": "Post not found"}), 404
    
    data_store['posts'].remove(post)
    save_data()
    
    return jsonify({"message": "Post deleted successfully"})

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
''',
                "requirements.txt": "Flask>=2.0.0\nFlask-CORS>=3.0.0\n",
                "README.md": '''# Python REST API

A simple REST API built with Flask.

## Features

- User management (CRUD operations)
- Post management (CRUD operations)
- JSON data persistence
- CORS support
- Error handling

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the application:
```bash
python main.py
```

The API will be available at `http://localhost:5000`

## API Endpoints

### Users
- `GET /api/users` - Get all users
- `GET /api/users/<id>` - Get user by ID
- `POST /api/users` - Create new user
- `PUT /api/users/<id>` - Update user
- `DELETE /api/users/<id>` - Delete user

### Posts
- `GET /api/posts` - Get all posts
- `GET /api/posts/<id>` - Get post by ID
- `POST /api/posts` - Create new post
- `PUT /api/posts/<id>` - Update post
- `DELETE /api/posts/<id>` - Delete post

## Example Usage

### Create a user:
```bash
curl -X POST http://localhost:5000/api/users \
  -H "Content-Type: application/json" \
  -d '{"name": "John Doe", "email": "john@example.com"}'
```

### Create a post:
```bash
curl -X POST http://localhost:5000/api/posts \
  -H "Content-Type: application/json" \
  -d '{"title": "My First Post", "content": "Hello World!", "user_id": 1}'
```
'''
            },
            dependencies=["Flask", "Flask-CORS"],
            metadata={"description": "REST API with Flask"}
        )
        
        # JavaScript templates
        self.templates["javascript_web_app"] = CodeTemplate(
            name="JavaScript Web App",
            language=Language.JAVASCRIPT,
            project_type=ProjectType.WEB_APP,
            files={
                "index.html": '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JavaScript Web App</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <div class="container">
        <h1>JavaScript Web Application</h1>
        <div class="app">
            <input type="text" id="taskInput" placeholder="Enter a task...">
            <button onclick="addTask()">Add Task</button>
            <ul id="taskList"></ul>
        </div>
    </div>
    <script src="script.js"></script>
</body>
</html>
''',
                "style.css": '''* {
    margin: 0;
    padding: 0;
    box-sizing: border-box;
}

body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    min-height: 100vh;
    padding: 20px;
}

.container {
    max-width: 600px;
    margin: 0 auto;
    background: white;
    border-radius: 10px;
    padding: 30px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.2);
}

h1 {
    text-align: center;
    color: #333;
    margin-bottom: 30px;
}

.app {
    display: flex;
    flex-direction: column;
    gap: 20px;
}

input {
    padding: 12px;
    border: 2px solid #ddd;
    border-radius: 6px;
    font-size: 16px;
}

button {
    padding: 12px 24px;
    background: #667eea;
    color: white;
    border: none;
    border-radius: 6px;
    cursor: pointer;
    font-size: 16px;
    transition: background 0.3s;
}

button:hover {
    background: #5a6fd8;
}

ul {
    list-style: none;
}

li {
    padding: 10px;
    background: #f8f9fa;
    margin-bottom: 10px;
    border-radius: 6px;
    border-left: 4px solid #667eea;
}
''',
                "script.js": '''let tasks = [];

function addTask() {
    const input = document.getElementById('taskInput');
    const task = input.value.trim();
    
    if (task) {
        tasks.push({
            id: Date.now(),
            text: task,
            completed: false
        });
        
        input.value = '';
        renderTasks();
    }
}

function renderTasks() {
    const taskList = document.getElementById('taskList');
    taskList.innerHTML = '';
    
    tasks.forEach(task => {
        const li = document.createElement('li');
        li.innerHTML = `
            <span style="${task.completed ? 'text-decoration: line-through; opacity: 0.6;' : ''}">
                ${task.text}
            </span>
            <button onclick="toggleTask(${task.id})" style="margin-left: 10px; padding: 5px 10px; font-size: 12px;">
                ${task.completed ? 'Undo' : 'Complete'}
            </button>
            <button onclick="deleteTask(${task.id})" style="margin-left: 5px; padding: 5px 10px; font-size: 12px; background: #dc3545;">
                Delete
            </button>
        `;
        taskList.appendChild(li);
    });
}

function toggleTask(id) {
    const task = tasks.find(t => t.id === id);
    if (task) {
        task.completed = !task.completed;
        renderTasks();
    }
}

function deleteTask(id) {
    tasks = tasks.filter(t => t.id !== id);
    renderTasks();
}

// Allow Enter key to add tasks
document.getElementById('taskInput').addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        addTask();
    }
});
'''
            },
            dependencies=[],
            metadata={"description": "Interactive JavaScript task manager"}
        )
    
    def get_template(self, key: str) -> Optional[CodeTemplate]:
        """Get a template by key."""
        return self.templates.get(key)
    
    def find_templates(self, language: Optional[Language] = None, 
                      project_type: Optional[ProjectType] = None) -> List[CodeTemplate]:
        """Find templates matching criteria."""
        results = []
        for template in self.templates.values():
            if language and template.language != language:
                continue
            if project_type and template.project_type != project_type:
                continue
            results.append(template)
        return results


class CodeGenerator(ICodeGenerator):
    """Enhanced code generation engine with template support and intelligent analysis."""
    
    def __init__(self, config: Optional[ConfigurationManager] = None):
        self.config = config or ConfigurationManager()
        self.template_engine = TemplateEngine()
        self.web_generator = WebApplicationGenerator()
        self.mobile_generator = MobileApplicationGenerator()
        self.game_generator = GameApplicationGenerator()
        self.code_review_analyzer = CodeReviewAnalyzer()
        self.logger = logging.getLogger(__name__)
    
    def generate_code(self, request: CodeGenerationRequest) -> CodeGenerationResult:
        """Generate code based on the request."""
        try:
            # Analyze the prompt to determine intent
            intent = self._analyze_prompt(request.prompt)
            
            # Check if this is a web application request
            if self._is_web_app_request(intent, request):
                return self._generate_web_application(intent, request)
            
            # Check if this is a mobile application request
            if self._is_mobile_app_request(intent, request):
                return self._generate_mobile_application(intent, request)
            
            # Check if this is a game application request
            if self._is_game_app_request(intent, request):
                return self._generate_game_application(intent, request)
            
            # Find appropriate template
            template = self._select_template(intent, request)
            
            if template:
                # Generate code from template
                return self._generate_from_template(template, request)
            else:
                # Generate custom code
                return self._generate_custom_code(request)
                
        except Exception as e:
            return CodeGenerationResult(
                code="",
                files={},
                metadata={"error": str(e)},
                success=False,
                error_message=str(e)
            )
    
    def supports_project_type(self, project_type: ProjectType) -> bool:
        """Check if this generator supports the given project type."""
        # This generator supports all project types through templates or custom generation
        return project_type in [
            ProjectType.PYTHON_APP, 
            ProjectType.WEB_APP, 
            ProjectType.DESKTOP_APP,
            ProjectType.MOBILE_APP,
            ProjectType.BLOCKCHAIN_APP,
            ProjectType.GAME_APP
        ]
    
    def supports_language(self, language: Language) -> bool:
        """Check if this generator supports the given language."""
        # This generator supports all languages through templates or custom generation
        return True
    
    def _analyze_prompt(self, prompt: str) -> Dict[str, Any]:
        """Analyze the prompt to understand intent."""
        prompt_lower = prompt.lower()
        
        intent = {
            "keywords": [],
            "language": None,
            "project_type": None,
            "features": []
        }
        
        # Language detection
        if any(word in prompt_lower for word in ["python", "py"]):
            intent["language"] = Language.PYTHON
        elif any(word in prompt_lower for word in ["javascript", "js", "node", "react", "vue", "angular"]):
            intent["language"] = Language.JAVASCRIPT
        elif "java" in prompt_lower and "script" not in prompt_lower:
            intent["language"] = Language.JAVA
        elif any(word in prompt_lower for word in ["c#", "csharp", "dotnet"]):
            intent["language"] = Language.CSHARP
        
        # Project type detection with more comprehensive keywords
        if any(word in prompt_lower for word in ["blockchain", "crypto", "bitcoin", "ethereum", "smart contract", "mining", "hash"]):
            intent["project_type"] = ProjectType.BLOCKCHAIN_APP
        elif any(word in prompt_lower for word in ["game", "pygame", "unity", "player", "enemy", "score", "collision"]):
            intent["project_type"] = ProjectType.GAME_APP
        elif any(word in prompt_lower for word in ["web app", "website", "web application", "html", "css", "frontend", "backend", "server", "http"]):
            intent["project_type"] = ProjectType.WEB_APP
        elif any(word in prompt_lower for word in ["mobile app", "react native", "android", "ios", "expo", "app store"]):
            intent["project_type"] = ProjectType.MOBILE_APP
        elif any(word in prompt_lower for word in ["desktop app", "gui", "tkinter", "swing", "window", "button", "form"]):
            intent["project_type"] = ProjectType.DESKTOP_APP
        elif any(word in prompt_lower for word in ["api", "rest", "microservice", "endpoint", "flask", "fastapi", "express", "crud"]):
            intent["project_type"] = ProjectType.PYTHON_APP
        elif any(word in prompt_lower for word in ["library", "package", "module"]):
            intent["project_type"] = ProjectType.PYTHON_APP
        elif any(word in prompt_lower for word in ["script", "automation", "hello world"]):
            intent["project_type"] = ProjectType.PYTHON_APP
        
        # Feature detection
        if any(word in prompt_lower for word in ["database", "db", "sql", "mongodb", "postgres"]):
            intent["features"].append("database")
        if any(word in prompt_lower for word in ["auth", "login", "authentication", "user", "password"]):
            intent["features"].append("authentication")
        if any(word in prompt_lower for word in ["test", "testing", "unit test", "unittest", "pytest"]):
            intent["features"].append("testing")
        if any(word in prompt_lower for word in ["cors", "cross-origin"]):
            intent["features"].append("cors")
        if any(word in prompt_lower for word in ["json", "data", "persistence"]):
            intent["features"].append("data_handling")
        
        return intent
    
    def _select_template(self, intent: Dict[str, Any], request: CodeGenerationRequest) -> Optional[CodeTemplate]:
        """Select the best template based on intent and request."""
        # Use request parameters if available, otherwise use detected intent
        language = request.language or intent.get("language")
        project_type = request.project_type or intent.get("project_type")
        
        # Find matching templates
        templates = self.template_engine.find_templates(language, project_type)
        
        if not templates:
            return None
        
        # Simple selection logic - return first match
        # In a more advanced implementation, this could use scoring
        return templates[0]
    
    def _generate_from_template(self, template: CodeTemplate, request: CodeGenerationRequest) -> CodeGenerationResult:
        """Generate code from a template."""
        # For now, return template as-is
        # In a more advanced implementation, this could do variable substitution
        
        metadata = {
            "template_used": template.name,
            "language": template.language.value,
            "project_type": template.project_type.value,
            "dependencies": template.dependencies,
            "generation_method": "template"
        }
        
        # Get main code file content
        main_code = ""
        if template.files:
            # Try to find main file
            main_files = ["main.py", "app.py", "index.html", "script.js"]
            for main_file in main_files:
                if main_file in template.files:
                    main_code = template.files[main_file]
                    break
            
            # If no main file found, use first file
            if not main_code:
                main_code = list(template.files.values())[0]
        
        return CodeGenerationResult(
            code=main_code,
            files=template.files.copy(),
            metadata=metadata,
            success=True
        )
    
    def _generate_custom_code(self, request: CodeGenerationRequest) -> CodeGenerationResult:
        """Generate custom code when no template matches."""
        # Fallback to simple code generation
        prompt_lower = request.prompt.lower()
        
        if "hello world" in prompt_lower:
            if request.language == Language.PYTHON:
                code = 'print("Hello, World!")\n'
                files = {"main.py": code}
            elif request.language == Language.JAVASCRIPT:
                code = 'console.log("Hello, World!");\n'
                files = {"main.js": code}
            else:
                code = '// Hello, World!\nconsole.log("Hello, World!");\n'
                files = {"main.js": code}
        else:
            # Generic response
            code = f"// Generated code for: {request.prompt}\n// Please implement the required functionality.\n"
            files = {"generated.txt": code}
        
        metadata = {
            "generation_method": "custom",
            "prompt": request.prompt,
            "language": request.language.value if request.language else "unknown"
        }
        
        return CodeGenerationResult(
            code=code,
            files=files,
            metadata=metadata,
            success=True
        )
    
    def _is_web_app_request(self, intent: Dict[str, Any], request: CodeGenerationRequest) -> bool:
        """Check if this is a web application request."""
        # Check explicit project type
        if request.project_type == ProjectType.WEB_APP:
            return True
        
        # Check detected intent
        if intent.get("project_type") == ProjectType.WEB_APP:
            return True
        
        # Check for web framework keywords
        prompt_lower = request.prompt.lower()
        web_frameworks = ["react", "vue", "angular", "express", "flask", "django", "fastapi", "next.js", "nuxt"]
        
        return any(framework in prompt_lower for framework in web_frameworks)
    
    def _generate_web_application(self, intent: Dict[str, Any], request: CodeGenerationRequest) -> CodeGenerationResult:
        """Generate a web application using the WebApplicationGenerator."""
        try:
            # Detect framework from prompt
            framework = self._detect_web_framework(request.prompt)
            
            # Generate project name from prompt or use default
            project_name = self._extract_project_name(request.prompt) or "web-app"
            
            # Create temporary output directory
            import tempfile
            import os
            
            with tempfile.TemporaryDirectory() as temp_dir:
                # Generate web application
                generated_files = self.web_generator.generate_web_app(
                    framework=framework,
                    project_name=project_name,
                    output_dir=temp_dir
                )
                
                # Read generated files
                files = {}
                main_code = ""
                
                for filename, filepath in generated_files.items():
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        files[filename] = content
                        
                        # Set main code to the primary file
                        if filename in ["index.html", "App.js", "App.vue", "server.js", "app.py"]:
                            main_code = content
                
                # If no main code found, use first file
                if not main_code and files:
                    main_code = list(files.values())[0]
                
                metadata = {
                    "generation_method": "web_generator",
                    "framework": framework,
                    "project_name": project_name,
                    "supported_frameworks": self.web_generator.list_supported_frameworks(),
                    "files_generated": len(files)
                }
                
                return CodeGenerationResult(
                    code=main_code,
                    files=files,
                    metadata=metadata,
                    success=True
                )
                
        except Exception as e:
            self.logger.error(f"Error generating web application: {e}")
            return CodeGenerationResult(
                code="",
                files={},
                metadata={"error": str(e)},
                success=False,
                error_message=str(e)
            )
    
    def _detect_web_framework(self, prompt: str) -> str:
        """Detect web framework from prompt."""
        prompt_lower = prompt.lower()
        
        # Framework detection with priority order
        if "react" in prompt_lower:
            return "react"
        elif "vue" in prompt_lower:
            return "vue"
        elif "express" in prompt_lower or "node" in prompt_lower:
            return "express"
        elif "flask" in prompt_lower:
            return "flask"
        elif "angular" in prompt_lower:
            return "react"  # Default to React for Angular requests
        elif "vanilla" in prompt_lower or "html" in prompt_lower:
            return "vanilla"
        else:
            # Default framework based on language hints
            if "python" in prompt_lower:
                return "flask"
            elif "javascript" in prompt_lower or "js" in prompt_lower:
                return "react"
            else:
                return "vanilla"  # Safe default
    
    def _extract_project_name(self, prompt: str) -> Optional[str]:
        """Extract project name from prompt."""
        import re
        
        # Look for patterns like "create a project called X" or "build an app named Y"
        patterns = [
            r"(?:project|app|application)\s+(?:called|named)\s+['\"]?([\w-]+)['\"]?",
            r"['\"]([\w-]+)['\"]\s+(?:project|app|application)",
            r"create\s+['\"]?([\w-]+)['\"]?",
            r"build\s+['\"]?([\w-]+)['\"]?"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, prompt.lower())
            if match:
                return match.group(1)
        
        return None
    
    def _is_mobile_app_request(self, intent: Dict[str, Any], request: CodeGenerationRequest) -> bool:
        """Check if this is a mobile application request."""
        # Check explicit project type
        if request.project_type == ProjectType.MOBILE_APP:
            return True
        
        # Check detected intent
        if intent.get("project_type") == ProjectType.MOBILE_APP:
            return True
        
        # Check for mobile framework keywords
        prompt_lower = request.prompt.lower()
        mobile_frameworks = ["react native", "expo", "android", "ios", "mobile app", "app store", "play store"]
        
        return any(framework in prompt_lower for framework in mobile_frameworks)
    
    def _is_game_app_request(self, intent: Dict[str, Any], request: CodeGenerationRequest) -> bool:
        """Check if this is a game application request."""
        # Check explicit project type
        if request.project_type == ProjectType.GAME_APP:
            return True
        
        # Check detected intent
        if intent.get("project_type") == ProjectType.GAME_APP:
            return True
        
        # Check for game framework keywords
        prompt_lower = request.prompt.lower()
        game_frameworks = ["pygame", "phaser", "unity", "game", "html5 canvas", "canvas game", "2d game", "3d game"]
        
        return any(framework in prompt_lower for framework in game_frameworks)
    
    def _generate_mobile_application(self, intent: Dict[str, Any], request: CodeGenerationRequest) -> CodeGenerationResult:
        """Generate a mobile application using the MobileApplicationGenerator."""
        try:
            # Detect framework from prompt
            framework = self._detect_mobile_framework(request.prompt)
            
            # Generate project name from prompt or use default
            project_name = self._extract_project_name(request.prompt) or "mobile-app"
            
            # Create temporary output directory
            import tempfile
            import os
            
            with tempfile.TemporaryDirectory() as temp_dir:
                # Generate mobile application
                generated_files = self.mobile_generator.generate_mobile_app(
                    framework=framework,
                    project_name=project_name,
                    output_dir=temp_dir
                )
                
                # Read generated files
                files = {}
                main_code = ""
                
                for filename, filepath in generated_files.items():
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        files[filename] = content
                        
                        # Set main code to the primary file
                        if filename in ["App.js", "App.tsx", "index.js"]:
                            main_code = content
                
                # If no main code found, use first file
                if not main_code and files:
                    main_code = list(files.values())[0]
                
                metadata = {
                    "generation_method": "mobile_generator",
                    "framework": framework,
                    "project_name": project_name,
                    "supported_frameworks": self.mobile_generator.list_supported_frameworks(),
                    "files_generated": len(files)
                }
                
                return CodeGenerationResult(
                    code=main_code,
                    files=files,
                    metadata=metadata,
                    success=True
                )
                
        except Exception as e:
            self.logger.error(f"Error generating mobile application: {e}")
            return CodeGenerationResult(
                code="",
                files={},
                metadata={"error": str(e)},
                success=False,
                error_message=str(e)
            )
    
    def _generate_game_application(self, intent: Dict[str, Any], request: CodeGenerationRequest) -> CodeGenerationResult:
        """Generate a game application using the GameApplicationGenerator."""
        try:
            # Detect framework from prompt
            framework = self._detect_game_framework(request.prompt)
            
            # Generate project name from prompt or use default
            project_name = self._extract_project_name(request.prompt) or "game-app"
            
            # Create temporary output directory
            import tempfile
            import os
            
            with tempfile.TemporaryDirectory() as temp_dir:
                # Generate game application
                generated_files = self.game_generator.generate_game_app(
                    framework=framework,
                    project_name=project_name,
                    output_dir=temp_dir
                )
                
                # Read generated files
                files = {}
                main_code = ""
                
                for filename, filepath in generated_files.items():
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        files[filename] = content
                        
                        # Set main code to the primary file
                        if filename in ["main.py", "game.js", "index.html", "GameManager.cs"]:
                            main_code = content
                
                # If no main code found, use first file
                if not main_code and files:
                    main_code = list(files.values())[0]
                
                metadata = {
                    "generation_method": "game_generator",
                    "framework": framework,
                    "project_name": project_name,
                    "supported_frameworks": self.game_generator.list_supported_frameworks(),
                    "files_generated": len(files)
                }
                
                return CodeGenerationResult(
                    code=main_code,
                    files=files,
                    metadata=metadata,
                    success=True
                )
                
        except Exception as e:
            self.logger.error(f"Error generating game application: {e}")
            return CodeGenerationResult(
                code="",
                files={},
                metadata={"error": str(e)},
                success=False,
                error_message=str(e)
            )
    
    def _detect_mobile_framework(self, prompt: str) -> str:
        """Detect mobile framework from prompt."""
        prompt_lower = prompt.lower()
        
        # Framework detection with priority order
        if "expo" in prompt_lower:
            return "expo"
        elif "react native" in prompt_lower:
            return "react-native"
        else:
            # Default to expo as it's easier to set up
            return "expo"
    
    def _detect_game_framework(self, prompt: str) -> str:
        """Detect game framework from prompt."""
        prompt_lower = prompt.lower()
        
        # Framework detection with priority order
        if "pygame" in prompt_lower:
            return "pygame"
        elif "phaser" in prompt_lower:
            return "phaser"
        elif "unity" in prompt_lower:
            return "unity"
        elif "html5" in prompt_lower or "canvas" in prompt_lower:
            return "html5"
        else:
            # Default to pygame as it's beginner-friendly
            return "pygame"
    
    def analyze_code_quality(self, project_path: str, language: Language = None) -> CodeReviewReport:
        """Perform comprehensive code quality analysis on a project.
        
        Args:
            project_path: Path to the project directory to analyze
            language: Programming language (auto-detected if not provided)
            
        Returns:
            CodeReviewReport containing analysis results
        """
        try:
            self.logger.info(f"Starting code quality analysis for: {project_path}")
            return self.code_review_analyzer.analyze_code(project_path, language)
        except Exception as e:
            self.logger.error(f"Error during code quality analysis: {e}")
            return CodeReviewReport(
                project_path=project_path,
                language=language or Language.PYTHON,
                metrics=self.code_review_analyzer._calculate_metrics(project_path, language or Language.PYTHON),
                issues=[],
                vulnerabilities=[],
                performance_issues=[],
                suggestions=[f"Analysis failed: {str(e)}"],
                overall_score=0.0,
                timestamp=self.code_review_analyzer._get_timestamp(),
                success=False,
                error_message=str(e)
            )
    
    def export_code_review_report(self, report: CodeReviewReport, output_path: str, format: str = "json") -> bool:
        """Export code review report to file.
        
        Args:
            report: CodeReviewReport to export
            output_path: Path where to save the report
            format: Export format ('json' or 'html')
            
        Returns:
            True if export successful, False otherwise
        """
        return self.code_review_analyzer.export_report(report, output_path, format)