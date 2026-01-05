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
        
        # Calculate direction to player (always, for navigation decisions)
        dx = player_x - self.x
        dy = player_y - self.y
        distance = math.sqrt(dx * dx + dy * dy) if (dx != 0 or dy != 0) else 1
        
        # Get boss rect early - needed for collision and navigation checks
        boss_rect = self.get_rect()
        
        # Only move during movement phase
        if self.can_move:
            if distance > 0:
                # Normalize direction
                dx /= distance
                dy /= distance
                
                # Move toward player horizontally
                self.vx = dx * self.speed
            else:
                self.vx = 0
        else:
            # Rest phase - no horizontal movement
            self.vx = 0
        
        # Platform navigation - always check, not just during movement phase
        # This allows the boss to jump even during rest if needed
        if not self.gravity_reversed:
            # Check if we need to go up (player is above or we need to reach higher platforms)
            needs_to_go_up = dy < 0 or (self.on_ground and dy < 100)
            
            # Also check if boss is blocked by a platform and needs to jump over it
            is_blocked = False
            if self.on_ground and self.vx != 0:
                # Check if there's a platform blocking the boss's path
                for platform in platforms:
                    platform_rect = platform.get_rect()
                    # Check if platform is in front of boss and blocking movement
                    if self.vx > 0:  # Moving right
                        if (platform_rect.left > self.x and 
                            platform_rect.left < self.x + 50 and
                            platform_rect.top < self.y and
                            platform_rect.bottom > self.y - 30):
                            is_blocked = True
                            needs_to_go_up = True
                            break
                    elif self.vx < 0:  # Moving left
                        if (platform_rect.right < self.x and 
                            platform_rect.right > self.x - 50 and
                            platform_rect.top < self.y and
                            platform_rect.bottom > self.y - 30):
                            is_blocked = True
                            needs_to_go_up = True
                            break
            
            if needs_to_go_up and self.on_ground:
                # Find best platform to jump to
                best_platform = None
                best_score = float('inf')
                
                for platform in platforms:
                    platform_rect = platform.get_rect()
                    platform_top = platform_rect.top
                    platform_center_x = platform_rect.centerx
                    
                    # Check if platform is above current position
                    if platform_top < self.y - 5:  # Platform is above
                        # Calculate distances
                        horizontal_dist = abs(platform_center_x - self.x)
                        vertical_dist = self.y - platform_top
                        
                        # Check if within jump range (very lenient)
                        max_vertical = config.MAX_JUMP_HEIGHT * 1.5
                        max_horizontal = config.MAX_JUMP_DISTANCE * 1.5
                        
                        if vertical_dist <= max_vertical and horizontal_dist <= max_horizontal:
                            # Score: prefer platforms that are higher and closer to player
                            dist_to_player = abs(platform_center_x - player_x)
                            # Higher platforms get better score (negative because lower score is better)
                            score = dist_to_player * 0.3 + (self.y - platform_top) * -0.5
                            
                            if score < best_score:
                                best_score = score
                                best_platform = platform
                
                # Jump to best platform if found
                if best_platform:
                    platform_rect = best_platform.get_rect()
                    horizontal_dist = abs(platform_rect.centerx - self.x)
                    vertical_dist = self.y - platform_rect.top
                    
                    # Only jump if on ground and not already jumping upward
                    if self.on_ground and self.vy >= -2:
                        # Calculate jump strength needed
                        # Use full jump strength for better reach
                        self.vy = config.JUMP_STRENGTH * 1.0
                        
                        # Adjust horizontal velocity to help reach platform
                        if platform_rect.centerx > self.x:
                            self.vx = self.speed * 1.0
                        elif platform_rect.centerx < self.x:
                            self.vx = -self.speed * 1.0
                        
                        # Override rest phase if needed to reach platform
                        if not self.can_move:
                            self.can_move = True
                            self.move_timer = 15
        
        # If player is below, try to drop down to reach them
        if dy > 30:  # Player is below
            # If boss is on ceiling (upside down), jump down from ceiling
            if self.on_ceiling and self.gravity_reversed:
                # Check if there's a platform below that boss can reach, or if player is directly below
                target_platform = None
                for platform in platforms:
                    platform_rect = platform.get_rect()
                    if (platform_rect.top > self.y + 50 and
                        platform_rect.top < self.y + config.MAX_JUMP_HEIGHT * 1.5 and
                        abs(platform_rect.centerx - self.x) < config.MAX_JUMP_DISTANCE * 1.5):
                        target_platform = platform
                        break
                
                # If found a platform or player is significantly below, jump down
                if target_platform or dy > 80:
                    # Detach from ceiling and jump down
                    self.gravity_reversed = False
                    self.on_ceiling = False
                    # Apply downward force to jump down (positive vy since gravity is now normal)
                    self.vy = abs(config.JUMP_STRENGTH) * 0.6  # Jump down with moderate force
                    
                    # Move toward player/platform horizontally
                    if target_platform:
                        platform_rect = target_platform.get_rect()
                        if platform_rect.centerx > self.x:
                            self.vx = self.speed * 0.8
                        elif platform_rect.centerx < self.x:
                            self.vx = -self.speed * 0.8
                    else:
                        # Move toward player
                        if dx > 0:
                            self.vx = self.speed * 0.8
                        else:
                            self.vx = -self.speed * 0.8
                    
                    # Override rest phase if needed
                    if not self.can_move:
                        self.can_move = True
                        self.move_timer = 15
            
            # If boss is on ground (normal), drop off platform edge to reach player below
            elif self.on_ground and not self.gravity_reversed:
                # Check if player is significantly below (at least 50px)
                if dy > 50:
                    # Check if there's a platform below that the boss can drop to
                    best_drop_platform = None
                    best_drop_score = float('inf')
                    
                    for platform in platforms:
                        platform_rect = platform.get_rect()
                        platform_top = platform_rect.top
                        platform_center_x = platform_rect.centerx
                        
                        # Check if platform is below current position
                        if platform_top > self.y + 20:  # Platform is below
                            horizontal_dist = abs(platform_center_x - self.x)
                            vertical_dist = platform_top - self.y
                            
                            # Check if within reasonable drop range
                            if (vertical_dist <= config.MAX_JUMP_HEIGHT * 1.5 and 
                                horizontal_dist <= config.MAX_JUMP_DISTANCE * 1.5):
                                # Score: prefer platforms closer to player
                                dist_to_player = abs(platform_center_x - player_x)
                                score = dist_to_player * 0.5 + vertical_dist * 0.3
                                
                                if score < best_drop_score:
                                    best_drop_score = score
                                    best_drop_platform = platform
                    
                    # If found a platform to drop to, move toward edge and drop
                    if best_drop_platform:
                        platform_rect = best_drop_platform.get_rect()
                        # Move toward the platform horizontally
                        if platform_rect.centerx > self.x:
                            self.vx = self.speed * 0.8
                        elif platform_rect.centerx < self.x:
                            self.vx = -self.speed * 0.8
                        
                        # If boss is near the edge of current platform, allow falling
                        # Check if boss is at edge of current platform
                        on_edge = False
                        for platform in platforms:
                            platform_rect_check = platform.get_rect()
                            if (abs(self.y - (platform_rect_check.top - self.size)) < 5 and
                                boss_rect.centerx > platform_rect_check.left and
                                boss_rect.centerx < platform_rect_check.right):
                                # Check if near left or right edge
                                dist_to_left = abs(boss_rect.left - platform_rect_check.left)
                                dist_to_right = abs(boss_rect.right - platform_rect_check.right)
                                if dist_to_left < 30 or dist_to_right < 30:
                                    on_edge = True
                                    break
                        
                        # If on edge or moving toward edge, allow falling
                        if on_edge or abs(self.vx) > 0.1:
                            # Don't apply upward force - let gravity pull boss down
                            # Just ensure we're not preventing fall
                            pass
                    else:
                        # No platform found below, but player is below - move toward player horizontally
                        # and let gravity pull boss down naturally
                        if abs(dx) > 20:
                            if dx > 0:
                                self.vx = self.speed * 0.8
                            else:
                                self.vx = -self.speed * 0.8
                        
                        # Check if boss can drop off current platform edge
                        can_drop_off = False
                        for platform in platforms:
                            platform_rect_check = platform.get_rect()
                            if (abs(self.y - (platform_rect_check.top - self.size)) < 5 and
                                boss_rect.centerx > platform_rect_check.left and
                                boss_rect.centerx < platform_rect_check.right):
                                # Check if near edge
                                dist_to_left = abs(boss_rect.left - platform_rect_check.left)
                                dist_to_right = abs(boss_rect.right - platform_rect_check.right)
                                if dist_to_left < 40 or dist_to_right < 40:
                                    can_drop_off = True
                                    break
                        
                        # If can drop off, move toward edge
                        if can_drop_off:
                            if dx > 0:
                                self.vx = self.speed
                            else:
                                self.vx = -self.speed
        
        # Apply gravity (normal or reversed)
        # When on ceiling, apply reverse gravity to keep attached
        if self.gravity_reversed and self.on_ceiling:
            # Keep attached to bottom - apply slight upward force
            self.vy = min(self.vy - config.GRAVITY, 0)  # Don't fall away
        else:
            # Normal gravity - always apply downward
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
        # boss_rect already defined above
        
        # Check if player is below - if so, allow boss to drop off platforms
        player_below = (player_y - self.y) > 50
        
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
        
        # First check if boss is standing on a platform (even if not colliding)
        if not self.on_ground and not self.gravity_reversed:
            for platform in platforms:
                platform_rect = platform.get_rect()
                # Check if boss is on top of platform
                if (boss_rect.bottom >= platform_rect.top - config.GROUND_TOLERANCE and
                    boss_rect.bottom <= platform_rect.top + config.GROUND_TOLERANCE + 5 and
                    boss_rect.right > platform_rect.left and 
                    boss_rect.left < platform_rect.right and
                    self.vy >= -2):
                    # Boss is standing on platform
                    # But if player is below and boss is moving toward edge, allow falling
                    if player_below:
                        # Check if boss is near edge of platform
                        dist_to_left = abs(boss_rect.left - platform_rect.left)
                        dist_to_right = abs(boss_rect.right - platform_rect.right)
                        # If near edge (within 40px) and moving toward player, allow falling
                        if (dist_to_left < 40 or dist_to_right < 40) and abs(self.vx) > 0.1:
                            # Check if moving toward player
                            dx_to_player = player_x - self.x
                            if (dx_to_player > 0 and self.vx > 0) or (dx_to_player < 0 and self.vx < 0):
                                # Don't set on_ground - allow boss to fall off edge
                                continue
                    
                    # Boss is standing on platform
                    self.y = platform_rect.top - self.size
                    self.vy = 0
                    self.on_ground = True
                    self.gravity_reversed = False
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
            
            # Allow boss to jump up through platforms from below (like player)
            if (not self.gravity_reversed and self.vy < 0 and 
                boss_rect.top < platform_rect.bottom and
                boss_rect.bottom < platform_rect.top):
                # Boss is jumping up through platform - allow it
                continue
            
            # Check if boss overlaps with platform
            if boss_rect.colliderect(platform_rect):
                # Normal collision from top (when not upside down)
                # More lenient check - if boss is on or near platform top
                if (not self.gravity_reversed and self.vy >= -5 and 
                    (boss_rect.bottom - self.vy <= platform_rect.top + config.GROUND_TOLERANCE * 2 or
                     (boss_rect.bottom >= platform_rect.top - 5 and 
                      boss_rect.bottom <= platform_rect.top + 10 and
                      boss_rect.right > platform_rect.left and 
                      boss_rect.left < platform_rect.right))):
                    # If player is below and boss is near edge, allow falling
                    if player_below:
                        dist_to_left = abs(boss_rect.left - platform_rect.left)
                        dist_to_right = abs(boss_rect.right - platform_rect.right)
                        dx_to_player = player_x - self.x
                        # If near edge and moving toward player, allow falling
                        if ((dist_to_left < 40 or dist_to_right < 40) and 
                            abs(self.vx) > 0.1 and
                            ((dx_to_player > 0 and self.vx > 0) or (dx_to_player < 0 and self.vx < 0))):
                            # Don't set on_ground - allow boss to fall
                            continue
                    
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
                
                # Side collisions - only adjust position, don't stop movement
                # This allows the boss to continue moving and potentially jump over obstacles
                if self.vx != 0:
                    # Check if boss is actually hitting the side (not just overlapping from top/bottom)
                    # Only adjust if boss is at the side of the platform, not on top or below
                    if (boss_rect.bottom > platform_rect.top + 10 and 
                        boss_rect.top < platform_rect.bottom - 10):
                        # Boss is at the side of platform
                        if abs(boss_rect.right - platform_rect.left) < abs(boss_rect.left - platform_rect.right):
                            # Hitting from right side
                            if self.vx > 0:
                                self.x = platform_rect.left - self.size
                                # Don't stop movement - allow boss to continue or jump
                        else:
                            # Hitting from left side
                            if self.vx < 0:
                                self.x = platform_rect.right + self.size
                                # Don't stop movement - allow boss to continue or jump
        
        # Keep boss within platform bounds when on ceiling (only at edges)
        # But allow detaching if boss is jumping down (vy > 0 means falling down with normal gravity)
        if self.on_ceiling and self.gravity_reversed and self.vy <= 0:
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
                    # Maintain attachment to bottom (only if not jumping down)
                    if self.vy <= 0:
                        self.y = platform_rect.bottom + self.size
                        self.vy = 0
                    break
        
        # If not on platform, reset gravity to normal
        if not self.on_ground and not self.on_ceiling:
            # Reset gravity to normal when not attached to any platform
            if self.gravity_reversed:
                self.gravity_reversed = False
                self.on_ceiling = False
        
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

