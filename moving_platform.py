"""
MovingPlatform class for the Lost Soul Platformer game
"""
import pygame
import config


class MovingPlatform:
    """Represents a platform that moves horizontally or vertically"""
    
    def __init__(self, x, y, width, direction="horizontal", distance=200, speed=2):
        """
        Initialize a moving platform
        
        Args:
            x: Starting X position (left edge)
            y: Starting Y position (top edge)
            width: Width of the platform
            direction: "horizontal" or "vertical"
            distance: How far the platform moves (pixels)
            speed: Movement speed (pixels per frame)
        """
        self.start_x = x
        self.start_y = y
        self.x = x
        self.y = y
        self.width = width
        self.height = config.PLATFORM_HEIGHT
        self.direction = direction
        self.distance = distance
        self.speed = speed
        self.current_distance = 0
        self.moving_forward = True
        
    def update(self):
        """Update platform position"""
        if self.direction == "horizontal":
            if self.moving_forward:
                self.x += self.speed
                self.current_distance += self.speed
                if self.current_distance >= self.distance:
                    self.moving_forward = False
            else:
                self.x -= self.speed
                self.current_distance -= self.speed
                if self.current_distance <= 0:
                    self.moving_forward = True
        else:  # vertical
            if self.moving_forward:
                self.y += self.speed
                self.current_distance += self.speed
                if self.current_distance >= self.distance:
                    self.moving_forward = False
            else:
                self.y -= self.speed
                self.current_distance -= self.speed
                if self.current_distance <= 0:
                    self.moving_forward = True
    
    def get_rect(self):
        """Get the collision rectangle for this platform"""
        return pygame.Rect(self.x, self.y, self.width, self.height)
    
    def get_velocity(self):
        """Get the platform's current velocity (for player movement)"""
        if self.direction == "horizontal":
            return (self.speed if self.moving_forward else -self.speed, 0)
        else:  # vertical
            return (0, self.speed if self.moving_forward else -self.speed)
    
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
            # Draw platform with a slightly different color to indicate it's moving
            pygame.draw.rect(screen, (80, 80, 100), 
                            (screen_x, screen_y, self.width, self.height))
            # Add arrows to show direction
            arrow_color = (150, 150, 170)
            if self.direction == "horizontal":
                # Draw arrow pointing in movement direction
                if self.moving_forward:
                    # Right arrow
                    arrow_points = [
                        (screen_x + self.width - 10, screen_y + self.height // 2),
                        (screen_x + self.width - 20, screen_y + self.height // 2 - 5),
                        (screen_x + self.width - 20, screen_y + self.height // 2 + 5)
                    ]
                else:
                    # Left arrow
                    arrow_points = [
                        (screen_x + 10, screen_y + self.height // 2),
                        (screen_x + 20, screen_y + self.height // 2 - 5),
                        (screen_x + 20, screen_y + self.height // 2 + 5)
                    ]
            else:  # vertical
                if self.moving_forward:
                    # Down arrow
                    arrow_points = [
                        (screen_x + self.width // 2, screen_y + self.height - 10),
                        (screen_x + self.width // 2 - 5, screen_y + self.height - 20),
                        (screen_x + self.width // 2 + 5, screen_y + self.height - 20)
                    ]
                else:
                    # Up arrow
                    arrow_points = [
                        (screen_x + self.width // 2, screen_y + 10),
                        (screen_x + self.width // 2 - 5, screen_y + 20),
                        (screen_x + self.width // 2 + 5, screen_y + 20)
                    ]
            pygame.draw.polygon(screen, arrow_color, arrow_points)

