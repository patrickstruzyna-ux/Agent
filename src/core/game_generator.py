import os
import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import logging
from pathlib import Path

from .interfaces import ICodeGenerator, CodeGenerationRequest, CodeGenerationResult, Language, ProjectType
from .config import ConfigurationManager


@dataclass
class GameFramework:
    """Game framework configuration."""
    name: str
    language: Language
    dependencies: List[str]
    templates: Dict[str, str]
    build_config: Dict[str, Any]


class GameApplicationGenerator(ICodeGenerator):
    """Specialized generator for game applications."""
    
    def __init__(self, config: Optional[ConfigurationManager] = None):
        self.config = config or ConfigurationManager()
        self.logger = logging.getLogger(__name__)
        self.frameworks = self._initialize_frameworks()
        self.supported_frameworks = {name: framework.name for name, framework in self.frameworks.items()}
    
    def _initialize_frameworks(self) -> Dict[str, GameFramework]:
        """Initialize supported game frameworks."""
        frameworks = {}
        
        # Pygame Framework
        frameworks["pygame"] = GameFramework(
            name="Pygame",
            language=Language.PYTHON,
            dependencies=["pygame", "pygame-menu"],
            templates=self._get_pygame_templates(),
            build_config={
                "bundler": "pyinstaller",
                "dev_server": "python main.py",
                "build_command": "pyinstaller --onefile main.py"
            }
        )
        
        # Phaser.js Framework
        frameworks["phaser"] = GameFramework(
            name="Phaser.js",
            language=Language.JAVASCRIPT,
            dependencies=["phaser"],
            templates=self._get_phaser_templates(),
            build_config={
                "bundler": "webpack",
                "dev_server": "webpack serve",
                "build_command": "webpack --mode=production"
            }
        )
        
        # Unity C# Framework
        frameworks["unity"] = GameFramework(
            name="Unity C#",
            language=Language.CSHARP,
            dependencies=[],
            templates=self._get_unity_templates(),
            build_config={
                "bundler": "unity",
                "dev_server": "Unity Editor",
                "build_command": "Unity Build"
            }
        )
        
        # Simple HTML5 Canvas Game
        frameworks["html5"] = GameFramework(
            name="HTML5 Canvas",
            language=Language.JAVASCRIPT,
            dependencies=[],
            templates=self._get_html5_templates(),
            build_config={
                "bundler": "none",
                "dev_server": "live-server",
                "build_command": "none"
            }
        )
        
        return frameworks
    
    def _get_pygame_templates(self) -> Dict[str, str]:
        """Get Pygame game templates."""
        return {
            "main.py": '''import pygame
import sys
import random
from enum import Enum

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

class GameState(Enum):
    MENU = 1
    PLAYING = 2
    GAME_OVER = 3
    PAUSED = 4

class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 50
        self.height = 50
        self.speed = 5
        self.color = BLUE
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
        pygame.draw.rect(screen, self.color, self.rect)

class Enemy:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 30
        self.height = 30
        self.speed = 2
        self.color = RED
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
        pygame.draw.rect(screen, self.color, self.rect)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("{{PROJECT_NAME}} - Pygame Game")
        self.clock = pygame.time.Clock()
        self.state = GameState.MENU
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
        # Game objects
        self.player = Player(WIDTH // 2, HEIGHT // 2)
        self.enemies = []
        self.score = 0
        self.lives = 3
        
        # Spawn initial enemies
        for _ in range(5):
            x = random.randint(0, WIDTH - 30)
            y = random.randint(0, HEIGHT - 30)
            self.enemies.append(Enemy(x, y))
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    if event.key == pygame.K_SPACE:
                        self.state = GameState.PLAYING
                        self.reset_game()
                elif self.state == GameState.PLAYING:
                    if event.key == pygame.K_p:
                        self.state = GameState.PAUSED
                elif self.state == GameState.PAUSED:
                    if event.key == pygame.K_p:
                        self.state = GameState.PLAYING
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_r:
                        self.state = GameState.PLAYING
                        self.reset_game()
                    elif event.key == pygame.K_m:
                        self.state = GameState.MENU
        
        return True
    
    def reset_game(self):
        self.player = Player(WIDTH // 2, HEIGHT // 2)
        self.enemies = []
        self.score = 0
        self.lives = 3
        
        # Spawn initial enemies
        for _ in range(5):
            x = random.randint(0, WIDTH - 30)
            y = random.randint(0, HEIGHT - 30)
            self.enemies.append(Enemy(x, y))
    
    def update(self):
        if self.state == GameState.PLAYING:
            keys = pygame.key.get_pressed()
            self.player.update(keys)
            
            # Update enemies
            for enemy in self.enemies:
                enemy.update()
                
                # Check collision with player
                if self.player.rect.colliderect(enemy.rect):
                    self.lives -= 1
                    # Remove the enemy that hit the player
                    self.enemies.remove(enemy)
                    
                    if self.lives <= 0:
                        self.state = GameState.GAME_OVER
                    else:
                        # Respawn enemy
                        x = random.randint(0, WIDTH - 30)
                        y = random.randint(0, HEIGHT - 30)
                        self.enemies.append(Enemy(x, y))
            
            # Increase score over time
            self.score += 1
            
            # Spawn new enemies occasionally
            if random.randint(1, 300) == 1:  # 1 in 300 chance each frame
                x = random.randint(0, WIDTH - 30)
                y = random.randint(0, HEIGHT - 30)
                self.enemies.append(Enemy(x, y))
    
    def draw(self):
        self.screen.fill(BLACK)
        
        if self.state == GameState.MENU:
            self.draw_menu()
        elif self.state == GameState.PLAYING:
            self.draw_game()
        elif self.state == GameState.PAUSED:
            self.draw_game()
            self.draw_pause_overlay()
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over()
        
        pygame.display.flip()
    
    def draw_menu(self):
        title = self.font.render("{{PROJECT_NAME}}", True, WHITE)
        title_rect = title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 100))
        self.screen.blit(title, title_rect)
        
        instruction = self.small_font.render("Press SPACE to start", True, WHITE)
        instruction_rect = instruction.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        self.screen.blit(instruction, instruction_rect)
        
        controls = self.small_font.render("Use arrow keys to move, avoid red enemies!", True, WHITE)
        controls_rect = controls.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50))
        self.screen.blit(controls, controls_rect)
    
    def draw_game(self):
        # Draw game objects
        self.player.draw(self.screen)
        for enemy in self.enemies:
            enemy.draw(self.screen)
        
        # Draw UI
        score_text = self.small_font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        lives_text = self.small_font.render(f"Lives: {self.lives}", True, WHITE)
        self.screen.blit(lives_text, (10, 35))
        
        pause_text = self.small_font.render("Press P to pause", True, WHITE)
        self.screen.blit(pause_text, (WIDTH - 150, 10))
    
    def draw_pause_overlay(self):
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        pause_text = self.font.render("PAUSED", True, WHITE)
        pause_rect = pause_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        self.screen.blit(pause_text, pause_rect)
        
        instruction = self.small_font.render("Press P to resume", True, WHITE)
        instruction_rect = instruction.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50))
        self.screen.blit(instruction, instruction_rect)
    
    def draw_game_over(self):
        game_over_text = self.font.render("GAME OVER", True, RED)
        game_over_rect = game_over_text.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 50))
        self.screen.blit(game_over_text, game_over_rect)
        
        final_score = self.small_font.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = final_score.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        self.screen.blit(final_score, score_rect)
        
        restart = self.small_font.render("Press R to restart or M for menu", True, WHITE)
        restart_rect = restart.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50))
        self.screen.blit(restart, restart_rect)
    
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
            "requirements.txt": '''pygame>=2.1.0
pygame-menu>=4.2.0
''',
            "README.md": '''# {{PROJECT_NAME}} - Pygame Game

A simple 2D game built with Pygame, generated by the CodeMaster Agent.

## Features

- Player movement with arrow keys
- Enemy AI with collision detection
- Score system
- Lives system
- Game states (Menu, Playing, Paused, Game Over)
- Simple graphics and animations

## Getting Started

### Prerequisites

- Python 3.7 or higher
- pip (Python package installer)

### Installation

1. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

2. Activate the virtual environment:
   - Windows: `venv\\Scripts\\activate`
   - macOS/Linux: `source venv/bin/activate`

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Run the game:
   ```bash
   python main.py
   ```

## How to Play

- Use arrow keys to move your blue character
- Avoid the red enemies that bounce around the screen
- Your score increases over time
- You lose a life when you touch an enemy
- Game ends when you run out of lives
- Press P to pause/unpause during gameplay

## Controls

- **Arrow Keys**: Move player
- **Space**: Start game from menu
- **P**: Pause/unpause game
- **R**: Restart after game over
- **M**: Return to menu after game over

## Game Architecture

- `Game`: Main game class handling states and game loop
- `Player`: Player character with movement and collision
- `Enemy`: Enemy entities with AI movement
- `GameState`: Enum for different game states

## Extending the Game

You can easily extend this game by:

1. Adding power-ups
2. Creating different enemy types
3. Adding sound effects and music
4. Implementing levels or waves
5. Adding particle effects
6. Creating a high score system

## Building Executable

To create a standalone executable:

```bash
pip install pyinstaller
pyinstaller --onefile main.py
```

The executable will be in the `dist/` directory.

## Learn More

- [Pygame Documentation](https://www.pygame.org/docs/)
- [Python Game Development](https://realpython.com/pygame-a-primer/)
- [Game Development Patterns](https://gameprogrammingpatterns.com/)
'''
        }
    
    def _get_phaser_templates(self) -> Dict[str, str]:
        """Get Phaser.js game templates."""
        return {
            "index.html": '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{PROJECT_NAME}} - Phaser Game</title>
    <style>
        body {
            margin: 0;
            padding: 0;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            background-color: #2c3e50;
            font-family: Arial, sans-serif;
        }
        #game-container {
            border: 2px solid #34495e;
            border-radius: 10px;
        }
    </style>
</head>
<body>
    <div id="game-container"></div>
    <script src="https://cdn.jsdelivr.net/npm/phaser@3.70.0/dist/phaser.min.js"></script>
    <script src="game.js"></script>
</body>
</html>''',
            "game.js": '''// Game configuration
const config = {
    type: Phaser.AUTO,
    width: 800,
    height: 600,
    parent: 'game-container',
    backgroundColor: '#2c3e50',
    physics: {
        default: 'arcade',
        arcade: {
            gravity: { y: 0 },
            debug: false
        }
    },
    scene: {
        preload: preload,
        create: create,
        update: update
    }
};

// Game variables
let player;
let enemies;
let cursors;
let score = 0;
let lives = 3;
let scoreText;
let livesText;
let gameOver = false;
let gameStarted = false;
let startText;
let instructionText;

function preload() {
    // Create colored rectangles as sprites
    this.add.graphics()
        .fillStyle(0x3498db)
        .fillRect(0, 0, 32, 32)
        .generateTexture('player', 32, 32);
    
    this.add.graphics()
        .fillStyle(0xe74c3c)
        .fillRect(0, 0, 24, 24)
        .generateTexture('enemy', 24, 24);
}

function create() {
    // Create player
    player = this.physics.add.sprite(400, 300, 'player');
    player.setCollideWorldBounds(true);
    player.body.setSize(28, 28);
    
    // Create enemies group
    enemies = this.physics.add.group();
    
    // Create initial enemies
    for (let i = 0; i < 5; i++) {
        createEnemy.call(this);
    }
    
    // Player-enemy collision
    this.physics.add.overlap(player, enemies, hitEnemy, null, this);
    
    // Create cursor keys
    cursors = this.input.keyboard.createCursorKeys();
    
    // Add WASD keys
    this.wasd = this.input.keyboard.addKeys('W,S,A,D');
    
    // Create UI text
    scoreText = this.add.text(16, 16, 'Score: 0', {
        fontSize: '24px',
        fill: '#ffffff'
    });
    
    livesText = this.add.text(16, 50, 'Lives: 3', {
        fontSize: '24px',
        fill: '#ffffff'
    });
    
    // Start screen text
    startText = this.add.text(400, 250, '{{PROJECT_NAME}}', {
        fontSize: '48px',
        fill: '#ffffff'
    }).setOrigin(0.5);
    
    instructionText = this.add.text(400, 320, 'Press SPACE to start\\nUse arrow keys or WASD to move\\nAvoid the red enemies!', {
        fontSize: '20px',
        fill: '#ffffff',
        align: 'center'
    }).setOrigin(0.5);
    
    // Space key to start
    this.input.keyboard.on('keydown-SPACE', startGame, this);
    
    // Pause player initially
    player.body.setVelocity(0, 0);
}

function update() {
    if (!gameStarted || gameOver) {
        return;
    }
    
    // Player movement
    const speed = 200;
    
    if (cursors.left.isDown || this.wasd.A.isDown) {
        player.body.setVelocityX(-speed);
    } else if (cursors.right.isDown || this.wasd.D.isDown) {
        player.body.setVelocityX(speed);
    } else {
        player.body.setVelocityX(0);
    }
    
    if (cursors.up.isDown || this.wasd.W.isDown) {
        player.body.setVelocityY(-speed);
    } else if (cursors.down.isDown || this.wasd.S.isDown) {
        player.body.setVelocityY(speed);
    } else {
        player.body.setVelocityY(0);
    }
    
    // Update score
    score += 1;
    scoreText.setText('Score: ' + score);
    
    // Randomly spawn new enemies
    if (Math.random() < 0.002) { // 0.2% chance per frame
        createEnemy.call(this);
    }
}

function createEnemy() {
    const x = Math.random() * 800;
    const y = Math.random() * 600;
    
    const enemy = enemies.create(x, y, 'enemy');
    enemy.body.setSize(20, 20);
    
    // Random velocity
    const velocityX = (Math.random() - 0.5) * 200;
    const velocityY = (Math.random() - 0.5) * 200;
    enemy.body.setVelocity(velocityX, velocityY);
    
    // Bounce off world bounds
    enemy.body.setBounce(1, 1);
    enemy.body.setCollideWorldBounds(true);
}

function hitEnemy(player, enemy) {
    // Remove the enemy
    enemy.destroy();
    
    // Decrease lives
    lives--;
    livesText.setText('Lives: ' + lives);
    
    // Check game over
    if (lives <= 0) {
        gameOver = true;
        
        // Stop all enemies
        enemies.children.entries.forEach(enemy => {
            enemy.body.setVelocity(0, 0);
        });
        
        // Stop player
        player.body.setVelocity(0, 0);
        
        // Show game over text
        this.add.text(400, 300, 'GAME OVER', {
            fontSize: '48px',
            fill: '#e74c3c'
        }).setOrigin(0.5);
        
        this.add.text(400, 360, 'Final Score: ' + score, {
            fontSize: '24px',
            fill: '#ffffff'
        }).setOrigin(0.5);
        
        this.add.text(400, 400, 'Press F5 to restart', {
            fontSize: '20px',
            fill: '#ffffff'
        }).setOrigin(0.5);
    } else {
        // Create a new enemy to replace the destroyed one
        createEnemy.call(this);
    }
}

function startGame() {
    if (!gameStarted) {
        gameStarted = true;
        startText.setVisible(false);
        instructionText.setVisible(false);
    }
}

// Initialize the game
const game = new Phaser.Game(config);
''',
            "package.json": '''{
  "name": "{{PROJECT_NAME}}",
  "version": "1.0.0",
  "description": "A Phaser.js game generated by CodeMaster Agent",
  "main": "game.js",
  "scripts": {
    "start": "live-server --port=8080",
    "build": "webpack --mode=production",
    "dev": "webpack serve --mode=development"
  },
  "dependencies": {
    "phaser": "^3.70.0"
  },
  "devDependencies": {
    "live-server": "^1.2.2",
    "webpack": "^5.88.0",
    "webpack-cli": "^5.1.0",
    "webpack-dev-server": "^4.15.0"
  },
  "keywords": ["game", "phaser", "javascript", "html5"],
  "author": "CodeMaster Agent",
  "license": "MIT"
}
''',
            "README.md": '''# {{PROJECT_NAME}} - Phaser.js Game

A browser-based 2D game built with Phaser.js, generated by the CodeMaster Agent.

## Features

- HTML5 Canvas rendering
- Physics-based movement and collisions
- Enemy AI with bouncing behavior
- Score and lives system
- Responsive controls (Arrow keys or WASD)
- Modern web game architecture

## Getting Started

### Prerequisites

- Node.js and npm (for development server)
- Modern web browser

### Installation

1. Install dependencies:
   ```bash
   npm install
   ```

2. Start development server:
   ```bash
   npm start
   ```

3. Open your browser to [http://localhost:8080](http://localhost:8080)

### Alternative (No Build Required)

You can also run the game directly by opening `index.html` in your browser, as it uses Phaser.js from CDN.

## How to Play

- Press SPACE to start the game
- Use arrow keys or WASD to move your blue character
- Avoid the red enemies that bounce around the screen
- Your score increases over time
- You lose a life when you touch an enemy
- Game ends when you run out of lives

## Controls

- **Arrow Keys** or **WASD**: Move player
- **Space**: Start game
- **F5**: Restart game after game over

## Game Architecture

- **Phaser.js**: Game engine handling rendering, physics, and input
- **Arcade Physics**: Simple 2D physics for movement and collisions
- **Sprite System**: Efficient rendering of game objects
- **Scene Management**: Organized game state handling

## Extending the Game

You can enhance this game by:

1. Adding sprite graphics and animations
2. Implementing sound effects and background music
3. Creating power-ups and special abilities
4. Adding particle effects
5. Implementing multiple levels
6. Creating a high score system with local storage
7. Adding mobile touch controls

## Building for Production

To create an optimized build:

```bash
npm run build
```

## Deployment

The game can be deployed to any static hosting service:

- GitHub Pages
- Netlify
- Vercel
- Firebase Hosting

Simply upload the HTML, CSS, and JavaScript files.

## Learn More

- [Phaser.js Documentation](https://phaser.io/learn)
- [HTML5 Game Development](https://developer.mozilla.org/en-US/docs/Games)
- [JavaScript Game Programming](https://eloquentjavascript.net/)
'''
        }
    
    def _get_unity_templates(self) -> Dict[str, str]:
        """Get Unity C# game templates."""
        return {
            "PlayerController.cs": '''using UnityEngine;

public class PlayerController : MonoBehaviour
{
    [Header("Movement Settings")]
    public float moveSpeed = 5f;
    public float jumpForce = 10f;
    
    [Header("Ground Check")]
    public Transform groundCheck;
    public float groundCheckRadius = 0.2f;
    public LayerMask groundLayerMask;
    
    private Rigidbody2D rb;
    private bool isGrounded;
    private float horizontalInput;
    
    void Start()
    {
        rb = GetComponent<Rigidbody2D>();
        
        if (groundCheck == null)
        {
            // Create ground check point if not assigned
            GameObject groundCheckObj = new GameObject("GroundCheck");
            groundCheckObj.transform.SetParent(transform);
            groundCheckObj.transform.localPosition = new Vector3(0, -0.5f, 0);
            groundCheck = groundCheckObj.transform;
        }
    }
    
    void Update()
    {
        // Get input
        horizontalInput = Input.GetAxisRaw("Horizontal");
        
        // Check if grounded
        isGrounded = Physics2D.OverlapCircle(groundCheck.position, groundCheckRadius, groundLayerMask);
        
        // Jump input
        if (Input.GetButtonDown("Jump") && isGrounded)
        {
            Jump();
        }
    }
    
    void FixedUpdate()
    {
        // Move player
        rb.velocity = new Vector2(horizontalInput * moveSpeed, rb.velocity.y);
    }
    
    void Jump()
    {
        rb.velocity = new Vector2(rb.velocity.x, jumpForce);
    }
    
    void OnDrawGizmosSelected()
    {
        if (groundCheck != null)
        {
            Gizmos.color = isGrounded ? Color.green : Color.red;
            Gizmos.DrawWireSphere(groundCheck.position, groundCheckRadius);
        }
    }
}
''',
            "GameManager.cs": '''using UnityEngine;
using UnityEngine.UI;
using UnityEngine.SceneManagement;

public class GameManager : MonoBehaviour
{
    [Header("UI References")]
    public Text scoreText;
    public Text livesText;
    public GameObject gameOverPanel;
    public Text finalScoreText;
    
    [Header("Game Settings")]
    public int startingLives = 3;
    
    private int score = 0;
    private int lives;
    private bool gameOver = false;
    
    public static GameManager Instance { get; private set; }
    
    void Awake()
    {
        // Singleton pattern
        if (Instance == null)
        {
            Instance = this;
            DontDestroyOnLoad(gameObject);
        }
        else
        {
            Destroy(gameObject);
        }
    }
    
    void Start()
    {
        lives = startingLives;
        UpdateUI();
        
        if (gameOverPanel != null)
            gameOverPanel.SetActive(false);
    }
    
    public void AddScore(int points)
    {
        if (gameOver) return;
        
        score += points;
        UpdateUI();
    }
    
    public void LoseLife()
    {
        if (gameOver) return;
        
        lives--;
        UpdateUI();
        
        if (lives <= 0)
        {
            GameOver();
        }
    }
    
    void GameOver()
    {
        gameOver = true;
        
        if (gameOverPanel != null)
        {
            gameOverPanel.SetActive(true);
            
            if (finalScoreText != null)
                finalScoreText.text = "Final Score: " + score;
        }
        
        // Pause the game
        Time.timeScale = 0f;
    }
    
    public void RestartGame()
    {
        Time.timeScale = 1f;
        SceneManager.LoadScene(SceneManager.GetActiveScene().name);
    }
    
    public void QuitGame()
    {
        Application.Quit();
    }
    
    void UpdateUI()
    {
        if (scoreText != null)
            scoreText.text = "Score: " + score;
        
        if (livesText != null)
            livesText.text = "Lives: " + lives;
    }
    
    public int GetScore() => score;
    public int GetLives() => lives;
    public bool IsGameOver() => gameOver;
}
''',
            "Enemy.cs": '''using UnityEngine;

public class Enemy : MonoBehaviour
{
    [Header("Movement Settings")]
    public float moveSpeed = 2f;
    public float changeDirectionTime = 2f;
    
    [Header("Boundaries")]
    public float leftBoundary = -8f;
    public float rightBoundary = 8f;
    public float topBoundary = 4f;
    public float bottomBoundary = -4f;
    
    private Vector2 moveDirection;
    private float directionTimer;
    
    void Start()
    {
        // Set random initial direction
        ChangeDirection();
    }
    
    void Update()
    {
        // Move enemy
        transform.Translate(moveDirection * moveSpeed * Time.deltaTime);
        
        // Check boundaries and bounce
        CheckBoundaries();
        
        // Change direction periodically
        directionTimer -= Time.deltaTime;
        if (directionTimer <= 0)
        {
            ChangeDirection();
        }
    }
    
    void ChangeDirection()
    {
        // Random direction
        float angle = Random.Range(0f, 360f) * Mathf.Deg2Rad;
        moveDirection = new Vector2(Mathf.Cos(angle), Mathf.Sin(angle)).normalized;
        
        // Reset timer
        directionTimer = changeDirectionTime;
    }
    
    void CheckBoundaries()
    {
        Vector3 pos = transform.position;
        bool bounced = false;
        
        // Check horizontal boundaries
        if (pos.x <= leftBoundary || pos.x >= rightBoundary)
        {
            moveDirection.x = -moveDirection.x;
            bounced = true;
        }
        
        // Check vertical boundaries
        if (pos.y <= bottomBoundary || pos.y >= topBoundary)
        {
            moveDirection.y = -moveDirection.y;
            bounced = true;
        }
        
        // Clamp position to boundaries
        pos.x = Mathf.Clamp(pos.x, leftBoundary, rightBoundary);
        pos.y = Mathf.Clamp(pos.y, bottomBoundary, topBoundary);
        transform.position = pos;
        
        // Reset direction timer if bounced
        if (bounced)
        {
            directionTimer = changeDirectionTime;
        }
    }
    
    void OnTriggerEnter2D(Collider2D other)
    {
        if (other.CompareTag("Player"))
        {
            // Player hit enemy
            if (GameManager.Instance != null)
            {
                GameManager.Instance.LoseLife();
            }
            
            // Destroy this enemy
            Destroy(gameObject);
        }
    }
}
''',
            "README.md": '''# {{PROJECT_NAME}} - Unity Game

A 2D Unity game generated by the CodeMaster Agent.

## Features

- 2D platformer mechanics
- Player movement and jumping
- Enemy AI with collision detection
- Score and lives system
- Game over screen
- Unity physics integration

## Setup Instructions

### Prerequisites

- Unity 2021.3 LTS or newer
- Basic knowledge of Unity Editor

### Project Setup

1. Create a new 2D Unity project
2. Copy the provided C# scripts to your Assets/Scripts folder
3. Set up the scene as described below

### Scene Setup

#### Player Setup
1. Create a GameObject named "Player"
2. Add a SpriteRenderer component (assign a blue square sprite)
3. Add a Rigidbody2D component
4. Add a BoxCollider2D component
5. Add the PlayerController script
6. Tag the object as "Player"

#### Enemy Setup
1. Create a GameObject named "Enemy"
2. Add a SpriteRenderer component (assign a red square sprite)
3. Add a BoxCollider2D component (set as Trigger)
4. Add the Enemy script
5. Create a prefab from this enemy
6. Place several instances in the scene

#### Ground Setup
1. Create GameObjects for ground platforms
2. Add SpriteRenderer and BoxCollider2D components
3. Set the Layer to "Ground" (create this layer)
4. Configure the PlayerController's groundLayerMask to include the Ground layer

#### UI Setup
1. Create a Canvas
2. Add Text components for Score and Lives
3. Create a Game Over panel with restart button
4. Assign UI references in GameManager

#### Game Manager Setup
1. Create an empty GameObject named "GameManager"
2. Add the GameManager script
3. Assign all UI references

### Controls

- **A/D** or **Arrow Keys**: Move left/right
- **Space** or **W**: Jump

### Game Mechanics

- Player can move and jump
- Enemies move randomly and bounce off boundaries
- Player loses a life when touching an enemy
- Game ends when all lives are lost
- Score increases over time

### Extending the Game

You can enhance this game by:

1. Adding animations for player and enemies
2. Implementing collectible items
3. Creating multiple levels
4. Adding sound effects and music
5. Implementing power-ups
6. Adding particle effects
7. Creating different enemy types

### Building the Game

1. Go to File > Build Settings
2. Add your scene to the build
3. Select your target platform
4. Click Build to create executable

### Troubleshooting

- Ensure all scripts are in the Assets/Scripts folder
- Check that all GameObject tags are set correctly
- Verify that UI references are assigned in GameManager
- Make sure the Ground layer is created and assigned

### Learn More

- [Unity Documentation](https://docs.unity3d.com/)
- [Unity Learn Platform](https://learn.unity.com/)
- [C# Programming Guide](https://docs.microsoft.com/en-us/dotnet/csharp/)
'''
        }
    
    def _get_html5_templates(self) -> Dict[str, str]:
        """Get HTML5 Canvas game templates."""
        return {
            "index.html": '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{PROJECT_NAME}} - HTML5 Game</title>
    <style>
        body {
            margin: 0;
            padding: 0;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            font-family: 'Arial', sans-serif;
        }
        
        .game-container {
            text-align: center;
            background: rgba(255, 255, 255, 0.1);
            border-radius: 20px;
            padding: 20px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
            backdrop-filter: blur(10px);
        }
        
        canvas {
            border: 3px solid #fff;
            border-radius: 10px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
        }
        
        .game-info {
            color: white;
            margin-top: 15px;
            font-size: 18px;
        }
        
        .controls {
            color: rgba(255, 255, 255, 0.8);
            margin-top: 10px;
            font-size: 14px;
        }
        
        h1 {
            color: white;
            margin-bottom: 20px;
            text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);
        }
    </style>
</head>
<body>
    <div class="game-container">
        <h1>{{PROJECT_NAME}}</h1>
        <canvas id="gameCanvas" width="800" height="600"></canvas>
        <div class="game-info">
            <div>Score: <span id="score">0</span> | Lives: <span id="lives">3</span></div>
        </div>
        <div class="controls">
            Use WASD or Arrow Keys to move • Avoid red enemies • Press SPACE to start/restart
        </div>
    </div>
    
    <script src="game.js"></script>
</body>
</html>''',
            "game.js": '''// Game canvas and context
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');

// Game state
const gameState = {
    MENU: 0,
    PLAYING: 1,
    GAME_OVER: 2
};

let currentState = gameState.MENU;
let score = 0;
let lives = 3;
let gameStarted = false;

// Game objects
const player = {
    x: canvas.width / 2,
    y: canvas.height / 2,
    width: 30,
    height: 30,
    speed: 5,
    color: '#3498db'
};

const enemies = [];
const keys = {};

// Initialize enemies
function createEnemy() {
    return {
        x: Math.random() * (canvas.width - 20),
        y: Math.random() * (canvas.height - 20),
        width: 20,
        height: 20,
        speedX: (Math.random() - 0.5) * 4,
        speedY: (Math.random() - 0.5) * 4,
        color: '#e74c3c'
    };
}

// Initialize game
function initGame() {
    enemies.length = 0;
    for (let i = 0; i < 5; i++) {
        enemies.push(createEnemy());
    }
    
    player.x = canvas.width / 2;
    player.y = canvas.height / 2;
    score = 0;
    lives = 3;
    currentState = gameState.PLAYING;
    gameStarted = true;
    
    updateUI();
}

// Input handling
document.addEventListener('keydown', (e) => {
    keys[e.code] = true;
    
    if (e.code === 'Space') {
        e.preventDefault();
        if (currentState === gameState.MENU || currentState === gameState.GAME_OVER) {
            initGame();
        }
    }
});

document.addEventListener('keyup', (e) => {
    keys[e.code] = false;
});

// Update game logic
function update() {
    if (currentState !== gameState.PLAYING) return;
    
    // Player movement
    if (keys['ArrowLeft'] || keys['KeyA']) {
        player.x = Math.max(0, player.x - player.speed);
    }
    if (keys['ArrowRight'] || keys['KeyD']) {
        player.x = Math.min(canvas.width - player.width, player.x + player.speed);
    }
    if (keys['ArrowUp'] || keys['KeyW']) {
        player.y = Math.max(0, player.y - player.speed);
    }
    if (keys['ArrowDown'] || keys['KeyS']) {
        player.y = Math.min(canvas.height - player.height, player.y + player.speed);
    }
    
    // Update enemies
    enemies.forEach(enemy => {
        enemy.x += enemy.speedX;
        enemy.y += enemy.speedY;
        
        // Bounce off walls
        if (enemy.x <= 0 || enemy.x >= canvas.width - enemy.width) {
            enemy.speedX = -enemy.speedX;
        }
        if (enemy.y <= 0 || enemy.y >= canvas.height - enemy.height) {
            enemy.speedY = -enemy.speedY;
        }
        
        // Keep enemies in bounds
        enemy.x = Math.max(0, Math.min(canvas.width - enemy.width, enemy.x));
        enemy.y = Math.max(0, Math.min(canvas.height - enemy.height, enemy.y));
        
        // Check collision with player
        if (checkCollision(player, enemy)) {
            lives--;
            updateUI();
            
            // Remove this enemy and create a new one
            const index = enemies.indexOf(enemy);
            enemies.splice(index, 1);
            enemies.push(createEnemy());
            
            if (lives <= 0) {
                currentState = gameState.GAME_OVER;
            }
        }
    });
    
    // Increase score
    score++;
    updateUI();
    
    // Occasionally add new enemies
    if (Math.random() < 0.001 && enemies.length < 10) {
        enemies.push(createEnemy());
    }
}

// Collision detection
function checkCollision(rect1, rect2) {
    return rect1.x < rect2.x + rect2.width &&
           rect1.x + rect1.width > rect2.x &&
           rect1.y < rect2.y + rect2.height &&
           rect1.y + rect1.height > rect2.y;
}

// Render game
function render() {
    // Clear canvas
    ctx.fillStyle = '#2c3e50';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    if (currentState === gameState.MENU) {
        renderMenu();
    } else if (currentState === gameState.PLAYING) {
        renderGame();
    } else if (currentState === gameState.GAME_OVER) {
        renderGameOver();
    }
}

function renderMenu() {
    ctx.fillStyle = '#ffffff';
    ctx.font = '48px Arial';
    ctx.textAlign = 'center';
    ctx.fillText('{{PROJECT_NAME}}', canvas.width / 2, canvas.height / 2 - 50);
    
    ctx.font = '24px Arial';
    ctx.fillText('Press SPACE to start', canvas.width / 2, canvas.height / 2 + 20);
    
    ctx.font = '18px Arial';
    ctx.fillText('Use WASD or Arrow Keys to move', canvas.width / 2, canvas.height / 2 + 60);
    ctx.fillText('Avoid the red enemies!', canvas.width / 2, canvas.height / 2 + 85);
}

function renderGame() {
    // Draw player
    ctx.fillStyle = player.color;
    ctx.fillRect(player.x, player.y, player.width, player.height);
    
    // Draw enemies
    enemies.forEach(enemy => {
        ctx.fillStyle = enemy.color;
        ctx.fillRect(enemy.x, enemy.y, enemy.width, enemy.height);
    });
    
    // Draw UI overlay
    ctx.fillStyle = 'rgba(0, 0, 0, 0.5)';
    ctx.fillRect(0, 0, canvas.width, 40);
    
    ctx.fillStyle = '#ffffff';
    ctx.font = '20px Arial';
    ctx.textAlign = 'left';
    ctx.fillText(`Score: ${score}`, 10, 25);
    ctx.fillText(`Lives: ${lives}`, 150, 25);
}

function renderGameOver() {
    // Draw game objects faded
    ctx.globalAlpha = 0.3;
    renderGame();
    ctx.globalAlpha = 1.0;
    
    // Draw game over overlay
    ctx.fillStyle = 'rgba(0, 0, 0, 0.8)';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    ctx.fillStyle = '#e74c3c';
    ctx.font = '48px Arial';
    ctx.textAlign = 'center';
    ctx.fillText('GAME OVER', canvas.width / 2, canvas.height / 2 - 50);
    
    ctx.fillStyle = '#ffffff';
    ctx.font = '24px Arial';
    ctx.fillText(`Final Score: ${score}`, canvas.width / 2, canvas.height / 2);
    
    ctx.font = '20px Arial';
    ctx.fillText('Press SPACE to restart', canvas.width / 2, canvas.height / 2 + 50);
}

// Update UI elements
function updateUI() {
    document.getElementById('score').textContent = score;
    document.getElementById('lives').textContent = lives;
}

// Game loop
function gameLoop() {
    update();
    render();
    requestAnimationFrame(gameLoop);
}

// Start the game
gameLoop();
''',
            "README.md": '''# {{PROJECT_NAME}} - HTML5 Canvas Game

A simple browser-based 2D game built with HTML5 Canvas and JavaScript, generated by the CodeMaster Agent.

## Features

- Pure HTML5 Canvas rendering
- Smooth player movement
- Enemy AI with bouncing physics
- Score and lives system
- Game states (Menu, Playing, Game Over)
- Responsive keyboard controls
- Modern CSS styling with glassmorphism effects

## Getting Started

### Prerequisites

- Modern web browser (Chrome, Firefox, Safari, Edge)
- No additional dependencies required!

### Running the Game

1. **Simple Method**: Just open `index.html` in your web browser

2. **Local Server Method** (recommended for development):
   ```bash
   # Using Python 3
   python -m http.server 8000
   
   # Using Python 2
   python -m SimpleHTTPServer 8000
   
   # Using Node.js (if you have live-server installed)
   npx live-server
   ```
   
   Then open [http://localhost:8000](http://localhost:8000)

## How to Play

- Press **SPACE** to start the game
- Use **WASD** or **Arrow Keys** to move your blue character
- Avoid the red enemies that bounce around the screen
- Your score increases over time
- You lose a life when you touch an enemy
- Game ends when you run out of lives
- Press **SPACE** to restart after game over

## Controls

- **WASD** or **Arrow Keys**: Move player
- **Space**: Start game / Restart after game over

## Game Architecture

### Core Components

- **Game Loop**: Uses `requestAnimationFrame` for smooth 60fps rendering
- **State Management**: Menu, Playing, and Game Over states
- **Collision Detection**: AABB (Axis-Aligned Bounding Box) collision system
- **Input Handling**: Keyboard event listeners with key state tracking
- **Canvas Rendering**: 2D context with efficient drawing operations

### Code Structure

- `index.html`: Game container and styling
- `game.js`: Complete game logic including:
  - Player movement and physics
  - Enemy AI and collision detection
  - Game state management
  - Rendering system
  - Input handling

## Customization

### Easy Modifications

1. **Change Colors**: Modify the `color` properties in player and enemy objects
2. **Adjust Speed**: Change `player.speed` and enemy `speedX`/`speedY` values
3. **Game Difficulty**: Modify enemy spawn rate and count
4. **Canvas Size**: Update width/height in HTML and adjust game boundaries

### Advanced Features to Add

1. **Sound Effects**: Add Web Audio API for game sounds
2. **Particle Effects**: Create explosion or trail effects
3. **Power-ups**: Add collectible items with special abilities
4. **Multiple Levels**: Implement level progression system
5. **High Scores**: Use localStorage to save best scores
6. **Mobile Support**: Add touch controls for mobile devices
7. **Animations**: Add sprite animations for characters

## Performance Optimization

- Uses efficient canvas clearing and redrawing
- Minimal object creation during gameplay
- Optimized collision detection
- Smooth animation with requestAnimationFrame

## Browser Compatibility

- ✅ Chrome 60+
- ✅ Firefox 55+
- ✅ Safari 12+
- ✅ Edge 79+
- ✅ Mobile browsers (iOS Safari, Chrome Mobile)

## Deployment

This game can be deployed to any static hosting service:

- **GitHub Pages**: Push to a repository and enable Pages
- **Netlify**: Drag and drop the files to Netlify
- **Vercel**: Deploy with a single command
- **Firebase Hosting**: Use Firebase CLI to deploy

## Learn More

- [HTML5 Canvas Tutorial](https://developer.mozilla.org/en-US/docs/Web/API/Canvas_API/Tutorial)
- [JavaScript Game Development](https://developer.mozilla.org/en-US/docs/Games)
- [Web Game Performance](https://developer.mozilla.org/en-US/docs/Games/Techniques/Efficient_animation_for_web_games)
- [Canvas Optimization](https://developer.mozilla.org/en-US/docs/Web/API/Canvas_API/Tutorial/Optimizing_canvas)
'''
        }
    
    def generate_game_app(self, framework: str, project_name: str, output_dir: str) -> Dict[str, str]:
        """Generate a complete game application."""
        framework = framework.lower()
        
        if framework not in self.supported_frameworks:
            raise ValueError(f"Unsupported framework: {framework}. Supported: {list(self.supported_frameworks.keys())}")
        
        # Get templates for the specified framework
        if framework == 'pygame':
            templates = self._get_pygame_templates()
        elif framework == 'phaser':
            templates = self._get_phaser_templates()
        elif framework == 'unity':
            templates = self._get_unity_templates()
        elif framework == 'html5':
            templates = self._get_html5_templates()
        else:
            raise ValueError(f"Framework {framework} not implemented")
        
        # Create output directory structure
        import os
        os.makedirs(output_dir, exist_ok=True)
        
        # Write all template files
        generated_files = {}
        for filename, content in templates.items():
            file_path = os.path.join(output_dir, filename)
            
            # Create subdirectories if needed
            file_dir = os.path.dirname(file_path)
            if file_dir and file_dir != output_dir:
                os.makedirs(file_dir, exist_ok=True)
            
            # Replace project name placeholder
            content = content.replace('{{PROJECT_NAME}}', project_name)
            
            # Write file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            generated_files[filename] = file_path
        
        return generated_files
    
    def get_framework_info(self, framework: str) -> Dict[str, any]:
        """Get information about a specific framework."""
        framework = framework.lower()
        return self.supported_frameworks.get(framework, {})
    
    def list_supported_frameworks(self) -> List[str]:
        """List all supported frameworks."""
        return list(self.supported_frameworks.keys())
    
    def get_project_structure(self, framework: str) -> List[str]:
        """Get the file structure that will be generated for a framework."""
        framework = framework.lower()
        
        if framework == 'pygame':
            templates = self._get_pygame_templates()
        elif framework == 'phaser':
            templates = self._get_phaser_templates()
        elif framework == 'unity':
            templates = self._get_unity_templates()
        elif framework == 'html5':
            templates = self._get_html5_templates()
        else:
            return []
        
        return list(templates.keys())
    
    # Required abstract methods from ICodeGenerator
    def generate_code(self, request: CodeGenerationRequest) -> CodeGenerationResult:
        """Generate code based on the request."""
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
                generated_files = self.generate_game_app(
                    framework=framework,
                    project_name=project_name,
                    output_dir=temp_dir
                )
                
                # Read generated files
                files_content = {}
                for filename, file_path in generated_files.items():
                    with open(file_path, 'r', encoding='utf-8') as f:
                        files_content[filename] = f.read()
                
                return CodeGenerationResult(
                    success=True,
                    files=files_content,
                    metadata={
                        'framework': framework,
                        'project_name': project_name,
                        'language': self.frameworks[framework].language.value,
                        'dependencies': self.frameworks[framework].dependencies,
                        'build_config': self.frameworks[framework].build_config
                    }
                )
        
        except Exception as e:
            self.logger.error(f"Error generating game code: {str(e)}")
            return CodeGenerationResult(
                success=False,
                error=str(e)
            )
    
    def supports_project_type(self, project_type: ProjectType) -> bool:
        """Check if this generator supports the given project type."""
        return project_type == ProjectType.GAME
    
    def supports_language(self, language: Language) -> bool:
        """Check if this generator supports the given language."""
        supported_languages = {framework.language for framework in self.frameworks.values()}
        return language in supported_languages
    
    def _detect_game_framework(self, prompt: str) -> str:
        """Detect game framework from user prompt."""
        prompt_lower = prompt.lower()
        
        # Framework detection keywords
        framework_keywords = {
            'pygame': ['pygame', 'python game', 'python 2d'],
            'phaser': ['phaser', 'phaser.js', 'javascript game', 'html5 game', 'browser game'],
            'unity': ['unity', 'unity3d', 'c# game', 'csharp game'],
            'html5': ['html5', 'canvas game', 'vanilla javascript', 'simple game']
        }
        
        # Check for explicit framework mentions
        for framework, keywords in framework_keywords.items():
            if any(keyword in prompt_lower for keyword in keywords):
                return framework
        
        # Default fallback based on language hints
        if any(lang in prompt_lower for lang in ['python', 'py']):
            return 'pygame'
        elif any(lang in prompt_lower for lang in ['javascript', 'js', 'web']):
            return 'phaser'
        elif any(lang in prompt_lower for lang in ['c#', 'csharp', 'unity']):
            return 'unity'
        
        # Default to HTML5 for simplicity
        return 'html5'
    
    def _extract_project_name(self, prompt: str) -> Optional[str]:
        """Extract project name from user prompt."""
        import re
        
        # Look for patterns like "create a game called X" or "build X game"
        patterns = [
            r'(?:create|build|make).*?(?:game|app).*?(?:called|named)\s+["\']?([\w\s-]+)["\']?',
            r'["\']([\w\s-]+)["\'].*?(?:game|app)',
            r'(?:game|app).*?["\']([\w\s-]+)["\']',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, prompt, re.IGNORECASE)
            if match:
                name = match.group(1).strip()
                # Clean up the name
                name = re.sub(r'[^\w\s-]', '', name)
                name = re.sub(r'\s+', '-', name)
                return name.lower()
        
        return None


# Example usage
if __name__ == "__main__":
    generator = GameApplicationGenerator()
    
    # List supported frameworks
    print("Supported frameworks:", generator.list_supported_frameworks())
    
    # Generate a Pygame game
    request = CodeGenerationRequest(
        prompt="Create a simple pygame game called 'Space Adventure'",
        project_type=ProjectType.GAME,
        language=Language.PYTHON
    )
    
    result = generator.generate_code(request)
    if result.success:
        print(f"Generated {len(result.files)} files")
        print(f"Framework: {result.metadata['framework']}")
        print(f"Project: {result.metadata['project_name']}")
    else:
        print(f"Error: {result.error}")
    
    # Get framework info
    print("\nPygame info:", generator.get_framework_info('pygame'))
    
    # Get project structure
    print("\nHTML5 structure:", generator.get_project_structure('html5'))