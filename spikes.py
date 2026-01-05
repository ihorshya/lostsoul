"""
Spikes class for the Lost Soul Platformer game
"""
import pygame
import config


class Spikes:
    """Represents deadly spikes that kill the player on contact"""
    
    def __init__(self, x, y, width, direction="up"):
        """
        Initialize spikes
        
        Args:
            x: X position (left edge)
            y: Y position (top of platform for up spikes, will be adjusted to sit on top)
            width: Width of the spike platform
            direction: "up" for spikes pointing up, "down" for pointing down
        """
        self.x = x
        self.width = width
        self.height = 20  # Height of the base platform
        self.direction = direction
        self.spike_height = 15
     # Height of individual spikes
        
        # For "up" spikes, position them directly on the platform surface
        if direction == "up":
            # Spikes sit directly on platform surface (no base)
            self.y = y
        else:
            # For "down" spikes, y is the top edge
            self.y = y
        
    def get_rect(self):
        """Get the collision rectangle for these spikes"""
        # For "up" spikes, collision is just the spike height (no base)
        # Spikes extend upward from platform surface
        if self.direction == "up":
            # Collision includes spikes extending upward from platform surface
            return pygame.Rect(self.x, self.y - self.spike_height, self.width, self.spike_height)
        else:
            # For "down" spikes, collision includes base + spikes (extend downward)
            return pygame.Rect(self.x, self.y, self.width, self.height + self.spike_height)
    
    def draw(self, screen, camera_x=0, camera_y=0):
        """
        Draw the spikes on the screen
        
        Args:
            screen: Pygame surface to draw on
            camera_x: Camera X offset
            camera_y: Camera Y offset
        """
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        # Only draw if spikes are visible on screen
        # For "up" spikes, extend visibility check to include spike height
        visible_height = self.spike_height if self.direction == "up" else self.height + self.spike_height
        if (screen_x + self.width > 0 and screen_x < screen.get_width() and
            screen_y + visible_height > 0 and screen_y < screen.get_height()):
            
            # Draw spikes (no base platform)
            spike_spacing = 20  # Space between spike tips
            num_spikes = int(self.width / spike_spacing)
            
            if self.direction == "up":
                # Spikes pointing up - directly on platform surface, no base
                # screen_y is the platform surface (platform.y)
                for i in range(num_spikes + 1):
                    spike_x = screen_x + (i * spike_spacing)
                    if spike_x < screen_x + self.width:
                        # Draw triangle spike pointing upward from platform surface
                        # Point is at the top (smallest y value), base is at bottom (larger y value)
                        spike_points = [
                            (spike_x, screen_y - self.spike_height),  # Top point of spike (pointing up)
                            (spike_x - 8, screen_y),  # Left base point on platform
                            (spike_x + 8, screen_y)   # Right base point on platform
                        ]
                        pygame.draw.polygon(screen, config.SPIKES_COLOR, spike_points)
                        pygame.draw.polygon(screen, config.SPIKES_BORDER_COLOR, spike_points, 1)
            else:
                # Spikes pointing down
                for i in range(num_spikes + 1):
                    spike_x = screen_x + (i * spike_spacing)
                    if spike_x < screen_x + self.width:
                        # Draw triangle spike pointing down
                        spike_points = [
                            (spike_x, screen_y),
                            (spike_x - 8, screen_y + self.spike_height),
                            (spike_x + 8, screen_y + self.spike_height)
                        ]
                        pygame.draw.polygon(screen, config.SPIKES_COLOR, spike_points)
                        pygame.draw.polygon(screen, config.SPIKES_BORDER_COLOR, spike_points, 1)

