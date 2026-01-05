"""
Particle system for firecracker celebration effect
"""
import pygame
import random
import math
import config


class Particle:
    """Individual particle for firecracker effect"""
    
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.color = color
        self.vx = random.uniform(-8, 8)
        self.vy = random.uniform(-10, -5)
        self.lifetime = random.randint(30, 60)
        self.max_lifetime = self.lifetime
        self.size = random.randint(3, 6)
        self.gravity = 0.3
    
    def update(self):
        """Update particle position and lifetime"""
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.lifetime -= 1
        return self.lifetime > 0
    
    def draw(self, screen):
        """Draw the particle"""
        if self.lifetime > 0:
            # Fade out as particle ages
            alpha = int(255 * (self.lifetime / self.max_lifetime))
            color_with_alpha = (*self.color, alpha)
            
            # Create a surface for the particle with alpha
            particle_surface = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            pygame.draw.circle(particle_surface, color_with_alpha, 
                             (self.size, self.size), self.size)
            screen.blit(particle_surface, (self.x - self.size, self.y - self.size))


class Firecracker:
    """Firecracker explosion effect"""
    
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.particles = []
        self.active = True
        
        # Create particles with various colors (firecracker colors)
        colors = [
            (255, 100, 100),  # Red
            (255, 200, 100),  # Orange
            (255, 255, 100),  # Yellow
            (100, 255, 100),  # Green
            (100, 200, 255),  # Blue
            (200, 100, 255),  # Purple
            (255, 255, 255),  # White
        ]
        
        # Create multiple bursts
        for _ in range(3):
            for _ in range(20):
                color = random.choice(colors)
                # Add some random offset for multiple bursts
                offset_x = random.uniform(-20, 20)
                offset_y = random.uniform(-20, 20)
                self.particles.append(Particle(x + offset_x, y + offset_y, color))
    
    def update(self):
        """Update all particles"""
        if not self.active:
            return False
        
        # Update particles
        self.particles = [p for p in self.particles if p.update()]
        
        # Check if all particles are gone
        if len(self.particles) == 0:
            self.active = False
            return False
        
        return True
    
    def draw(self, screen, camera_x=0, camera_y=0):
        """Draw all particles with camera offset"""
        for particle in self.particles:
            # Apply camera offset when drawing
            screen_x = particle.x - camera_x
            screen_y = particle.y - camera_y
            # Only draw if visible
            if (screen_x > -50 and screen_x < screen.get_width() + 50 and
                screen_y > -50 and screen_y < screen.get_height() + 50):
                # Temporarily set position for drawing
                orig_x, orig_y = particle.x, particle.y
                particle.x = screen_x
                particle.y = screen_y
                particle.draw(screen)
                particle.x, particle.y = orig_x, orig_y


class FirecrackerSystem:
    """Manages multiple firecracker explosions"""
    
    def __init__(self):
        self.firecrackers = []
        self.timer = 0
    
    def add_explosion(self, x, y):
        """Add a new firecracker explosion"""
        self.firecrackers.append(Firecracker(x, y))
    
    def create_celebration(self, center_x, center_y, screen_width, screen_height):
        """Create a celebration effect with multiple explosions"""
        # Create explosions in a pattern
        num_explosions = 8
        for i in range(num_explosions):
            angle = (2 * math.pi * i) / num_explosions
            radius = min(screen_width, screen_height) * 0.3
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)
            self.add_explosion(x, y)
        
        # Also add one at the center
        self.add_explosion(center_x, center_y)
    
    def update(self):
        """Update all firecrackers"""
        self.firecrackers = [f for f in self.firecrackers if f.update()]
        self.timer += 1
    
    def draw(self, screen, camera_x=0, camera_y=0):
        """Draw all firecrackers with camera offset"""
        for firecracker in self.firecrackers:
            firecracker.draw(screen, camera_x, camera_y)
    
    def is_active(self):
        """Check if any firecrackers are still active"""
        return len(self.firecrackers) > 0

