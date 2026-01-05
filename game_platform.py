"""
Platform class for the Lost Soul Platformer game
"""
import pygame
import config


class Platform:
    """Represents a platform that the player can stand on"""
    
    def __init__(self, x, y, width):
        """
        Initialize a platform
        
        Args:
            x: X position (left edge)
            y: Y position (top edge)
            width: Width of the platform
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = config.PLATFORM_HEIGHT
        
    def get_rect(self):
        """Get the collision rectangle for this platform"""
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def draw(self, screen, camera_x=0, camera_y=0):
        """
        Draw the platform on the screen
        
        Args:
            screen: Pygame surface to draw on
            camera_x: Camera X offset
            camera_y: Camera Y offset
        """
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        # Only draw if platform is visible on screen
        if (screen_x + self.width > 0 and screen_x < screen.get_width() and
            screen_y + self.height > 0 and screen_y < screen.get_height()):
            pygame.draw.rect(screen, config.PLATFORM_COLOR, 
                            (screen_x, screen_y, self.width, self.height))

