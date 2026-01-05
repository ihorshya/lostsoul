"""
Background system with multiple theme options
"""
import pygame
import random
import math


class Background:
    """Base background class"""
    
    def __init__(self, screen_width, screen_height):
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.time = 0
    
    def update(self):
        """Update background animation"""
        self.time += 1
    
    def draw(self, screen):
        """Draw the background"""
        pass


class VoidBackground(Background):
    """Dark void with stars and nebula"""
    
    def __init__(self, screen_width, screen_height):
        super().__init__(screen_width, screen_height)
        self.stars = []
        # Generate random stars
        for _ in range(200):
            self.stars.append({
                'x': random.randint(0, screen_width),
                'y': random.randint(0, screen_height),
                'size': random.randint(1, 2),
                'brightness': random.randint(100, 255)
            })
    
    def draw(self, screen):
        # Dark purple/black base
        screen.fill((5, 5, 15))
        
        # Draw stars
        for star in self.stars:
            # Twinkling effect
            twinkle = int(127 + 128 * math.sin(self.time * 0.1 + star['x'] * 0.01))
            color = (twinkle, twinkle, twinkle)
            pygame.draw.circle(screen, color, (star['x'], star['y']), star['size'])
        
        # Draw nebula clouds
        for i in range(3):
            x = (self.screen_width // 3) * (i + 1)
            y = self.screen_height // 2
            radius = 200 + 50 * math.sin(self.time * 0.02 + i)
            # Purple nebula
            nebula_surface = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            for j in range(5):
                alpha = 30 - j * 5
                pygame.draw.circle(nebula_surface, (80 + j * 10, 20 + j * 5, 100 + j * 10, alpha),
                                 (radius, radius), radius - j * 20)
            screen.blit(nebula_surface, (x - radius, y - radius))


class UnderworldBackground(Background):
    """Hellish underworld with fire and lava"""
    
    def __init__(self, screen_width, screen_height):
        super().__init__(screen_width, screen_height)
        self.lava_particles = []
        for _ in range(50):
            self.lava_particles.append({
                'x': random.randint(0, screen_width),
                'y': screen_height - random.randint(0, 100),
                'size': random.randint(2, 5),
                'speed': random.uniform(0.5, 2)
            })
    
    def draw(self, screen):
        # Dark red base
        screen.fill((20, 5, 5))
        
        # Draw lava glow at bottom
        for y in range(self.screen_height - 150, self.screen_height):
            intensity = int(100 * (1 - (self.screen_height - y) / 150))
            color = (intensity, intensity // 3, 0)
            pygame.draw.line(screen, color, (0, y), (self.screen_width, y))
        
        # Draw fire particles
        for particle in self.lava_particles:
            particle['y'] -= particle['speed']
            particle['x'] += random.uniform(-1, 1)
            if particle['y'] < self.screen_height - 200:
                particle['y'] = self.screen_height - random.randint(0, 50)
                particle['x'] = random.randint(0, self.screen_width)
            
            # Fire color gradient
            dist_from_bottom = self.screen_height - particle['y']
            if dist_from_bottom < 100:
                r = 255
                g = int(100 + dist_from_bottom * 1.5)
                b = 0
            else:
                r = int(255 - (dist_from_bottom - 100) * 2)
                g = int(250 - (dist_from_bottom - 100) * 1.5)
                b = 0
            
            pygame.draw.circle(screen, (max(0, r), max(0, g), max(0, b)),
                             (int(particle['x']), int(particle['y'])), particle['size'])


class GraveyardBackground(Background):
    """Spooky graveyard with tombstones and mist"""
    
    def __init__(self, screen_width, screen_height):
        super().__init__(screen_width, screen_height)
        self.tombstones = []
        for _ in range(15):
            self.tombstones.append({
                'x': random.randint(0, screen_width),
                'y': screen_height - random.randint(50, 150),
                'width': random.randint(30, 60),
                'height': random.randint(40, 80)
            })
        self.mist_particles = []
        for _ in range(30):
            self.mist_particles.append({
                'x': random.randint(0, screen_width),
                'y': random.randint(0, screen_height),
                'size': random.randint(40, 100),
                'speed': random.uniform(0.2, 0.8)
            })
    
    def draw(self, screen):
        # Dark gray-green base
        screen.fill((15, 20, 15))
        
        # Draw ground
        pygame.draw.rect(screen, (25, 30, 25),
                        (0, self.screen_height - 50, self.screen_width, 50))
        
        # Draw tombstones
        for tomb in self.tombstones:
            # Tombstone body
            pygame.draw.rect(screen, (80, 80, 80),
                          (tomb['x'], tomb['y'], tomb['width'], tomb['height']))
            # Tombstone top (rounded)
            pygame.draw.ellipse(screen, (80, 80, 80),
                              (tomb['x'] - 5, tomb['y'] - 10, tomb['width'] + 10, 20))
            # Cross or R.I.P. text area
            pygame.draw.rect(screen, (60, 60, 60),
                          (tomb['x'] + tomb['width'] // 2 - 2, tomb['y'] + 5, 4, tomb['height'] - 10))
        
        # Draw mist/fog
        for mist in self.mist_particles:
            mist['x'] += mist['speed'] * math.sin(self.time * 0.01)
            if mist['x'] > self.screen_width:
                mist['x'] = -mist['size']
            
            mist_surface = pygame.Surface((mist['size'] * 2, mist['size']), pygame.SRCALPHA)
            pygame.draw.ellipse(mist_surface, (100, 100, 120, 80),
                              (0, 0, mist['size'] * 2, mist['size']))
            screen.blit(mist_surface, (mist['x'] - mist['size'], mist['y']))


class ForestBackground(Background):
    """Dark forest at night with trees and moonlight"""
    
    def __init__(self, screen_width, screen_height):
        super().__init__(screen_width, screen_height)
        self.trees = []
        for _ in range(20):
            self.trees.append({
                'x': random.randint(0, screen_width),
                'height': random.randint(100, 300),
                'width': random.randint(40, 80)
            })
        self.moon_x = screen_width - 150
        self.moon_y = 100
    
    def draw(self, screen):
        # Dark blue-black base (night sky)
        screen.fill((5, 10, 20))
        
        # Draw moon
        moon_glow = pygame.Surface((120, 120), pygame.SRCALPHA)
        pygame.draw.circle(moon_glow, (200, 200, 220, 100), (60, 60), 60)
        screen.blit(moon_glow, (self.moon_x - 60, self.moon_y - 60))
        pygame.draw.circle(screen, (220, 220, 240), (self.moon_x, self.moon_y), 30)
        
        # Draw stars
        for i in range(100):
            x = (i * 37) % self.screen_width
            y = (i * 73) % (self.screen_height // 2)
            brightness = random.randint(150, 255)
            pygame.draw.circle(screen, (brightness, brightness, brightness), (x, y), 1)
        
        # Draw ground
        pygame.draw.rect(screen, (15, 25, 10),
                        (0, self.screen_height - 30, self.screen_width, 30))
        
        # Draw trees (silhouettes)
        for tree in self.trees:
            # Tree trunk
            pygame.draw.rect(screen, (20, 15, 10),
                          (tree['x'], self.screen_height - tree['height'] - 30,
                           tree['width'], tree['height']))
            # Tree top (triangle)
            points = [
                (tree['x'] + tree['width'] // 2, self.screen_height - tree['height'] - 30),
                (tree['x'] - 20, self.screen_height - tree['height'] + 50),
                (tree['x'] + tree['width'] + 20, self.screen_height - tree['height'] + 50)
            ]
            pygame.draw.polygon(screen, (10, 20, 10), points)


class CityBackground(Background):
    """Abandoned city with dark buildings and fog"""
    
    def __init__(self, screen_width, screen_height):
        super().__init__(screen_width, screen_height)
        self.buildings = []
        building_x = 0
        while building_x < screen_width:
            width = random.randint(80, 200)
            height = random.randint(200, screen_height - 100)
            self.buildings.append({
                'x': building_x,
                'width': width,
                'height': height,
                'windows': []
            })
            # Add windows
            for _ in range(random.randint(5, 15)):
                self.buildings[-1]['windows'].append({
                    'x': random.randint(10, width - 20),
                    'y': random.randint(10, height - 20),
                    'lit': random.choice([True, False])
                })
            building_x += width + random.randint(20, 50)
    
    def draw(self, screen):
        # Dark gray base
        screen.fill((15, 15, 20))
        
        # Draw buildings
        for building in self.buildings:
            # Building body
            pygame.draw.rect(screen, (30, 30, 35),
                          (building['x'], self.screen_height - building['height'],
                           building['width'], building['height']))
            
            # Draw windows
            for window in building['windows']:
                if window['lit']:
                    # Lit window (yellow)
                    pygame.draw.rect(screen, (200, 180, 100),
                                  (building['x'] + window['x'],
                                   self.screen_height - building['height'] + window['y'],
                                   8, 12))
                else:
                    # Dark window
                    pygame.draw.rect(screen, (10, 10, 15),
                                  (building['x'] + window['x'],
                                   self.screen_height - building['height'] + window['y'],
                                   8, 12))
        
        # Draw fog at bottom
        for y in range(self.screen_height - 100, self.screen_height, 10):
            alpha = int(50 * (1 - (self.screen_height - y) / 100))
            fog_surface = pygame.Surface((self.screen_width, 10), pygame.SRCALPHA)
            fog_surface.fill((100, 100, 120, alpha))
            screen.blit(fog_surface, (0, y))


def get_background(name, screen_width, screen_height):
    """Factory function to get a background by name"""
    backgrounds = {
        'void': VoidBackground,
        'underworld': UnderworldBackground,
        'graveyard': GraveyardBackground,
        'forest': ForestBackground,
        'city': CityBackground
    }
    
    bg_class = backgrounds.get(name.lower(), VoidBackground)
    return bg_class(screen_width, screen_height)

