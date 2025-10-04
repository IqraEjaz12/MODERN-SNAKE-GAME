import pygame
import random
import sys
import math
import json
import os
from enum import Enum

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Colors (Modern palette)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (76, 175, 80)
DARK_GREEN = (56, 142, 60)
RED = (244, 67, 54)
BLUE = (33, 150, 243)
ORANGE = (255, 152, 0)
PURPLE = (156, 39, 176)
GRAY = (158, 158, 158)
LIGHT_GRAY = (245, 245, 245)
DARK_GRAY = (66, 66, 66)

# Game states
class GameState(Enum):
    MENU = 1
    PLAYING = 2
    PAUSED = 3
    GAME_OVER = 4
    LEVEL_COMPLETE = 5
    SAVE_MENU = 6
    PROFILE_MENU = 7
    LEVEL_SELECT = 8
    CREATE_PROFILE = 9

# Direction vectors
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

class Particle:
    def __init__(self, x, y, color, velocity_x, velocity_y, life):
        self.x = x
        self.y = y
        self.color = color
        self.velocity_x = velocity_x
        self.velocity_y = velocity_y
        self.life = life
        self.max_life = life
    
    def update(self):
        self.x += self.velocity_x
        self.y += self.velocity_y
        self.life -= 1
        self.velocity_y += 0.2  # gravity
    
    def draw(self, screen):
        alpha = int(255 * (self.life / self.max_life))
        color = (*self.color, alpha)
        pygame.draw.circle(screen, self.color[:3], (int(self.x), int(self.y)), 3)

class ParticleSystem:
    def __init__(self):
        self.particles = []
    
    def add_explosion(self, x, y, color):
        for _ in range(15):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 8)
            velocity_x = math.cos(angle) * speed
            velocity_y = math.sin(angle) * speed
            life = random.randint(30, 60)
            self.particles.append(Particle(x, y, color, velocity_x, velocity_y, life))
    
    def update(self):
        self.particles = [p for p in self.particles if p.life > 0]
        for particle in self.particles:
            particle.update()
    
    def draw(self, screen):
        for particle in self.particles:
            particle.draw(screen)

class Snake:
    def __init__(self, x, y):
        self.body = [(x, y)]
        self.direction = RIGHT
        self.grow_pending = False
        self.speed = 8  # FPS for snake movement
        self.color_pulse = 0
        self.scale_factor = 1.0
    
    def move(self):
        head_x, head_y = self.body[0]
        new_head = (head_x + self.direction[0], head_y + self.direction[1])
        self.body.insert(0, new_head)
        
        if not self.grow_pending:
            self.body.pop()
        else:
            self.grow_pending = False
        
        # Update animation variables
        self.color_pulse += 0.2
    
    def grow(self):
        self.grow_pending = True
    
    def change_direction(self, new_direction):
        # Prevent reverse direction
        if (new_direction[0] * -1, new_direction[1] * -1) != self.direction:
            self.direction = new_direction
    
    def check_collision(self, obstacles=None):
        head_x, head_y = self.body[0]
        
        # Wall collision
        if (head_x < 0 or head_x >= GRID_WIDTH or 
            head_y < 0 or head_y >= GRID_HEIGHT):
            return True
        
        # Self collision
        if (head_x, head_y) in self.body[1:]:
            return True
        
        # Obstacle collision
        if obstacles:
            for obstacle in obstacles:
                if (head_x, head_y) == obstacle:
                    return True
        
        return False
    
    def draw(self, screen, offset_x=0, offset_y=0):
        for i, segment in enumerate(self.body):
            x = segment[0] * GRID_SIZE + offset_x
            y = segment[1] * GRID_SIZE + offset_y
            
            # Calculate gradient color based on position and pulse
            pulse_factor = math.sin(self.color_pulse + i * 0.5) * 0.3 + 0.7
            
            if i == 0:  # Head - Modern realistic design
                # Main head body with gradient
                head_color = (
                    int(76 * pulse_factor),
                    int(175 * pulse_factor),
                    int(80 * pulse_factor)
                )
                
                # Draw head shadow for depth
                pygame.draw.rect(screen, (20, 50, 20), 
                               (x + 3, y + 3, GRID_SIZE - 4, GRID_SIZE - 4))
                
                # Main head
                pygame.draw.rect(screen, head_color, 
                               (x + 2, y + 2, GRID_SIZE - 4, GRID_SIZE - 4))
                
                # Head highlight
                highlight_color = (
                    min(255, int(120 * pulse_factor)),
                    min(255, int(220 * pulse_factor)),
                    min(255, int(120 * pulse_factor))
                )
                pygame.draw.rect(screen, highlight_color, 
                               (x + 3, y + 3, GRID_SIZE - 8, 4))
                
                # Draw realistic eyes based on direction
                eye_size = 3
                pupil_size = 2
                if self.direction == RIGHT:
                    eye1_x, eye1_y = x + GRID_SIZE - 8, y + 6
                    eye2_x, eye2_y = x + GRID_SIZE - 8, y + GRID_SIZE - 6
                elif self.direction == LEFT:
                    eye1_x, eye1_y = x + 8, y + 6
                    eye2_x, eye2_y = x + 8, y + GRID_SIZE - 6
                elif self.direction == UP:
                    eye1_x, eye1_y = x + 6, y + 8
                    eye2_x, eye2_y = x + GRID_SIZE - 6, y + 8
                else:  # DOWN
                    eye1_x, eye1_y = x + 6, y + GRID_SIZE - 8
                    eye2_x, eye2_y = x + GRID_SIZE - 6, y + GRID_SIZE - 8
                
                # Eye whites
                pygame.draw.circle(screen, WHITE, (eye1_x, eye1_y), eye_size)
                pygame.draw.circle(screen, WHITE, (eye2_x, eye2_y), eye_size)
                
                # Pupils
                pygame.draw.circle(screen, BLACK, (eye1_x, eye1_y), pupil_size)
                pygame.draw.circle(screen, BLACK, (eye2_x, eye2_y), pupil_size)
                
                # Eye reflections
                pygame.draw.circle(screen, WHITE, (eye1_x + 1, eye1_y - 1), 1)
                pygame.draw.circle(screen, WHITE, (eye2_x + 1, eye2_y - 1), 1)
                
            else:  # Body segments - Modern gradient design
                # Calculate segment color based on position
                segment_fade = 1.0 - (i * 0.05)  # Fade towards tail
                segment_fade = max(0.3, segment_fade)
                
                body_color = (
                    int(56 * pulse_factor * segment_fade),
                    int(142 * pulse_factor * segment_fade),
                    int(60 * pulse_factor * segment_fade)
                )
                
                # Draw segment shadow
                pygame.draw.rect(screen, (15, 40, 15), 
                               (x + 2, y + 2, GRID_SIZE - 3, GRID_SIZE - 3))
                
                # Main body segment
                pygame.draw.rect(screen, body_color, 
                               (x + 1, y + 1, GRID_SIZE - 2, GRID_SIZE - 2))
                
                # Segment highlight
                highlight_color = (
                    min(255, int(80 * pulse_factor * segment_fade)),
                    min(255, int(180 * pulse_factor * segment_fade)),
                    min(255, int(80 * pulse_factor * segment_fade))
                )
                pygame.draw.rect(screen, highlight_color, 
                               (x + 2, y + 2, GRID_SIZE - 6, 3))
                
                # Add subtle pattern for realism
                if i % 2 == 0:
                    pattern_color = (
                        int(body_color[0] * 0.8),
                        int(body_color[1] * 0.8),
                        int(body_color[2] * 0.8)
                    )
                    pygame.draw.rect(screen, pattern_color, 
                                   (x + 3, y + GRID_SIZE - 5, GRID_SIZE - 6, 2))

