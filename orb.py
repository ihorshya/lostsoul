"""
Red orb collectible for boss fight
"""
import pygame
import math
import config


class Orb:
    """Represents a red orb that damages the boss when collected"""
    
    def __init__(self, x, y):
        """
        Initialize the orb
        
        Args:
            x: X position (center)
            y: Y position (center)
        """
        self.x = x
        self.y = y
        self.size = config.ORB_SIZE
        self.collected = False
        self.glow_time = 0
        
    def get_rect(self):
        """Get the collision rectangle for the orb"""
        return pygame.Rect(self.x - self.size, self.y - self.size,
                          self.size * 2, self.size * 2)
    
    def update(self):
        """Update orb animation"""
        self.glow_time += 1
    
    def draw(self, screen, camera_x=0, camera_y=0):
        """
        Draw the orb on the screen
        
        Args:
            screen: Pygame surface to draw on
            camera_x: Camera X offset
            camera_y: Camera Y offset
        """
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        # Only draw if orb is visible on screen
        if (screen_x + self.size > 0 and screen_x - self.size < screen.get_width() and
            screen_y + self.size > 0 and screen_y - self.size < screen.get_height()):
            
            # Pulsing glow effect
            glow_intensity = 0.7 + 0.3 * math.sin(self.glow_time * config.ORB_GLOW_SPEED)
            glow_radius = int(self.size * (1 + glow_intensity * 0.3))
            
            # Outer glow
            glow_surface = pygame.Surface((glow_radius * 4, glow_radius * 4), pygame.SRCALPHA)
            for i in range(3):
                alpha = int(60 * (1 - i * 0.3) * glow_intensity)
                radius = glow_radius + i * 3
                color = (255, 50, 50, alpha)
                pygame.draw.circle(glow_surface, color,
                                 (glow_radius * 2, glow_radius * 2), radius)
            screen.blit(glow_surface, (screen_x - glow_radius * 2, screen_y - glow_radius * 2))
            
            # Main orb body
            orb_color = (200 + int(55 * glow_intensity), 30, 30)
            pygame.draw.circle(screen, orb_color, (int(screen_x), int(screen_y)), self.size)
            
            # Highlight
            highlight_color = (255, 100, 100)
            highlight_pos = (int(screen_x - self.size * 0.3), int(screen_y - self.size * 0.3))
            pygame.draw.circle(screen, highlight_color, highlight_pos, self.size // 3)
            
            # Border
            pygame.draw.circle(screen, (150, 20, 20), (int(screen_x), int(screen_y)), self.size, 2)

