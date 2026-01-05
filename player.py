"""
Player class representing the lost soul character
"""
import pygame
import math
import config


class Player:
    """Represents the lost soul player character"""
    
    def __init__(self, x, y, skin=0):
        """
        Initialize the player
        
        Args:
            x: Starting X position
            y: Starting Y position
            skin: Skin index (0-4)
        """
        self.x = x
        self.y = y
        self.vx = 0  # Horizontal velocity
        self.vy = 0  # Vertical velocity
        self.size = config.PLAYER_SIZE
        self.on_ground = False
        self.dashing = False
        self.dash_direction = 0  # -1 for left, 1 for right
        self.dash_timer = 0
        self.dash_cooldown_timer = 0
        self.coyote_timer = 0  # Timer for coyote time jump
        self.skin = skin  # Skin selection (0-4)
        self.animation_time = 0  # For animated skins
        
        # Animation states
        self.animation_state = "idle"  # "idle", "running", "jumping", "falling"
        self.facing_direction = 1  # 1 for right, -1 for left
        self.last_on_ground = False
        
    def get_rect(self):
        """Get the collision rectangle for the player"""
        return pygame.Rect(self.x - self.size, self.y - self.size, 
                          self.size * 2, self.size * 2)
    
    def move_left(self):
        """Move the player left"""
        self.vx = -config.MOVE_SPEED
    
    def move_right(self):
        """Move the player right"""
        self.vx = config.MOVE_SPEED
    
    def stop_horizontal(self):
        """Stop horizontal movement"""
        if not self.dashing:
            self.vx = 0
    
    def dash(self, direction):
        """
        Perform a dash in the given direction
        
        Args:
            direction: -1 for left, 1 for right
        """
        if self.dash_cooldown_timer == 0 and not self.dashing:
            self.dashing = True
            self.dash_direction = direction
            self.dash_timer = config.DASH_DURATION
            self.dash_cooldown_timer = config.DASH_COOLDOWN
    
    def jump(self):
        """Make the player jump (if on ground or within coyote time)"""
        if self.on_ground or self.coyote_timer > 0:
            self.vy = config.JUMP_STRENGTH
            self.on_ground = False
            self.coyote_timer = 0
    
    def update(self, platforms, moving_platforms=None):
        """
        Update player position and physics
        
        Args:
            platforms: List of Platform objects to check collision with
            moving_platforms: Optional list of MovingPlatform objects
        """
        if moving_platforms is None:
            moving_platforms = []
        # Update dash state
        if self.dashing:
            self.dash_timer -= 1
            if self.dash_timer <= 0:
                self.dashing = False
                self.vx = 0
        
        # Update dash cooldown
        if self.dash_cooldown_timer > 0:
            self.dash_cooldown_timer -= 1
        
        # Update coyote timer
        if self.on_ground:
            self.coyote_timer = config.COYOTE_TIME
        elif self.coyote_timer > 0:
            self.coyote_timer -= 1
        
        # Update facing direction based on movement
        if self.vx > 0:
            self.facing_direction = 1
        elif self.vx < 0:
            self.facing_direction = -1
        
        # Apply dash velocity if dashing
        if self.dashing:
            self.vx = self.dash_direction * config.DASH_SPEED
        
        # Apply gravity
        self.vy += config.GRAVITY
        
        # Update position
        self.x += self.vx
        self.y += self.vy
        
        # Boundary checking - prevent falling off world
        if self.x < self.size:
            self.x = self.size
        if self.x > config.WORLD_WIDTH - self.size:
            self.x = config.WORLD_WIDTH - self.size
        if self.y < self.size:
            self.y = self.size
            self.vy = 0
        
        # Check collision with platforms
        self.on_ground = False
        player_rect = self.get_rect()
        
        for platform in platforms:
            platform_rect = platform.get_rect()
            
            # Allow player to jump up through platforms from below
            # Only collide when falling down onto the platform (vy >= 0)
            # Skip collision if player is moving upward and below the platform
            if (self.vy < 0 and 
                player_rect.bottom < platform_rect.top and
                player_rect.top < platform_rect.top):
                # Player is jumping up through platform - allow it
                continue
            
            # First check if player is standing on top of platform (even if not colliding)
            # This handles cases where player is slightly above due to rounding
            if (player_rect.bottom >= platform_rect.top - config.GROUND_TOLERANCE and 
                player_rect.bottom <= platform_rect.top + config.GROUND_TOLERANCE + 5 and
                player_rect.right > platform_rect.left and 
                player_rect.left < platform_rect.right and
                self.vy >= -1):
                # Player is standing on platform
                self.y = platform_rect.top - self.size
                self.vy = 0
                self.on_ground = True
                self.coyote_timer = config.COYOTE_TIME
                continue
            
            # Check if player is colliding with platform
            if player_rect.colliderect(platform_rect):
                # Check if player is on top of platform (most common case)
                # Player's bottom should be near platform's top
                distance_to_top = abs(player_rect.bottom - platform_rect.top)
                
                if distance_to_top <= config.GROUND_TOLERANCE + 10 and self.vy >= -2:
                    # Player is on top of platform
                    self.y = platform_rect.top - self.size
                    self.vy = 0
                    self.on_ground = True
                    self.coyote_timer = config.COYOTE_TIME
                # Check if player hits platform from below (only when falling, not jumping up)
                elif player_rect.top < platform_rect.bottom and self.vy >= 0:
                    distance_to_bottom = abs(player_rect.top - platform_rect.bottom)
                    if distance_to_bottom < 20:  # Close to bottom
                        # Only collide if falling down, not jumping up
                        self.y = platform_rect.bottom + self.size
                        self.vy = 0
                # Check if player hits platform from the side
                elif self.vx != 0:
                    # Check which side is closer
                    if abs(player_rect.right - platform_rect.left) < abs(player_rect.left - platform_rect.right):
                        # Hitting from right side
                        if self.vx > 0:
                            self.x = platform_rect.left - self.size
                    else:
                        # Hitting from left side
                        if self.vx < 0:
                            self.x = platform_rect.right + self.size
        
        # Check collision with moving platforms
        for moving_platform in moving_platforms:
            platform_rect = moving_platform.get_rect()
            platform_velocity = moving_platform.get_velocity()
            
            # Allow player to jump up through moving platforms from below
            # Only collide when falling down onto the platform (vy >= 0)
            if (self.vy < 0 and 
                player_rect.bottom < platform_rect.top and
                player_rect.top < platform_rect.top):
                # Player is jumping up through platform - allow it
                continue
            
            # First check if player is standing on top of moving platform (even if not colliding)
            if (player_rect.bottom >= platform_rect.top - config.GROUND_TOLERANCE and 
                player_rect.bottom <= platform_rect.top + config.GROUND_TOLERANCE + 5 and
                player_rect.right > platform_rect.left and 
                player_rect.left < platform_rect.right and
                self.vy >= -1):
                # Player is standing on moving platform
                self.y = platform_rect.top - self.size
                self.vy = 0
                self.on_ground = True
                self.coyote_timer = config.COYOTE_TIME
                # Move player with platform
                self.x += platform_velocity[0]
                self.y += platform_velocity[1]
                continue
            
            # Check if player is colliding with moving platform
            if player_rect.colliderect(platform_rect):
                # Check if player is on top of moving platform
                distance_to_top = abs(player_rect.bottom - platform_rect.top)
                
                if distance_to_top <= config.GROUND_TOLERANCE + 10 and self.vy >= -2:
                    # Player is on top of moving platform
                    self.y = platform_rect.top - self.size
                    self.vy = 0
                    self.on_ground = True
                    self.coyote_timer = config.COYOTE_TIME
                    # Move player with platform
                    self.x += platform_velocity[0]
                    self.y += platform_velocity[1]
                # Check if player hits moving platform from below (only when falling, not jumping up)
                elif player_rect.top < platform_rect.bottom and self.vy >= 0:
                    distance_to_bottom = abs(player_rect.top - platform_rect.bottom)
                    if distance_to_bottom < 20:
                        self.y = platform_rect.bottom + self.size
                        self.vy = 0
                # Check if player hits moving platform from the side
                elif self.vx != 0:
                    if abs(player_rect.right - platform_rect.left) < abs(player_rect.left - platform_rect.right):
                        # Hitting from right side
                        if self.vx > 0:
                            self.x = platform_rect.left - self.size
                    else:
                        # Hitting from left side
                        if self.vx < 0:
                            self.x = platform_rect.right + self.size
        
        # Don't prevent falling through bottom - let player fall to deadly floor
        # (Death will be checked in game logic)
        
        # Update animation state
        if not self.on_ground:
            if self.vy < 0:
                self.animation_state = "jumping"
            else:
                self.animation_state = "falling"
        elif abs(self.vx) > 0.1:
            self.animation_state = "running"
        else:
            self.animation_state = "idle"
        
        # Increment animation time for frame-based animations
        self.animation_time += 1
    
    def get_skin_colors(self):
        """Get colors for the current skin"""
        self.animation_time += 1
        
        skins = {
            0: {  # Classic Blue
                'cube_color': (100, 150, 255),
                'top_color': (80, 130, 230),
                'right_color': (70, 120, 220),
                'border_color': (50, 100, 200),
                'eye_color': (255, 255, 255),
                'pupil_color': (0, 0, 0),
                'glow': False
            },
            1: {  # Fire
                'cube_color': (255, 100, 50),
                'top_color': (255, 140, 80),
                'right_color': (220, 80, 40),
                'border_color': (200, 50, 20),
                'eye_color': (255, 255, 200),
                'pupil_color': (255, 150, 0),
                'glow': True,
                'glow_color': (255, 150, 50, 100)
            },
            2: {  # Ice
                'cube_color': (150, 220, 255),
                'top_color': (180, 240, 255),
                'right_color': (120, 200, 240),
                'border_color': (80, 160, 220),
                'eye_color': (200, 240, 255),
                'pupil_color': (50, 150, 255),
                'glow': True,
                'glow_color': (100, 200, 255, 80)
            },
            3: {  # Neon
                'cube_color': (100, 255, 150),
                'top_color': (120, 255, 180),
                'right_color': (80, 240, 120),
                'border_color': (50, 200, 100),
                'eye_color': (200, 255, 200),
                'pupil_color': (0, 255, 100),
                'glow': True,
                'glow_color': (100, 255, 150, 120)
            },
            4: {  # Shadow
                'cube_color': (60, 40, 80),
                'top_color': (80, 60, 100),
                'right_color': (40, 30, 60),
                'border_color': (30, 20, 50),
                'eye_color': (150, 100, 200),
                'pupil_color': (200, 150, 255),
                'glow': True,
                'glow_color': (100, 50, 150, 100)
            }
        }
        
        return skins.get(self.skin, skins[0])
    
    def draw(self, screen):
        """
        Draw the player as a cube with eyes and animations
        
        Args:
            screen: Pygame surface to draw on
        """
        cube_size = self.size * 2
        half_size = self.size
        
        center_x = int(self.x)
        center_y = int(self.y)
        
        # Get skin colors
        colors = self.get_skin_colors()
        
        # Animation effects
        squash_stretch = 1.0
        rotation_offset = 0
        bounce_offset = 0
        
        if self.animation_state == "jumping":
            # Squash slightly when jumping
            squash_stretch = 0.9
            bounce_offset = -2
        elif self.animation_state == "falling":
            # Stretch slightly when falling
            squash_stretch = 1.1
        elif self.animation_state == "running":
            # Bounce animation when running
            bounce_offset = int(2 * math.sin(self.animation_time * 0.3))
            # Slight rotation for running effect
            rotation_offset = int(3 * math.sin(self.animation_time * 0.4)) * self.facing_direction
        
        # Apply bounce offset
        center_y += bounce_offset
        
        # Draw glow effect for certain skins
        if colors.get('glow', False) and 'glow_color' in colors:
            glow_surface = pygame.Surface((cube_size + 20, cube_size + 20), pygame.SRCALPHA)
            glow_color = colors['glow_color']
            glow_alpha = int(glow_color[3] * (0.7 + 0.3 * abs(math.sin(self.animation_time * 0.1))))
            glow_color_with_alpha = (*glow_color[:3], glow_alpha)
            pygame.draw.circle(glow_surface, glow_color_with_alpha,
                             (cube_size // 2 + 10, cube_size // 2 + 10), cube_size // 2 + 5)
            screen.blit(glow_surface, (center_x - half_size - 10, center_y - half_size - 10))
        
        # Calculate animated cube dimensions
        animated_width = int(cube_size * squash_stretch)
        animated_height = int(cube_size / squash_stretch)
        animated_half_w = animated_width // 2
        animated_half_h = animated_height // 2
        
        # Apply rotation offset for running animation
        left_offset = -animated_half_w + rotation_offset
        right_offset = animated_half_w + rotation_offset
        
        # Draw main cube body (front face) with animation
        cube_rect = pygame.Rect(center_x - animated_half_w, center_y - animated_half_h,
                               animated_width, animated_height)
        pygame.draw.rect(screen, colors['cube_color'], cube_rect)
        pygame.draw.rect(screen, colors['border_color'], cube_rect, 2)
        
        # Draw top face (3D perspective) with animation
        top_points = [
            (center_x + left_offset, center_y - animated_half_h),
            (center_x + left_offset - 5, center_y - animated_half_h - 8),
            (center_x + right_offset - 5, center_y - animated_half_h - 8),
            (center_x + right_offset, center_y - animated_half_h)
        ]
        pygame.draw.polygon(screen, colors['top_color'], top_points)
        pygame.draw.polygon(screen, colors['border_color'], top_points, 2)
        
        # Draw right face (3D perspective) with animation
        right_points = [
            (center_x + right_offset, center_y - animated_half_h),
            (center_x + right_offset - 5, center_y - animated_half_h - 8),
            (center_x + right_offset - 5, center_y + animated_half_h - 8),
            (center_x + right_offset, center_y + animated_half_h)
        ]
        pygame.draw.polygon(screen, colors['right_color'], right_points)
        pygame.draw.polygon(screen, colors['border_color'], right_points, 2)
        
        # Draw eyes on the front face with animation
        eye_size = 6
        eye_spacing = 8
        # Eyes blink occasionally
        blink = 1.0
        if (self.animation_time // 30) % 4 == 0:  # Blink every ~2 seconds
            blink = 0.3
        
        # Eyes look in direction of movement
        look_offset = self.facing_direction * 2 if abs(self.vx) > 0.1 else 0
        
        left_eye_x = center_x - eye_spacing // 2 - eye_size // 2 + look_offset
        right_eye_x = center_x + eye_spacing // 2 - eye_size // 2 + look_offset
        eye_y = center_y - 5 + bounce_offset
        
        # Left eye with blink animation
        eye_height = int(eye_size * blink)
        if eye_height > 0:
            pygame.draw.ellipse(screen, colors['eye_color'], 
                              (left_eye_x - eye_size // 2, eye_y - eye_height // 2, eye_size, eye_height))
            if blink > 0.5:  # Only draw pupil if not fully closed
                pygame.draw.circle(screen, colors['pupil_color'], (left_eye_x, eye_y), eye_size // 2)
        
        # Right eye with blink animation
        if eye_height > 0:
            pygame.draw.ellipse(screen, colors['eye_color'], 
                              (right_eye_x - eye_size // 2, eye_y - eye_height // 2, eye_size, eye_height))
            if blink > 0.5:  # Only draw pupil if not fully closed
                pygame.draw.circle(screen, colors['pupil_color'], (right_eye_x, eye_y), eye_size // 2)

