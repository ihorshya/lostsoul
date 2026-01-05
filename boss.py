"""
Boss entity - spider that chases the player
"""
import pygame
import math
import config


class Boss:
    """Represents the boss spider that chases the player"""
    
    def __init__(self, x, y):
        """
        Initialize the boss
        
        Args:
            x: Starting X position
            y: Starting Y position
        """
        self.x = x
        self.y = y
        self.size = config.BOSS_SIZE
        self.vx = 0
        self.vy = 0
        self.health = config.BOSS_MAX_HEALTH
        self.max_health = config.BOSS_MAX_HEALTH
        self.speed = config.BOSS_SPEED
        self.on_ground = False
        self.on_ceiling = False
        self.gravity_reversed = False
        self.leg_animation_time = 0
        self.leg_positions = [0] * 8  # 8 legs
        
        # Movement/rest cycle
        self.can_move = True
        self.move_timer = config.BOSS_MOVE_DURATION
        self.rest_timer = 0
        
    def get_rect(self):
        """Get the collision rectangle for the boss"""
        return pygame.Rect(self.x - self.size, self.y - self.size,
                          self.size * 2, self.size * 2)
    
    def take_damage(self, amount):
        """Take damage from orb collection"""
        self.health -= amount
        if self.health < 0:
            self.health = 0
    
    def update(self, platforms, player_x, player_y):
        """
        Update boss AI and movement
        
        Args:
            platforms: List of static platforms only (boss ignores spikes and moving platforms)
            player_x: Player X position
            player_y: Player Y position
        """
        # Update movement/rest cycle
        if self.can_move:
            self.move_timer -= 1
            if self.move_timer <= 0:
                self.can_move = False
                self.rest_timer = config.BOSS_REST_DURATION
                self.vx = 0  # Stop horizontal movement
        else:
            self.rest_timer -= 1
            if self.rest_timer <= 0:
                self.can_move = True
                self.move_timer = config.BOSS_MOVE_DURATION
        
        # Only move during movement phase
        if self.can_move:
            # Calculate direction to player
            dx = player_x - self.x
            dy = player_y - self.y
            distance = math.sqrt(dx * dx + dy * dy)
            
            if distance > 0:
                # Normalize direction
                dx /= distance
                dy /= distance
                
                # Move toward player horizontally
                self.vx = dx * self.speed
                
                # If player is above and boss is on ground, try to jump or find platform above
                if dy < -50 and self.on_ground and not self.gravity_reversed:
                    # Check if there's a platform above that boss can reach
                    for platform in platforms:
                        platform_rect = platform.get_rect()
                        # If platform is above and within reach
                        if (platform_rect.bottom < self.y - 50 and
                            platform_rect.bottom > self.y - config.MAX_JUMP_HEIGHT and
                            abs(platform_rect.centerx - self.x) < config.MAX_JUMP_DISTANCE):
                            # Try to jump toward it
                            if abs(platform_rect.centerx - self.x) < 100:
                                self.vy = config.JUMP_STRENGTH * 0.8  # Slightly weaker jump
                            break
                
                # If player is below and boss is on ceiling, try to drop or find platform below
                if dy > 50 and self.on_ceiling and self.gravity_reversed:
                    # Check if there's a platform below that boss can reach
                    for platform in platforms:
                        platform_rect = platform.get_rect()
                        # If platform is below and within reach
                        if (platform_rect.top > self.y + 50 and
                            platform_rect.top < self.y + config.MAX_JUMP_HEIGHT and
                            abs(platform_rect.centerx - self.x) < config.MAX_JUMP_DISTANCE):
                            # Try to drop toward it (reverse jump)
                            if abs(platform_rect.centerx - self.x) < 100:
                                self.vy = -config.JUMP_STRENGTH * 0.8  # Reverse jump
                            break
            else:
                self.vx = 0
        else:
            # Rest phase - no horizontal movement
            self.vx = 0
        
        # Apply gravity (normal or reversed)
        # When on ceiling, apply reverse gravity to keep attached
        if self.gravity_reversed:
            if self.on_ceiling:
                # Keep attached to bottom - apply slight upward force
                self.vy = min(self.vy - config.GRAVITY, 0)  # Don't fall away
            else:
                # Falling/rising - apply reverse gravity
                self.vy -= config.GRAVITY
        else:
            self.vy += config.GRAVITY
        
        # Update position
        self.x += self.vx
        self.y += self.vy
        
        # Boundary checking
        if self.x < self.size:
            self.x = self.size
        if self.x > config.WORLD_WIDTH - self.size:
            self.x = config.WORLD_WIDTH - self.size
        if self.y < self.size:
            self.y = self.size
            self.vy = 0
        if self.y > config.WORLD_HEIGHT - self.size:
            self.y = config.WORLD_HEIGHT - self.size
            self.vy = 0
        
        # Check collision with platforms
        self.on_ground = False
        self.on_ceiling = False
        boss_rect = self.get_rect()
        
        # First, check if boss is near bottom of any platform (for attaching)
        # Only check if not already on a platform
        if not self.on_ground:
            attach_range = 50  # Range to check for platform bottom attachment
            for platform in platforms:
                platform_rect = platform.get_rect()
                
                # Check if boss is directly below platform and close enough to attach
                if (boss_rect.centerx > platform_rect.left - 20 and 
                    boss_rect.centerx < platform_rect.right + 20 and
                    boss_rect.top < platform_rect.bottom + attach_range and
                    boss_rect.top > platform_rect.bottom - 10):
                    # Boss is below platform - attach to bottom
                    self.y = platform_rect.bottom + self.size
                    self.vy = 0
                    self.on_ceiling = True
                    self.gravity_reversed = True
                    break
        
        # Then check normal collisions
        for platform in platforms:
            platform_rect = platform.get_rect()
            
            # Skip if already attached to this platform's bottom
            if (self.on_ceiling and self.gravity_reversed and
                boss_rect.centerx > platform_rect.left and 
                boss_rect.centerx < platform_rect.right and
                abs(boss_rect.top - (platform_rect.bottom + self.size)) < 5):
                continue
            
            # Check if boss overlaps with platform
            if boss_rect.colliderect(platform_rect):
                # Normal collision from top (when not upside down)
                if (not self.gravity_reversed and self.vy >= 0 and 
                    boss_rect.bottom - self.vy <= platform_rect.top + config.GROUND_TOLERANCE):
                    self.y = platform_rect.top - self.size
                    self.vy = 0
                    self.on_ground = True
                    self.gravity_reversed = False
                    continue
                
                # Collision from bottom (when upside down)
                if (self.gravity_reversed and self.vy < 0 and
                    boss_rect.top >= platform_rect.bottom - config.GROUND_TOLERANCE):
                    self.y = platform_rect.bottom + self.size
                    self.vy = 0
                    self.on_ceiling = True
                    continue
                
                # Side collisions
                if self.vx != 0:
                    if abs(boss_rect.right - platform_rect.left) < abs(boss_rect.left - platform_rect.right):
                        if self.vx > 0:
                            self.x = platform_rect.left - self.size
                    else:
                        if self.vx < 0:
                            self.x = platform_rect.right + self.size
                    self.vx = 0
        
        # Keep boss within platform bounds when on ceiling (only at edges)
        if self.on_ceiling and self.gravity_reversed:
            for platform in platforms:
                platform_rect = platform.get_rect()
                # Check if boss is attached to this platform's bottom
                if (abs(boss_rect.top - (platform_rect.bottom + self.size)) < 10 and
                    boss_rect.centerx > platform_rect.left - 20 and 
                    boss_rect.centerx < platform_rect.right + 20):
                    # Keep boss within platform horizontal bounds (only constrain at edges)
                    if boss_rect.left < platform_rect.left:
                        self.x = platform_rect.left + self.size
                        self.vx = 0  # Stop at edge
                    elif boss_rect.right > platform_rect.right:
                        self.x = platform_rect.right - self.size
                        self.vx = 0  # Stop at edge
                    # Maintain attachment to bottom
                    self.y = platform_rect.bottom + self.size
                    self.vy = 0
                    break
        
        # If not on platform, gradually reset gravity (but allow transition)
        if not self.on_ground and not self.on_ceiling:
            # Only reset if falling/rising away from platforms
            if self.gravity_reversed and self.vy > 5:
                # Falling down while upside down - reset to normal
                self.gravity_reversed = False
                self.on_ceiling = False
            elif not self.gravity_reversed and self.vy < -5:
                # Rising up while normal - could attach to bottom
                pass  # Keep current state, might attach soon
        
        # Update leg animation
        if abs(self.vx) > 0.1:
            self.leg_animation_time += 1
    
    def draw(self, screen, camera_x=0, camera_y=0):
        """
        Draw the boss spider on the screen
        
        Args:
            screen: Pygame surface to draw on
            camera_x: Camera X offset
            camera_y: Camera Y offset
        """
        screen_x = self.x - camera_x
        screen_y = self.y - camera_y
        
        # Only draw if boss is visible on screen
        if (screen_x + self.size * 2 > 0 and screen_x - self.size * 2 < screen.get_width() and
            screen_y + self.size * 2 > 0 and screen_y - self.size * 2 < screen.get_height()):
            
            # Determine rotation (180 degrees if upside down)
            rotation = 180 if self.gravity_reversed else 0
            
            # Create surface for boss
            boss_surface = pygame.Surface((self.size * 3, self.size * 3), pygame.SRCALPHA)
            boss_surface.fill((0, 0, 0, 0))
            
            center_x = self.size * 1.5
            center_y = self.size * 1.5
            
            # Draw spider body (oval)
            body_rect = pygame.Rect(center_x - self.size, center_y - self.size * 0.6,
                                   self.size * 2, self.size * 1.2)
            pygame.draw.ellipse(boss_surface, (30, 30, 30), body_rect)
            pygame.draw.ellipse(boss_surface, (50, 50, 50), body_rect, 2)
            
            # Draw 8 legs
            leg_length = self.size * 0.8
            leg_width = 3
            leg_angle_offset = self.leg_animation_time * 0.1 if abs(self.vx) > 0.1 else 0
            
            for i in range(8):
                # Calculate leg position around body
                base_angle = (i * math.pi * 2 / 8) + leg_angle_offset
                if i % 2 == 0:
                    # Alternate legs for walking animation
                    base_angle += math.sin(self.leg_animation_time * 0.2) * 0.3
                else:
                    base_angle -= math.sin(self.leg_animation_time * 0.2) * 0.3
                
                # Leg start position (on body edge)
                leg_start_x = center_x + math.cos(base_angle) * self.size * 0.8
                leg_start_y = center_y + math.sin(base_angle) * self.size * 0.6
                
                # Leg end position
                leg_end_x = leg_start_x + math.cos(base_angle) * leg_length
                leg_end_y = leg_start_y + math.sin(base_angle) * leg_length
                
                # Draw leg
                pygame.draw.line(boss_surface, (20, 20, 20),
                                (int(leg_start_x), int(leg_start_y)),
                                (int(leg_end_x), int(leg_end_y)), leg_width)
            
            # Draw glowing red eyes
            eye_size = 4
            num_eyes = 4
            for i in range(num_eyes):
                eye_angle = (i * math.pi * 2 / num_eyes)
                eye_x = center_x + math.cos(eye_angle) * self.size * 0.4
                eye_y = center_y + math.sin(eye_angle) * self.size * 0.3
                
                # Glowing effect
                glow_alpha = int(200 + 55 * math.sin(self.leg_animation_time * 0.3))
                glow_surface = pygame.Surface((eye_size * 4, eye_size * 4), pygame.SRCALPHA)
                pygame.draw.circle(glow_surface, (255, 0, 0, glow_alpha),
                                 (eye_size * 2, eye_size * 2), eye_size * 2)
                boss_surface.blit(glow_surface, (eye_x - eye_size * 2, eye_y - eye_size * 2))
                
                # Eye
                pygame.draw.circle(boss_surface, (255, 50, 50),
                                 (int(eye_x), int(eye_y)), eye_size)
                pygame.draw.circle(boss_surface, (255, 0, 0),
                                 (int(eye_x), int(eye_y)), eye_size // 2)
            
            # Rotate if upside down
            if rotation != 0:
                boss_surface = pygame.transform.rotate(boss_surface, rotation)
            
            # Blit to screen
            rotated_rect = boss_surface.get_rect(center=(int(screen_x), int(screen_y)))
            screen.blit(boss_surface, rotated_rect)
            
            # Draw rest indicator (when resting)
            if not self.can_move:
                rest_font = pygame.font.Font(None, 24)
                rest_text = rest_font.render("RESTING", True, (255, 200, 0))
                rest_rect = rest_text.get_rect(center=(int(screen_x), int(screen_y) - self.size * 2))
                screen.blit(rest_text, rest_rect)