class Food:
    def __init__(self, x, y, food_type="normal"):
        self.x = x
        self.y = y
        self.type = food_type
        self.pulse = 0
        self.rotation = 0
        self.glow_intensity = 0
        self.life_timer = 0  # For temporary foods
    
    def update(self):
        self.pulse += 0.15
        self.rotation += 0.1
        self.glow_intensity = math.sin(self.pulse * 2) * 0.5 + 0.5
        
        # Some foods have limited life
        if self.type in ["speed_boost", "invincible", "magnet"]:
            self.life_timer += 1
            if self.life_timer > 600:  # 10 seconds at 60 FPS
                return False  # Food expired
        return True
    
    def draw(self, screen, offset_x=0, offset_y=0):
        x = self.x * GRID_SIZE + offset_x
        y = self.y * GRID_SIZE + offset_y
        center_x = x + GRID_SIZE // 2
        center_y = y + GRID_SIZE // 2
        
        pulse_size = int(2 * math.sin(self.pulse))
        glow_alpha = int(50 * self.glow_intensity)
        
        if self.type == "normal":
            # Enhanced apple design
            # Shadow
            pygame.draw.circle(screen, (100, 20, 20), 
                             (center_x + 1, center_y + 1), 
                             GRID_SIZE // 2 - 1 + pulse_size)
            # Main body
            pygame.draw.circle(screen, RED, 
                             (center_x, center_y), 
                             GRID_SIZE // 2 - 2 + pulse_size)
            # Highlight
            pygame.draw.circle(screen, (255, 100, 100), 
                             (center_x - 3, center_y - 3), 
                             4)
            # Stem
            pygame.draw.line(screen, (139, 69, 19), 
                           (center_x, center_y - 6), 
                           (center_x, center_y - 8), 3)
            
        elif self.type == "golden":
            # Golden apple with glow
            glow_color = (255, 215, 0, glow_alpha)
            # Outer glow
            for i in range(3):
                pygame.draw.circle(screen, (255, 215, 0), 
                                 (center_x, center_y), 
                                 GRID_SIZE // 2 + i + pulse_size)
            # Main body
            pygame.draw.circle(screen, ORANGE, 
                             (center_x, center_y), 
                             GRID_SIZE // 2 - 1 + pulse_size)
            # Sparkles
            for angle in range(0, 360, 45):
                sparkle_x = center_x + int(8 * math.cos(math.radians(angle + self.rotation)))
                sparkle_y = center_y + int(8 * math.sin(math.radians(angle + self.rotation)))
                pygame.draw.circle(screen, WHITE, (sparkle_x, sparkle_y), 1)
                
        elif self.type == "power_up":
            # Diamond shape with rotation
            points = []
            for i in range(4):
                angle = math.radians(i * 90 + self.rotation * 57.3)
                px = center_x + int(6 * math.cos(angle))
                py = center_y + int(6 * math.sin(angle))
                points.append((px, py))
            pygame.draw.polygon(screen, PURPLE, points)
            # Inner glow
            inner_points = []
            for i in range(4):
                angle = math.radians(i * 90 + self.rotation * 57.3)
                px = center_x + int(3 * math.cos(angle))
                py = center_y + int(3 * math.sin(angle))
                inner_points.append((px, py))
            pygame.draw.polygon(screen, (200, 100, 255), inner_points)
            
        elif self.type == "speed_boost":
            # Lightning bolt
            bolt_color = (0, 255, 255)
            # Glow effect
            pygame.draw.circle(screen, (0, 200, 200), 
                             (center_x, center_y), 
                             GRID_SIZE // 2 + pulse_size)
            # Lightning shape
            points = [
                (center_x - 2, center_y - 6),
                (center_x + 2, center_y - 2),
                (center_x - 1, center_y + 2),
                (center_x + 3, center_y + 6),
                (center_x + 1, center_y + 2),
                (center_x - 2, center_y - 2)
            ]
            pygame.draw.polygon(screen, bolt_color, points)
            
        elif self.type == "invincible":
            # Shield with cross
            shield_color = (255, 255, 0)
            # Outer ring
            pygame.draw.circle(screen, shield_color, 
                             (center_x, center_y), 
                             GRID_SIZE // 2 - 1 + pulse_size, 2)
            # Cross
            pygame.draw.line(screen, shield_color, 
                           (center_x - 4, center_y), 
                           (center_x + 4, center_y), 3)
            pygame.draw.line(screen, shield_color, 
                           (center_x, center_y - 4), 
                           (center_x, center_y + 4), 3)
            
        elif self.type == "magnet":
            # Magnet design
            magnet_color = (255, 100, 100)
            # Magnet body
            pygame.draw.rect(screen, magnet_color, 
                           (center_x - 4, center_y - 6, 8, 12))
            # Magnet poles
            pygame.draw.circle(screen, (100, 100, 100), 
                             (center_x - 2, center_y - 3), 1)
            pygame.draw.circle(screen, (200, 200, 200), 
                             (center_x + 2, center_y + 3), 1)
            # Magnetic field lines
            for i in range(3):
                angle = self.rotation + i * 120
                end_x = center_x + int(6 * math.cos(math.radians(angle)))
                end_y = center_y + int(6 * math.sin(math.radians(angle)))
                pygame.draw.line(screen, magnet_color, 
                               (center_x, center_y), 
                               (end_x, end_y), 1)
                
        elif self.type == "multiplier":
            # X symbol for multiplier
            mult_color = (255, 165, 0)
            # Glow
            pygame.draw.circle(screen, (255, 200, 100), 
                             (center_x, center_y), 
                             GRID_SIZE // 2 + pulse_size)
            # X shape
            pygame.draw.line(screen, mult_color, 
                           (center_x - 5, center_y - 5), 
                           (center_x + 5, center_y + 5), 3)
            pygame.draw.line(screen, mult_color, 
                           (center_x + 5, center_y - 5), 
                           (center_x - 5, center_y + 5), 3)
            
        elif self.type == "slow_motion":
            # Clock symbol
            clock_color = (100, 255, 100)
            # Clock face
            pygame.draw.circle(screen, clock_color, 
                             (center_x, center_y), 
                             GRID_SIZE // 2 - 1 + pulse_size, 2)
            # Clock hands
            hour_angle = math.radians(self.rotation * 30)
            minute_angle = math.radians(self.rotation * 360)
            pygame.draw.line(screen, clock_color, 
                           (center_x, center_y), 
                           (center_x + int(3 * math.cos(hour_angle)), 
                            center_y + int(3 * math.sin(hour_angle))), 2)
            pygame.draw.line(screen, clock_color, 
                           (center_x, center_y), 
                           (center_x + int(5 * math.cos(minute_angle)), 
                            center_y + int(5 * math.sin(minute_angle))), 1)

class UserProfile:
    def __init__(self, name):
        self.name = name
        self.high_score = 0
        self.unlocked_levels = [1]  # Start with level 1 unlocked
        self.current_level = 1
        self.total_score = 0
        self.games_played = 0
        self.levels_completed = 0
    
    def unlock_level(self, level_num):
        if level_num not in self.unlocked_levels:
            self.unlocked_levels.append(level_num)
            self.unlocked_levels.sort()
    
    def complete_level(self, level_num, score):
        if level_num not in self.unlocked_levels:
            print(f"Level {level_num} is not unlocked, cannot complete!")
            return False
        
        self.levels_completed += 1
        self.total_score += score
        if score > self.high_score:
            self.high_score = score
        
        # Unlock next level
        next_level = level_num + 1
        if next_level <= 10:  # Maximum 10 levels
            if next_level not in self.unlocked_levels:
                self.unlock_level(next_level)
                print(f"Level {next_level} unlocked!")  # Debug message
            else:
                print(f"Level {next_level} was already unlocked!")
        
        return True
    
    def to_dict(self):
        return {
            'name': self.name,
            'high_score': self.high_score,
            'unlocked_levels': self.unlocked_levels,
            'current_level': self.current_level,
            'total_score': self.total_score,
            'games_played': self.games_played,
            'levels_completed': self.levels_completed
        }
    
    @classmethod
    def from_dict(cls, data):
        profile = cls(data['name'])
        profile.high_score = data.get('high_score', 0)
        profile.unlocked_levels = data.get('unlocked_levels', [1])
        profile.current_level = data.get('current_level', 1)
        profile.total_score = data.get('total_score', 0)
        profile.games_played = data.get('games_played', 0)
        profile.levels_completed = data.get('levels_completed', 0)
        return profile

class Level:
    def __init__(self, level_num):
        self.level_num = level_num
        self.obstacles = []
        self.target_score = 100 + (level_num - 1) * 50
        self.food_types = ["normal"]
        self.snake_speed = 8  # Base speed
        self.special_features = []
        self.environmental_effect = None
        self.power_up_chance = 0.1  # 10% chance for power-ups
        
        # Generate obstacles based on level
        self._generate_obstacles()
        
        # Set level-specific features
        self._set_level_features()
    
    def _set_level_features(self):
        """Set unique features for each level"""
        if self.level_num == 1:
            # Tutorial level - basic features
            self.snake_speed = 6
            self.food_types = ["normal"]
            self.power_up_chance = 0
            
        elif self.level_num == 2:
            # Speed increase
            self.snake_speed = 7
            self.food_types = ["normal", "golden"]
            self.power_up_chance = 0.05
            
        elif self.level_num == 3:
            # Golden apples introduced
            self.snake_speed = 8
            self.food_types = ["normal", "golden"]
            self.power_up_chance = 0.1
            self.special_features = ["moving_obstacles"]
            
        elif self.level_num == 4:
            # Power-ups introduced
            self.snake_speed = 9
            self.food_types = ["normal", "golden", "power_up"]
            self.power_up_chance = 0.15
            self.special_features = ["speed_boost_food"]
            
        elif self.level_num == 5:
            # Faster gameplay
            self.snake_speed = 10
            self.food_types = ["normal", "golden", "power_up", "speed_boost"]
            self.power_up_chance = 0.2
            self.special_features = ["invincible_food"]
            
        elif self.level_num == 6:
            # Advanced power-ups
            self.snake_speed = 11
            self.food_types = ["normal", "golden", "power_up", "speed_boost", "invincible"]
            self.power_up_chance = 0.25
            self.special_features = ["magnet_food", "multiplier_food"]
            
        elif self.level_num == 7:
            # Master level features
            self.snake_speed = 12
            self.food_types = ["normal", "golden", "power_up", "speed_boost", "invincible", "magnet"]
            self.power_up_chance = 0.3
            self.special_features = ["slow_motion", "moving_obstacles"]
            
        elif self.level_num == 8:
            # Expert level
            self.snake_speed = 13
            self.food_types = ["normal", "golden", "power_up", "speed_boost", "invincible", "magnet", "multiplier"]
            self.power_up_chance = 0.35
            self.special_features = ["teleport_obstacles", "time_pressure"]
            
        elif self.level_num == 9:
            # Master level
            self.snake_speed = 14
            self.food_types = ["normal", "golden", "power_up", "speed_boost", "invincible", "magnet", "multiplier", "slow_motion"]
            self.power_up_chance = 0.4
            self.special_features = ["dynamic_obstacles", "bonus_multiplier"]
            
        elif self.level_num == 10:
            # Ultimate challenge
            self.snake_speed = 15
            self.food_types = ["normal", "golden", "power_up", "speed_boost", "invincible", "magnet", "multiplier", "slow_motion"]
            self.power_up_chance = 0.5
            self.special_features = ["all_features", "ultimate_challenge"]
            self.environmental_effect = "rainbow"
    
    def _generate_obstacles(self):
        if self.level_num == 1:
            # No obstacles for level 1
            return
        elif self.level_num == 2:
            # Simple horizontal obstacles with multiple gaps for playability
            center_y = GRID_HEIGHT // 2
            for x in range(GRID_WIDTH):
                # Create gaps at regular intervals to ensure playability
                # Also create a larger gap around the center starting area
                if (x % 8 not in [3, 4] and 
                    not (GRID_WIDTH//2 - 3 <= x <= GRID_WIDTH//2 + 3)):  # Larger gap around center
                    self.obstacles.append((x, center_y))
        elif self.level_num == 3:
            # Cross pattern
            center_x, center_y = GRID_WIDTH // 2, GRID_HEIGHT // 2
            for i in range(5):
                self.obstacles.append((center_x - 2 + i, center_y))
                self.obstacles.append((center_x, center_y - 2 + i))
        elif self.level_num == 4:
            # L-shaped obstacles
            for i in range(8):
                self.obstacles.append((5, 5 + i))
                self.obstacles.append((5 + i, 5))
            for i in range(8):
                self.obstacles.append((GRID_WIDTH - 6, GRID_HEIGHT - 6 - i))
                self.obstacles.append((GRID_WIDTH - 6 - i, GRID_HEIGHT - 6))
        elif self.level_num == 5:
            # Maze-like pattern
            for x in range(2, GRID_WIDTH - 2, 4):
                for y in range(2, GRID_HEIGHT - 2, 4):
                    self.obstacles.append((x, y))
                    self.obstacles.append((x + 1, y))
                    self.obstacles.append((x, y + 1))
        elif self.level_num == 6:
            # Spiral pattern
            center_x, center_y = GRID_WIDTH // 2, GRID_HEIGHT // 2
            for i in range(1, 8):
                self.obstacles.append((center_x + i, center_y + i))
                self.obstacles.append((center_x - i, center_y + i))
                self.obstacles.append((center_x + i, center_y - i))
                self.obstacles.append((center_x - i, center_y - i))
        elif self.level_num == 7:
            # Checkerboard pattern
            for x in range(2, GRID_WIDTH - 2, 2):
                for y in range(2, GRID_HEIGHT - 2, 2):
                    if (x + y) % 4 == 0:
                        self.obstacles.append((x, y))
                        self.obstacles.append((x + 1, y))
                        self.obstacles.append((x, y + 1))
                        self.obstacles.append((x + 1, y + 1))
        elif self.level_num == 8:
            # Advanced maze with gaps
            for x in range(GRID_WIDTH):
                if x % 4 != 2:
                    self.obstacles.append((x, 2))
                    self.obstacles.append((x, GRID_HEIGHT - 3))
            for y in range(GRID_HEIGHT):
                if y % 4 != 2:
                    self.obstacles.append((2, y))
                    self.obstacles.append((GRID_WIDTH - 3, y))
            # Add central obstacles
            center_x, center_y = GRID_WIDTH // 2, GRID_HEIGHT // 2
            for i in range(-2, 3):
                for j in range(-2, 3):
                    if abs(i) + abs(j) == 2:
                        self.obstacles.append((center_x + i, center_y + j))
                        
        elif self.level_num == 9:
            # Complex maze with multiple paths
            # Outer border with openings
            for x in range(GRID_WIDTH):
                if x not in [GRID_WIDTH//4, GRID_WIDTH//2, 3*GRID_WIDTH//4]:
                    self.obstacles.append((x, 1))
                    self.obstacles.append((x, GRID_HEIGHT - 2))
            for y in range(GRID_HEIGHT):
                if y not in [GRID_HEIGHT//4, GRID_HEIGHT//2, 3*GRID_HEIGHT//4]:
                    self.obstacles.append((1, y))
                    self.obstacles.append((GRID_WIDTH - 2, y))
            
            # Inner obstacles creating paths
            for i in range(3, GRID_WIDTH - 3, 3):
                for j in range(3, GRID_HEIGHT - 3, 3):
                    if (i + j) % 6 == 0:
                        self.obstacles.append((i, j))
                        self.obstacles.append((i + 1, j))
                        self.obstacles.append((i, j + 1))
                        
        elif self.level_num == 10:
            # Ultimate challenge - complex pattern
            # Spiral from center
            center_x, center_y = GRID_WIDTH // 2, GRID_HEIGHT // 2
            for radius in range(2, min(GRID_WIDTH, GRID_HEIGHT) // 2, 3):
                for angle in range(0, 360, 45):
                    x = center_x + int(radius * math.cos(math.radians(angle)))
                    y = center_y + int(radius * math.sin(math.radians(angle)))
                    if 0 < x < GRID_WIDTH - 1 and 0 < y < GRID_HEIGHT - 1:
                        self.obstacles.append((x, y))
            
            # Random strategic obstacles
            for _ in range(15):
                x = random.randint(3, GRID_WIDTH - 4)
                y = random.randint(3, GRID_HEIGHT - 4)
                # Avoid center area
                if abs(x - center_x) > 3 or abs(y - center_y) > 3:
                    self.obstacles.append((x, y))
    
    def _generate_complex_pattern(self):
        # Random but strategic obstacle placement
        for _ in range(min(20 + self.level_num * 5, 50)):
            x = random.randint(2, GRID_WIDTH - 3)
            y = random.randint(2, GRID_HEIGHT - 3)
            
            # Avoid center area
            center_x, center_y = GRID_WIDTH // 2, GRID_HEIGHT // 2
            if abs(x - center_x) > 3 or abs(y - center_y) > 3:
                self.obstacles.append((x, y))

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Modern Snake Game")
        self.clock = pygame.time.Clock()
        self.state = GameState.MENU
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 32)
        
        # Game variables
        self.snake = None
        self.food = None
        self.score = 0
        self.high_score = 0
        self.level = 1
        self.level_obj = None
        self.particles = ParticleSystem()
        self.last_move_time = 0
        self.move_interval = 200  # milliseconds
        
        # Profile system
        self.current_profile = None
        self.profiles = {}
        self.profile_names = []
        self.selected_profile_index = 0
        self.selected_level = 1
        self.level_select_index = 0
        self.new_profile_name = ""
        self.input_mode = False
        
        # Load profiles and high score
        self.load_profiles()
        self.load_high_score()
        
        # Start first level
        self.start_level()
    
    def start_level(self):
        self.level_obj = Level(self.level)
        
        # Find a safe starting position for the snake
        start_x, start_y = GRID_WIDTH // 2, GRID_HEIGHT // 2
        
        # Check if the center position is blocked by obstacles
        if (start_x, start_y) in self.level_obj.obstacles:
            # Try positions around the center in a spiral pattern
            found_safe_position = False
            for offset in range(1, min(GRID_WIDTH, GRID_HEIGHT) // 2):
                # Try positions in a square around the center
                for dx in range(-offset, offset + 1):
                    for dy in range(-offset, offset + 1):
                        # Only check positions on the perimeter of the square
                        if abs(dx) == offset or abs(dy) == offset:
                            test_x = start_x + dx
                            test_y = start_y + dy
                            if (0 <= test_x < GRID_WIDTH and 
                                0 <= test_y < GRID_HEIGHT and 
                                (test_x, test_y) not in self.level_obj.obstacles):
                                start_x, start_y = test_x, test_y
                                found_safe_position = True
                                break
                    if found_safe_position:
                        break
                if found_safe_position:
                    break
            
            # If still no safe position found, try any free position
            if not found_safe_position:
                for y in range(GRID_HEIGHT):
                    for x in range(GRID_WIDTH):
                        if (x, y) not in self.level_obj.obstacles:
                            start_x, start_y = x, y
                            found_safe_position = True
                            break
                    if found_safe_position:
                        break
            
            # Final safety check - if no position found, force center and remove obstacles there
            if not found_safe_position:
                print("WARNING: No safe starting position found! Forcing center position...")
                start_x, start_y = GRID_WIDTH // 2, GRID_HEIGHT // 2
                # Remove any obstacles at the center position
                if (start_x, start_y) in self.level_obj.obstacles:
                    self.level_obj.obstacles.remove((start_x, start_y))
                    print(f"Removed obstacle at center position ({start_x}, {start_y})")
        
        self.snake = Snake(start_x, start_y)
        
        # Apply level-specific snake speed
        self.move_interval = max(50, 200 - (self.level_obj.snake_speed - 8) * 10)
        
        # Initialize special effects
        self.active_power_ups = []
        self.score_multiplier = 1.0
        self.invincible_timer = 0
        self.speed_boost_timer = 0
        self.magnet_timer = 0
        self.slow_motion_timer = 0
        
        self.spawn_food()
        self.last_move_time = pygame.time.get_ticks()
        print(f"Starting Level {self.level} - Target Score: {self.level_obj.target_score}")
        print(f"Level Features: {self.level_obj.special_features}")
        print(f"Food Types: {self.level_obj.food_types}")
        print(f"Snake Speed: {self.level_obj.snake_speed}")
        print(f"Snake starting position: {self.snake.body[0]}")
        print(f"Number of obstacles: {len(self.level_obj.obstacles)}")
        if self.level == 2:
            print(f"Level 2 obstacles: {self.level_obj.obstacles[:10]}...")  # Show first 10 obstacles
            print(f"Level 2 center area clear: {(GRID_WIDTH//2, GRID_HEIGHT//2) not in self.level_obj.obstacles}")
            # Check if starting position is safe
            if (self.snake.body[0] in self.level_obj.obstacles):
                print(f"WARNING: Snake starting position {self.snake.body[0]} is on an obstacle!")
            else:
                print(f"✓ Snake starting position {self.snake.body[0]} is safe")
    
    def load_profiles(self):
        """Load user profiles from file"""
        try:
            if os.path.exists("profiles.json"):
                with open("profiles.json", "r") as f:
                    profiles_data = json.load(f)
                    for name, data in profiles_data.items():
                        self.profiles[name] = UserProfile.from_dict(data)
                    self.profile_names = list(self.profiles.keys())
        except Exception as e:
            print(f"Error loading profiles: {e}")
            self.profiles = {}
            self.profile_names = []
    
    def save_profiles(self):
        """Save user profiles to file"""
        try:
            profiles_data = {}
            for name, profile in self.profiles.items():
                profiles_data[name] = profile.to_dict()
            with open("profiles.json", "w") as f:
                json.dump(profiles_data, f)
        except Exception as e:
            print(f"Error saving profiles: {e}")
    
    def create_profile(self, name):
        """Create a new user profile"""
        if name and name not in self.profiles:
            self.profiles[name] = UserProfile(name)
            self.profile_names = list(self.profiles.keys())
            self.save_profiles()
            return True
        return False
    
    def select_profile(self, name):
        """Select a user profile"""
        if name in self.profiles:
            self.current_profile = self.profiles[name]
            self.level = self.current_profile.current_level
            
            # Ensure level 2 is unlocked if level 1 was completed
            if 1 in self.current_profile.unlocked_levels and 2 not in self.current_profile.unlocked_levels:
                print("Auto-unlocking level 2...")
                self.current_profile.unlock_level(2)
                self.save_profiles()
            
            # Reset level selection index to current level - 1 (since index is 0-based)
            self.level_select_index = max(0, self.current_profile.current_level - 1)
            print(f"Profile selected: {name}")
            print(f"Current level: {self.level}")
            print(f"Level select index set to: {self.level_select_index}")
            print(f"Unlocked levels: {self.current_profile.unlocked_levels}")
            # Make sure we start with the correct level
            self.start_level()
            return True
        return False
    
    def update_profile_progress(self):
        """Update current profile with game progress"""
        if self.current_profile:
            self.current_profile.games_played += 1
            self.current_profile.current_level = self.level
            self.save_profiles()
    
    def spawn_food(self):
        max_attempts = 1000  # Prevent infinite loop
        attempts = 0
        
        while attempts < max_attempts:
            x = random.randint(0, GRID_WIDTH - 1)
            y = random.randint(0, GRID_HEIGHT - 1)
            attempts += 1
            
            # Check if position is free
            if ((x, y) not in self.snake.body and 
                (x, y) not in self.level_obj.obstacles):
                
                # Choose food type based on level and chance
                if random.random() < self.level_obj.power_up_chance:
                    # Spawn special food
                    special_foods = [ft for ft in self.level_obj.food_types if ft != "normal"]
                    if special_foods:
                        food_type = random.choice(special_foods)
                    else:
                        food_type = "normal"
                else:
                    food_type = "normal"
                
                self.food = Food(x, y, food_type)
                return
        
        # If we couldn't find a free spot, find the first available position
        print("Warning: Could not find random free position for food, using first available")
        for y in range(GRID_HEIGHT):
            for x in range(GRID_WIDTH):
                if ((x, y) not in self.snake.body and 
                    (x, y) not in self.level_obj.obstacles):
                    self.food = Food(x, y, "normal")
                    return
        
        # If no free positions at all, game should end
        print("Error: No free positions available for food spawning!")
        self.state = GameState.GAME_OVER
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            elif event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    if event.key == pygame.K_SPACE:
                        if self.current_profile:
                            self.state = GameState.LEVEL_SELECT
                        else:
                            self.state = GameState.PROFILE_MENU
                    elif event.key == pygame.K_p:
                        self.state = GameState.PROFILE_MENU
                    elif event.key == pygame.K_c and self.has_save_file():
                        if self.load_game():
                            self.state = GameState.PLAYING
                
                elif self.state == GameState.PROFILE_MENU:
                    if event.key == pygame.K_UP:
                        self.selected_profile_index = (self.selected_profile_index - 1) % max(1, len(self.profile_names))
                    elif event.key == pygame.K_DOWN:
                        self.selected_profile_index = (self.selected_profile_index + 1) % max(1, len(self.profile_names))
                    elif event.key == pygame.K_SPACE:
                        if self.profile_names:
                            profile_name = self.profile_names[self.selected_profile_index]
                            self.select_profile(profile_name)
                            print(f"Selected profile: {profile_name}")
                            print(f"Unlocked levels: {self.current_profile.unlocked_levels}")
                            print(f"Current level: {self.current_profile.current_level}")
                            print("Use UP/DOWN to navigate, SPACE to select level, U to unlock level 2")
                            self.state = GameState.LEVEL_SELECT
                    elif event.key == pygame.K_n:
                        self.state = GameState.CREATE_PROFILE
                        self.new_profile_name = ""
                        self.input_mode = True
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.MENU
                
                elif self.state == GameState.CREATE_PROFILE:
                    if self.input_mode:
                        if event.key == pygame.K_RETURN:
                            if self.create_profile(self.new_profile_name):
                                self.select_profile(self.new_profile_name)
                                self.state = GameState.LEVEL_SELECT
                            self.input_mode = False
                        elif event.key == pygame.K_BACKSPACE:
                            self.new_profile_name = self.new_profile_name[:-1]
                        elif event.key == pygame.K_ESCAPE:
                            self.input_mode = False
                            self.state = GameState.PROFILE_MENU
                        else:
                            if len(self.new_profile_name) < 15:  # Limit name length
                                self.new_profile_name += event.unicode
                
                elif self.state == GameState.LEVEL_SELECT:
                    if event.key == pygame.K_UP:
                        self.level_select_index = (self.level_select_index - 1) % 10
                        level_num = self.level_select_index + 1
                        print(f"Selected Level {level_num} - {'UNLOCKED' if self.current_profile and level_num in self.current_profile.unlocked_levels else 'LOCKED'}")
                    elif event.key == pygame.K_DOWN:
                        self.level_select_index = (self.level_select_index + 1) % 10
                        level_num = self.level_select_index + 1
                        print(f"Selected Level {level_num} - {'UNLOCKED' if self.current_profile and level_num in self.current_profile.unlocked_levels else 'LOCKED'}")
                    elif event.key == pygame.K_SPACE:
                        level_num = self.level_select_index + 1
                        print(f"Trying to select level {level_num}")
                        print(f"Unlocked levels: {self.current_profile.unlocked_levels if self.current_profile else 'No profile'}")
                        if self.current_profile and level_num in self.current_profile.unlocked_levels:
                            print(f"Level {level_num} is unlocked! Starting game...")
                            self.level = level_num
                            # Update profile's current level
                            self.current_profile.current_level = level_num
                            self.save_profiles()
                            self.reset_game()
                            self.state = GameState.PLAYING
                        else:
                            print(f"Level {level_num} is NOT unlocked or no profile selected!")
                    elif event.key == pygame.K_c:
                        # Continue from last level
                        if self.current_profile:
                            print(f"Continue pressed - Current level: {self.current_profile.current_level}")
                            print(f"Unlocked levels: {self.current_profile.unlocked_levels}")
                            self.level = self.current_profile.current_level
                            self.reset_game()
                            self.state = GameState.PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.PROFILE_MENU
                    elif event.key == pygame.K_u:  # Debug key to unlock level 2
                        if self.current_profile:
                            print("Manually unlocking level 2...")
                            self.current_profile.unlock_level(2)
                            self.save_profiles()
                            print(f"Unlocked levels now: {self.current_profile.unlocked_levels}")
                
                elif self.state == GameState.PLAYING:
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        self.snake.change_direction(UP)
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        self.snake.change_direction(DOWN)
                    elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        self.snake.change_direction(LEFT)
                    elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        self.snake.change_direction(RIGHT)
                    elif event.key == pygame.K_ESCAPE:
                        self.state = GameState.PAUSED
                
                elif self.state == GameState.PAUSED:
                    if event.key == pygame.K_ESCAPE:
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_s:
                        if self.save_game():
                            self.state = GameState.SAVE_MENU
                
                elif self.state == GameState.SAVE_MENU:
                    if event.key == pygame.K_ESCAPE:
                        self.state = GameState.PAUSED
                
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_SPACE:
                        self.reset_game()
                        self.state = GameState.PLAYING
                    elif event.key == pygame.K_m:
                        self.state = GameState.MENU
                
                elif self.state == GameState.LEVEL_COMPLETE:
                    if event.key == pygame.K_SPACE:
                        # Continue to next level
                        print(f"Continue to next level pressed - Current level: {self.level}")
                        if self.current_profile:
                            print(f"Profile unlocked levels: {self.current_profile.unlocked_levels}")
                        self.continue_to_next_level()
                    elif event.key == pygame.K_r:
                        # Restart current level
                        self.restart_current_level()
                    elif event.key == pygame.K_m:
                        # Go to menu
                        self.state = GameState.MENU
        
        return True
    
    def update(self):
        if self.state != GameState.PLAYING:
            return
        
        current_time = pygame.time.get_ticks()
        if current_time - self.last_move_time >= self.move_interval:
            self.snake.move()
            self.last_move_time = current_time
            
            # Check food collision
            if self.snake.body[0] == (self.food.x, self.food.y):
                self.snake.grow()
                
                # Score based on food type with multiplier
                base_score = 0
                if self.food.type == "normal":
                    base_score = 10
                elif self.food.type == "golden":
                    base_score = 25
                elif self.food.type == "power_up":
                    base_score = 50
                elif self.food.type == "speed_boost":
                    base_score = 30
                    self.speed_boost_timer = 300  # 5 seconds
                    self.particles.add_explosion(
                        self.food.x * GRID_SIZE + GRID_SIZE // 2,
                        self.food.y * GRID_SIZE + GRID_SIZE // 2,
                        (0, 255, 255)
                    )
                elif self.food.type == "invincible":
                    base_score = 40
                    self.invincible_timer = 600  # 10 seconds
                    self.particles.add_explosion(
                        self.food.x * GRID_SIZE + GRID_SIZE // 2,
                        self.food.y * GRID_SIZE + GRID_SIZE // 2,
                        (255, 255, 0)
                    )
                elif self.food.type == "magnet":
                    base_score = 35
                    self.magnet_timer = 900  # 15 seconds
                    self.particles.add_explosion(
                        self.food.x * GRID_SIZE + GRID_SIZE // 2,
                        self.food.y * GRID_SIZE + GRID_SIZE // 2,
                        (255, 100, 100)
                    )
                elif self.food.type == "multiplier":
                    base_score = 20
                    self.score_multiplier = min(5.0, self.score_multiplier + 0.5)
                    self.particles.add_explosion(
                        self.food.x * GRID_SIZE + GRID_SIZE // 2,
                        self.food.y * GRID_SIZE + GRID_SIZE // 2,
                        (255, 165, 0)
                    )
                elif self.food.type == "slow_motion":
                    base_score = 45
                    self.slow_motion_timer = 450  # 7.5 seconds
                    self.particles.add_explosion(
                        self.food.x * GRID_SIZE + GRID_SIZE // 2,
                        self.food.y * GRID_SIZE + GRID_SIZE // 2,
                        (100, 255, 100)
                    )
                
                # Apply score multiplier
                final_score = int(base_score * self.score_multiplier)
                self.score += final_score
                
                # Special effects for power-ups
                if self.food.type in ["power_up", "speed_boost", "invincible", "magnet", "multiplier", "slow_motion"]:
                    self.particles.add_explosion(
                        self.food.x * GRID_SIZE + GRID_SIZE // 2,
                        self.food.y * GRID_SIZE + GRID_SIZE // 2,
                        PURPLE
                    )
                
                self.spawn_food()
                
                # Check level completion
                if self.score >= self.level_obj.target_score:
                    self.state = GameState.LEVEL_COMPLETE
                    if self.current_profile:
                        self.update_profile_progress()
                    return
            
            # Check collision (only if not invincible)
            if not self.invincible_timer and self.snake.check_collision(self.level_obj.obstacles):
                self.state = GameState.GAME_OVER
                self.particles.add_explosion(
                    self.snake.body[0][0] * GRID_SIZE + GRID_SIZE // 2,
                    self.snake.body[0][1] * GRID_SIZE + GRID_SIZE // 2,
                    RED
                )
                if self.score > self.high_score:
                    self.high_score = self.score
                    self.save_high_score()
        
        # Update power-up timers
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
        if self.speed_boost_timer > 0:
            self.speed_boost_timer -= 1
            # Apply speed boost
            self.move_interval = max(30, self.move_interval - 5)
        if self.magnet_timer > 0:
            self.magnet_timer -= 1
        if self.slow_motion_timer > 0:
            self.slow_motion_timer -= 1
            # Apply slow motion
            self.move_interval = min(400, self.move_interval + 10)
        
        # Update animations
        if not self.food.update():  # Food expired
            self.spawn_food()
        self.particles.update()
    
    def draw_menu(self):
        self.screen.fill(BLACK)
        
        # Title
        title_text = self.font_large.render("SNAKE GAME", True, GREEN)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 120))
        self.screen.blit(title_text, title_rect)
        
        # Subtitle
        subtitle_text = self.font_medium.render("Modern Edition", True, WHITE)
        subtitle_rect = subtitle_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 70))
        self.screen.blit(subtitle_text, subtitle_rect)
        
        # Current profile info
        if self.current_profile:
            profile_text = self.font_small.render(f"Profile: {self.current_profile.name}", True, BLUE)
            profile_rect = profile_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
            self.screen.blit(profile_text, profile_rect)
            
            stats_text = self.font_small.render(f"High Score: {self.current_profile.high_score} | Levels: {len(self.current_profile.unlocked_levels)}", True, WHITE)
            stats_rect = stats_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10))
            self.screen.blit(stats_text, stats_rect)
        
        # Instructions
        instructions = [
            "Press SPACE to start game",
            "Press P to select profile",
            "Use WASD or Arrow Keys to move",
            "ESC to pause"
        ]
        
        # Add continue option if save file exists
        if self.has_save_file():
            instructions.insert(2, "Press C to continue saved game")
        
        for i, instruction in enumerate(instructions):
            text = self.font_small.render(instruction, True, WHITE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60 + i * 30))
            self.screen.blit(text, text_rect)
    
    def draw_game(self):
        # Special background for level 10
        if self.level == 10 and self.level_obj.environmental_effect == "rainbow":
            # Create rainbow gradient background
            for y in range(SCREEN_HEIGHT):
                hue = (y / SCREEN_HEIGHT) * 360
                # Convert HSV to RGB (simplified)
                import colorsys
                r, g, b = colorsys.hsv_to_rgb(hue / 360, 0.3, 0.1)
                color = (int(r * 255), int(g * 255), int(b * 255))
                pygame.draw.line(self.screen, color, (0, y), (SCREEN_WIDTH, y))
        else:
            self.screen.fill(BLACK)
        
        # Draw grid
        for x in range(0, SCREEN_WIDTH, GRID_SIZE):
            pygame.draw.line(self.screen, DARK_GRAY, (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, GRID_SIZE):
            pygame.draw.line(self.screen, DARK_GRAY, (0, y), (SCREEN_WIDTH, y))
        
        # Draw obstacles with modern design
        for obstacle in self.level_obj.obstacles:
            x = obstacle[0] * GRID_SIZE
            y = obstacle[1] * GRID_SIZE
            
            # Create gradient effect for obstacles
            obstacle_color = (80, 80, 80)
            shadow_color = (40, 40, 40)
            highlight_color = (120, 120, 120)
            
            # Draw shadow
            pygame.draw.rect(self.screen, shadow_color, 
                           (x + 2, y + 2, GRID_SIZE - 2, GRID_SIZE - 2))
            
            # Draw main obstacle
            pygame.draw.rect(self.screen, obstacle_color, 
                           (x + 1, y + 1, GRID_SIZE - 3, GRID_SIZE - 3))
            
            # Draw highlight
            pygame.draw.rect(self.screen, highlight_color, 
                           (x + 2, y + 2, GRID_SIZE - 6, 3))
            
            # Add corner accents
            pygame.draw.rect(self.screen, highlight_color, 
                           (x + 2, y + 2, 2, 2))
            pygame.draw.rect(self.screen, highlight_color, 
                           (x + GRID_SIZE - 4, y + 2, 2, 2))
        
        # Draw food
        self.food.draw(self.screen)
        
        # Draw snake
        self.snake.draw(self.screen)
        
        # Add visual effects for active power-ups
        if self.invincible_timer > 0:
            # Golden glow around snake head
            head_x = self.snake.body[0][0] * GRID_SIZE
            head_y = self.snake.body[0][1] * GRID_SIZE
            glow_size = int(10 * math.sin(pygame.time.get_ticks() * 0.01))
            pygame.draw.circle(self.screen, (255, 255, 0, 100), 
                             (head_x + GRID_SIZE // 2, head_y + GRID_SIZE // 2), 
                             GRID_SIZE + glow_size, 2)
        
        if self.speed_boost_timer > 0:
            # Speed lines behind snake
            if len(self.snake.body) > 1:
                for i in range(1, min(4, len(self.snake.body))):
                    segment = self.snake.body[i]
                    x = segment[0] * GRID_SIZE + GRID_SIZE // 2
                    y = segment[1] * GRID_SIZE + GRID_SIZE // 2
                    # Draw speed lines
                    for j in range(3):
                        line_x = x + random.randint(-5, 5)
                        line_y = y + random.randint(-5, 5)
                        pygame.draw.line(self.screen, (0, 255, 255), 
                                       (line_x - 3, line_y), 
                                       (line_x + 3, line_y), 1)
        
        # Draw particles
        self.particles.draw(self.screen)
        
        # Draw HUD
        self.draw_hud()
    
    def draw_hud(self):
        # Semi-transparent background
        hud_surface = pygame.Surface((SCREEN_WIDTH, 80))
        hud_surface.set_alpha(128)
        hud_surface.fill(BLACK)
        self.screen.blit(hud_surface, (0, 0))
        
        # Score
        score_text = self.font_medium.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (20, 20))
        
        # Level
        level_text = self.font_medium.render(f"Level: {self.level}", True, WHITE)
        level_rect = level_text.get_rect(right=SCREEN_WIDTH - 20, top=20)
        self.screen.blit(level_text, level_rect)
        
        # Progress
        progress = min(self.score / self.level_obj.target_score, 1.0)
        progress_width = int(SCREEN_WIDTH * 0.6)
        progress_x = (SCREEN_WIDTH - progress_width) // 2
        
        pygame.draw.rect(self.screen, DARK_GRAY, 
                        (progress_x, 60, progress_width, 15))
        pygame.draw.rect(self.screen, GREEN, 
                        (progress_x, 60, int(progress_width * progress), 15))
        
        progress_text = self.font_small.render(
            f"{self.score}/{self.level_obj.target_score}", True, WHITE)
        progress_rect = progress_text.get_rect(center=(SCREEN_WIDTH // 2, 67))
        self.screen.blit(progress_text, progress_rect)
        
        # Show active power-ups
        power_up_y = 80
        if self.score_multiplier > 1.0:
            mult_text = self.font_small.render(f"x{self.score_multiplier:.1f}", True, ORANGE)
            self.screen.blit(mult_text, (20, power_up_y))
            power_up_y += 20
        if self.invincible_timer > 0:
            inv_text = self.font_small.render(f"INVINCIBLE: {self.invincible_timer//60}s", True, (255, 255, 0))
            self.screen.blit(inv_text, (20, power_up_y))
            power_up_y += 20
        if self.speed_boost_timer > 0:
            speed_text = self.font_small.render(f"SPEED BOOST: {self.speed_boost_timer//60}s", True, (0, 255, 255))
            self.screen.blit(speed_text, (20, power_up_y))
            power_up_y += 20
        if self.magnet_timer > 0:
            magnet_text = self.font_small.render(f"MAGNET: {self.magnet_timer//60}s", True, (255, 100, 100))
            self.screen.blit(magnet_text, (20, power_up_y))
            power_up_y += 20
        if self.slow_motion_timer > 0:
            slow_text = self.font_small.render(f"SLOW MOTION: {self.slow_motion_timer//60}s", True, (100, 255, 100))
            self.screen.blit(slow_text, (20, power_up_y))
    
    def draw_paused(self):
        self.draw_game()
        
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Pause text
        pause_text = self.font_large.render("PAUSED", True, WHITE)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(pause_text, pause_rect)
        
        continue_text = self.font_small.render("Press ESC to continue", True, WHITE)
        continue_rect = continue_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
        self.screen.blit(continue_text, continue_rect)
        
        save_text = self.font_small.render("Press S to save game", True, WHITE)
        save_rect = save_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 90))
        self.screen.blit(save_text, save_rect)
    
    def draw_game_over(self):
        self.draw_game()
        
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Game Over text
        game_over_text = self.font_large.render("GAME OVER", True, RED)
        game_over_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
        self.screen.blit(game_over_text, game_over_rect)
        
        # Final score
        score_text = self.font_medium.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
        self.screen.blit(score_text, score_rect)
        
        # Level reached
        level_text = self.font_medium.render(f"Level Reached: {self.level}", True, WHITE)
        level_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(level_text, level_rect)
        
        # Instructions
        restart_text = self.font_small.render("Press SPACE to restart", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
        self.screen.blit(restart_text, restart_rect)
        
        menu_text = self.font_small.render("Press M for menu", True, WHITE)
        menu_rect = menu_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 110))
        self.screen.blit(menu_text, menu_rect)
    
    def draw_level_complete(self):
        self.draw_game()
        
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Level Complete text
        complete_text = self.font_large.render("LEVEL COMPLETE!", True, GREEN)
        complete_rect = complete_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
        self.screen.blit(complete_text, complete_rect)
        
        # Score achieved
        score_text = self.font_medium.render(f"Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(score_text, score_rect)
        
        # Next level info
        if self.level < 10:
            next_level_text = self.font_medium.render(f"Next: Level {self.level + 1}", True, BLUE)
            next_rect = next_level_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 10))
            self.screen.blit(next_level_text, next_rect)
            
            # Show unlock message if next level was just unlocked
            if (self.current_profile and 
                self.level + 1 in self.current_profile.unlocked_levels and 
                self.level + 1 == max(self.current_profile.unlocked_levels)):
                unlock_text = self.font_small.render("🎉 NEW LEVEL UNLOCKED! 🎉", True, ORANGE)
                unlock_rect = unlock_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
                self.screen.blit(unlock_text, unlock_rect)
        else:
            next_level_text = self.font_medium.render("All Levels Complete!", True, ORANGE)
            next_rect = next_level_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 10))
            self.screen.blit(next_level_text, next_rect)
        
        # Options
        options = [
            "SPACE - Continue to next level",
            "R - Restart current level", 
            "M - Main menu"
        ]
        
        for i, option in enumerate(options):
            option_text = self.font_small.render(option, True, WHITE)
            option_rect = option_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80 + i * 30))
            self.screen.blit(option_text, option_rect)
    
    def draw_save_menu(self):
        self.draw_game()
        
        # Semi-transparent overlay
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # Save confirmation text
        save_text = self.font_large.render("GAME SAVED!", True, GREEN)
        save_rect = save_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 40))
        self.screen.blit(save_text, save_rect)
        
        continue_text = self.font_small.render("Press ESC to continue", True, WHITE)
        continue_rect = continue_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(continue_text, continue_rect)
    
    def draw_profile_menu(self):
        self.screen.fill(BLACK)
        
        # Title
        title_text = self.font_large.render("SELECT PROFILE", True, GREEN)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        # Profile list
        if self.profile_names:
            for i, name in enumerate(self.profile_names):
                profile = self.profiles[name]
                color = GREEN if i == self.selected_profile_index else WHITE
                
                # Profile name
                name_text = self.font_medium.render(name, True, color)
                name_rect = name_text.get_rect(center=(SCREEN_WIDTH // 2, 200 + i * 60))
                self.screen.blit(name_text, name_rect)
                
                # Profile stats
                stats = f"High Score: {profile.high_score} | Levels: {len(profile.unlocked_levels)}"
                stats_text = self.font_small.render(stats, True, color)
                stats_rect = stats_text.get_rect(center=(SCREEN_WIDTH // 2, 230 + i * 60))
                self.screen.blit(stats_text, stats_rect)
        else:
            no_profiles_text = self.font_medium.render("No profiles found", True, WHITE)
            no_profiles_rect = no_profiles_text.get_rect(center=(SCREEN_WIDTH // 2, 300))
            self.screen.blit(no_profiles_text, no_profiles_rect)
        
        # Instructions
        instructions = [
            "UP/DOWN to select profile",
            "SPACE to select",
            "N to create new profile",
            "ESC to go back"
        ]
        
        for i, instruction in enumerate(instructions):
            text = self.font_small.render(instruction, True, WHITE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 150 + i * 30))
            self.screen.blit(text, text_rect)
    
    def draw_level_select(self):
        self.screen.fill(BLACK)
        
        # Title
        title_text = self.font_large.render("SELECT LEVEL", True, GREEN)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 80))
        self.screen.blit(title_text, title_rect)
        
        # Current profile info
        if self.current_profile:
            profile_text = self.font_medium.render(f"Profile: {self.current_profile.name}", True, BLUE)
            profile_rect = profile_text.get_rect(center=(SCREEN_WIDTH // 2, 130))
            self.screen.blit(profile_text, profile_rect)
        
        # Level grid (2x5)
        level_x = SCREEN_WIDTH // 2 - 200
        level_y = 200
        
        # Debug output for level selection (commented out to avoid spam)
        # if self.current_profile:
        #     print(f"Drawing level select - Index: {self.level_select_index}, Unlocked: {self.current_profile.unlocked_levels}")
        
        for i in range(10):
            level_num = i + 1
            row = i // 5
            col = i % 5
            
            x = level_x + col * 100
            y = level_y + row * 80
            
            # Check if level is unlocked
            is_unlocked = self.current_profile and level_num in self.current_profile.unlocked_levels
            is_selected = i == self.level_select_index
            is_current_level = self.current_profile and level_num == self.current_profile.current_level
            
            if is_selected:
                color = GREEN
                border_color = WHITE
                border_width = 3
            elif is_unlocked:
                if is_current_level:
                    color = ORANGE  # Highlight current level
                    border_color = WHITE
                    border_width = 2
                else:
                    color = BLUE
                    border_color = WHITE
                    border_width = 2
            else:
                color = GRAY
                border_color = DARK_GRAY
                border_width = 2
            
            # Draw level box
            pygame.draw.rect(self.screen, border_color, (x - 30, y - 20, 60, 40), border_width)
            pygame.draw.rect(self.screen, color, (x - 28, y - 18, 56, 36))
            
            # Level number
            level_text = self.font_medium.render(str(level_num), True, WHITE)
            level_rect = level_text.get_rect(center=(x, y))
            self.screen.blit(level_text, level_rect)
            
            # Lock icon for locked levels
            if not is_unlocked:
                lock_text = self.font_small.render("🔒", True, WHITE)
                lock_rect = lock_text.get_rect(center=(x, y + 25))
                self.screen.blit(lock_text, lock_rect)
            elif is_current_level:
                # Show "CURRENT" indicator
                current_text = self.font_small.render("CURRENT", True, WHITE)
                current_rect = current_text.get_rect(center=(x, y + 25))
                self.screen.blit(current_text, current_rect)
        
        # Instructions
        instructions = [
            "UP/DOWN to select level",
            "SPACE to start level",
            "C to continue from last level",
            "U to unlock level 2 (debug)",
            "ESC to go back"
        ]
        
        for i, instruction in enumerate(instructions):
            text = self.font_small.render(instruction, True, WHITE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 120 + i * 25))
            self.screen.blit(text, text_rect)
    
    def draw_create_profile(self):
        self.screen.fill(BLACK)
        
        # Title
        title_text = self.font_large.render("CREATE PROFILE", True, GREEN)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 200))
        self.screen.blit(title_text, title_rect)
        
        # Input prompt
        prompt_text = self.font_medium.render("Enter profile name:", True, WHITE)
        prompt_rect = prompt_text.get_rect(center=(SCREEN_WIDTH // 2, 300))
        self.screen.blit(prompt_text, prompt_rect)
        
        # Input field
        input_text = self.font_medium.render(self.new_profile_name, True, GREEN)
        input_rect = input_text.get_rect(center=(SCREEN_WIDTH // 2, 350))
        self.screen.blit(input_text, input_rect)
        
        # Cursor
        if self.input_mode:
            cursor_text = self.font_medium.render("_", True, WHITE)
            cursor_rect = cursor_text.get_rect(center=(SCREEN_WIDTH // 2 + len(self.new_profile_name) * 15, 350))
            self.screen.blit(cursor_text, cursor_rect)
        
        # Instructions
        instructions = [
            "Type your profile name",
            "ENTER to create",
            "ESC to cancel"
        ]
        
        for i, instruction in enumerate(instructions):
            text = self.font_small.render(instruction, True, WHITE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, 450 + i * 30))
            self.screen.blit(text, text_rect)
    
    def draw(self):
        if self.state == GameState.MENU:
            self.draw_menu()
        elif self.state == GameState.PLAYING:
            self.draw_game()
        elif self.state == GameState.PAUSED:
            self.draw_paused()
        elif self.state == GameState.GAME_OVER:
            self.draw_game_over()
        elif self.state == GameState.LEVEL_COMPLETE:
            self.draw_level_complete()
        elif self.state == GameState.SAVE_MENU:
            self.draw_save_menu()
        elif self.state == GameState.PROFILE_MENU:
            self.draw_profile_menu()
        elif self.state == GameState.LEVEL_SELECT:
            self.draw_level_select()
        elif self.state == GameState.CREATE_PROFILE:
            self.draw_create_profile()
        
        pygame.display.flip()
    
    def reset_game(self):
        self.score = 0
        # Don't reset level to 1, keep the selected level
        self.delete_save_file()  # Delete save file when starting new game
        self.start_level()
    
    def continue_to_next_level(self):
        """Continue to the next level after completing current level"""
        # Complete current level and unlock next
        if self.current_profile:
            success = self.current_profile.complete_level(self.level, self.score)
            if success:
                print(f"Level {self.level} completed successfully!")
                print(f"Next level {self.level + 1} unlocked!")
                print(f"Unlocked levels: {self.current_profile.unlocked_levels}")
                self.save_profiles()
            else:
                print(f"Failed to complete level {self.level}")
        
        # Move to next level
        next_level = self.level + 1
        if next_level <= 10:  # Maximum 10 levels
            # Check if next level is unlocked
            if self.current_profile and next_level in self.current_profile.unlocked_levels:
                self.level = next_level
                self.score = 0  # Reset score for new level
                # Reset power-up timers
                self.score_multiplier = 1.0
                self.invincible_timer = 0
                self.speed_boost_timer = 0
                self.magnet_timer = 0
                self.slow_motion_timer = 0
                
                # Update profile's current level
                self.current_profile.current_level = self.level
                self.save_profiles()
                
                print(f"Starting Level {self.level}")
                self.start_level()
                self.state = GameState.PLAYING
            else:
                print(f"Level {next_level} is not unlocked yet!")
                # Go back to level select to show available levels
                self.state = GameState.LEVEL_SELECT
        else:
            # Game completed - all levels finished
            print("🎉 Congratulations! All levels completed! 🎉")
            self.state = GameState.MENU
    
    def restart_current_level(self):
        """Restart the current level"""
        self.score = 0  # Reset score
        self.start_level()
        self.state = GameState.PLAYING
    
    def save_high_score(self):
        try:
            with open("high_score.txt", "w") as f:
                f.write(str(self.high_score))
        except:
            pass
    
    def load_high_score(self):
        try:
            with open("high_score.txt", "r") as f:
                self.high_score = int(f.read().strip())
        except:
            self.high_score = 0
    
    def save_game(self):
        """Save current game state to file"""
        try:
            save_data = {
                "level": self.level,
                "score": self.score,
                "snake_body": self.snake.body,
                "snake_direction": self.snake.direction,
                "food_position": (self.food.x, self.food.y),
                "food_type": self.food.type,
                "level_obstacles": self.level_obj.obstacles,
                "target_score": self.level_obj.target_score
            }
            with open("save_game.json", "w") as f:
                json.dump(save_data, f)
            return True
        except Exception as e:
            print(f"Error saving game: {e}")
            return False
    
    def load_game(self):
        """Load game state from file"""
        try:
            if not os.path.exists("save_game.json"):
                return False
            
            with open("save_game.json", "r") as f:
                save_data = json.load(f)
            
            self.level = save_data["level"]
            self.score = save_data["score"]
            
            # Recreate level
            self.level_obj = Level(self.level)
            self.level_obj.obstacles = save_data["level_obstacles"]
            self.level_obj.target_score = save_data["target_score"]
            
            # Recreate snake
            self.snake = Snake(0, 0)  # Temporary position
            self.snake.body = save_data["snake_body"]
            self.snake.direction = tuple(save_data["snake_direction"])
            
            # Recreate food
            food_pos = save_data["food_position"]
            self.food = Food(food_pos[0], food_pos[1], save_data["food_type"])
            
            self.last_move_time = pygame.time.get_ticks()
            return True
        except Exception as e:
            print(f"Error loading game: {e}")
            return False
    
    def has_save_file(self):
        """Check if save file exists"""
        return os.path.exists("save_game.json")
    
    def delete_save_file(self):
        """Delete save file"""
        try:
            if os.path.exists("save_game.json"):
                os.remove("save_game.json")
        except:
            pass
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
