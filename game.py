"""
Main game class for Lost Soul Platformer
"""
import pygame
import random
import math
import config
from player import Player
from game_platform import Platform
from moving_platform import MovingPlatform
from spikes import Spikes
from particles import FirecrackerSystem
from backgrounds import get_background
from boss import Boss
from orb import Orb


class Game:
    """Main game class managing game state and logic"""
    
    def __init__(self):
        """Initialize the game"""
        pygame.init()
        
        # Get display info
        display_info = pygame.display.Info()
        self.fullscreen_width = display_info.current_w
        self.fullscreen_height = display_info.current_h
        
        # Start in windowed mode
        self.fullscreen = False
        self.screen_width = config.WINDOW_WIDTH
        self.screen_height = config.WINDOW_HEIGHT
        
        # Set windowed mode initially
        self.screen = pygame.display.set_mode((self.screen_width, self.screen_height), pygame.RESIZABLE)
        pygame.display.set_caption("Lost Soul Platformer")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        
        # UI button settings
        self.button_size = 40
        self.button_spacing = 5
        
        # Game state
        self.running = True
        self.state = "menu"  # "menu", "playing", "paused", "victory", "game_over", "dead", "level_complete", "boss_fight"
        self.paused = False
        self.dev_console_open = False  # Dev console state
        self.spike_damage_enabled = True  # Dev console toggle for spike damage
        
        # Humiliating death messages
        self.death_messages = [
            "Oops! Try again!",
            "That was embarrassing...",
            "Skill issue detected!",
            "Git gud!",
            "You died! How original!",
            "Maybe try jumping?",
            "Not your best moment...",
            "Yikes! That hurt!",
            "Better luck next time!",
            "Oof! That's gotta hurt!",
            "Did you even try?",
            "Epic fail!",
            "You're not very good at this...",
            "Try harder next time!",
            "That was pathetic!",
            "L + ratio + you died",
            "Skill diff!",
            "Maybe stick to easy mode?",
            "You got rekt!",
            "Pathetic attempt!"
        ]
        self.current_death_message = ""
        self.current_level = 1
        self.max_level = 3
        
        # Input tracking
        self.shift_pressed = False
        
        # Firecracker system for celebration
        self.firecrackers = FirecrackerSystem()
        self.celebration_started = False
        
        # Portal animation
        self.portal_animation_time = 0
        
        # Background selection
        self.background_names = ['void', 'underworld', 'graveyard', 'forest', 'city']
        self.background_descriptions = [
            'Void - Dark space with stars',
            'Underworld - Fire and lava',
            'Graveyard - Spooky tombstones',
            'Forest - Night forest with moon',
            'City - Abandoned cityscape'
        ]
        self.selected_background_index = 0
        # Initialize with first background for menu preview
        self.background = get_background(self.background_names[self.selected_background_index],
                                        self.screen_width, self.screen_height)
        
        # Skin selection
        self.skin_names = ['Classic Blue', 'Fire', 'Ice', 'Neon', 'Shadow']
        self.skin_descriptions = [
            'Classic Blue - Cool and calm',
            'Fire - Burning with energy',
            'Ice - Frosty and cool',
            'Neon - Bright and electric',
            'Shadow - Dark and mysterious'
        ]
        self.selected_skin_index = 0
        self.menu_mode = "background"  # "background" or "skin"
        
        # Store menu option rectangles for mouse interaction
        self.bg_option_rects = []
        self.skin_option_rects = []
        self.hovered_bg_index = None
        self.hovered_skin_index = None
        
        # Camera system
        self.camera_x = 0
        self.camera_y = 0
        
        # World dimensions (larger than screen)
        self.world_width = config.WORLD_WIDTH
        self.world_height = config.WORLD_HEIGHT
        
        # Generate random map for current level
        self.generate_map(self.current_level)
        
        # Create player at starting position (will be set by generate_map)
        # Spawn position is set in generate_map, but initialize with safe defaults
        if not hasattr(self, 'spawn_x'):
            self.spawn_x = 100
        if not hasattr(self, 'spawn_y'):
            self.spawn_y = self.world_height - 150
        self.player = Player(self.spawn_x, self.spawn_y, self.selected_skin_index)
        
        # Create preview player for menu
        preview_x = self.screen_width - 150
        preview_y = self.screen_height // 2
        self.preview_player = Player(preview_x, preview_y, self.selected_skin_index)
        
        # Boss fight variables
        self.boss = None
        self.orbs = []
        self.orbs_collected = 0
        self.boss_spawn_timer = 0  # Timer for boss spawn delay (2 seconds = 120 frames)
    
    def update_camera(self):
        """Update camera to follow player"""
        # Center camera on player
        target_x = self.player.x - self.screen_width // 2
        target_y = self.player.y - self.screen_height // 2
        
        # Smooth camera movement (lerp)
        self.camera_x += (target_x - self.camera_x) * 0.1
        self.camera_y += (target_y - self.camera_y) * 0.1
        
        # Clamp camera to world bounds
        self.camera_x = max(0, min(self.camera_x, self.world_width - self.screen_width))
        self.camera_y = max(0, min(self.camera_y, self.world_height - self.screen_height))
    
    def generate_map(self, level=1):
        """Generate a random map with platforms and goal, ensuring a path exists
        
        Args:
            level: Difficulty level (1=easy, 2=medium, 3=hard)
        """
        self.platforms = []
        self.moving_platforms = []  # List of moving platforms
        self.spikes = []  # List of deadly spikes
        
        # Store ground platform separately (it's deadly)
        self.deadly_floor = Platform(0, self.world_height - 20, self.world_width)
        
        # Level 3 uses a grid pattern
        if level == 3:
            self._generate_grid_map()
            return
        
        # Adjust difficulty based on level
        if level == 1:
            # Easy: More path sections, easier gaps, more platforms
            num_path_sections = 12
            min_gap = 100
            max_gap_multiplier = 1.0
            num_layers = 5
            platforms_per_layer = (4, 6)
        elif level == 2:
            # Medium: Moderate difficulty
            num_path_sections = 15
            min_gap = 120
            max_gap_multiplier = 0.9
            num_layers = 4
            platforms_per_layer = (3, 5)
        else:  # level == 3
            # Hard: Fewer platforms, larger gaps, more challenging
            num_path_sections = 18
            min_gap = 140
            max_gap_multiplier = 0.8
            num_layers = 3
            platforms_per_layer = (2, 4)
        
        # Create a path from bottom-left upward toward the top
        section_width = self.world_width // num_path_sections
        
        # Starting platform near spawn (left side of world, near bottom)
        start_y = self.world_height - 150
        start_platform = Platform(0, start_y, 200)
        self.platforms.append(start_platform)
        
        # Set spawn position on top of starting platform
        self.spawn_x = 100  # Center of starting platform
        self.spawn_y = start_y - config.PLAYER_SIZE  # On top of platform
        
        # Create path platforms progressing upward and across
        current_x = 200
        current_y = start_y
        path_platforms = []
        
        # Target: reach near the top of the world
        target_y = 200  # Near top
        total_height_to_climb = start_y - target_y
        height_per_section = total_height_to_climb / num_path_sections
        
        for i in range(num_path_sections - 1):
            # Progress upward gradually - ensure we always go up
            target_section_y = start_y - (height_per_section * (i + 1))
            
            # Calculate safe upward movement
            # Always move up, but not too much at once
            max_upward = min(config.MAX_HEIGHT_DIFF, current_y - 100)  # Don't go above top
            min_upward = 30  # Always move up at least a little
            
            if max_upward < min_upward:
                max_upward = min_upward
            
            # Move upward by a reasonable amount
            upward_movement = random.randint(min_upward, max_upward)
            next_y = current_y - upward_movement
            next_y = max(100, next_y)  # Don't go above top
            
            # Ensure platforms are close enough to jump between
            platform_width = random.randint(config.MIN_PLATFORM_WIDTH, config.MAX_PLATFORM_WIDTH)
            
            # Calculate maximum safe gap based on height difference
            height_diff = abs(next_y - current_y)
            # When going up, we need smaller gaps
            # Formula: max_gap decreases as height_diff increases
            if height_diff > 0:
                max_gap = config.MAX_JUMP_DISTANCE - int(height_diff * 0.6)
            else:
                max_gap = config.MAX_JUMP_DISTANCE
            
            max_gap = max(min_gap, min(int(max_gap * max_gap_multiplier), config.MAX_JUMP_DISTANCE))
            gap = random.randint(min_gap, max_gap)
            
            next_x = current_x + gap
            
            # Make sure we don't go too far right
            if next_x + platform_width > self.world_width - 200:
                # If we're running out of space, we can go back left a bit
                # or just place it closer
                next_x = min(self.world_width - platform_width - 200, current_x + 100)
            
            path_platforms.append((next_x, next_y, platform_width))
            current_x = next_x + platform_width
            current_y = next_y
        
        # Create the path platforms
        for x, y, width in path_platforms:
            self.platforms.append(Platform(x, y, width))
        
        # Add intermediate platforms if the path doesn't reach high enough
        if path_platforms:
            last_path_y = path_platforms[-1][1]
            if last_path_y > 400:  # If we're still too low
                # Add a few more platforms to reach higher
                current_x = path_platforms[-1][0] + path_platforms[-1][2]
                current_y = last_path_y
                
                while current_y > 250 and current_x < self.world_width - 300:
                    # Move up and across
                    next_y = current_y - random.randint(80, config.MAX_HEIGHT_DIFF)
                    next_y = max(200, next_y)
                    
                    platform_width = random.randint(config.MIN_PLATFORM_WIDTH, config.MAX_PLATFORM_WIDTH)
                    gap = random.randint(100, config.MAX_JUMP_DISTANCE - 50)
                    next_x = current_x + gap
                    
                    if next_x + platform_width > self.world_width - 200:
                        break
                    
                    self.platforms.append(Platform(next_x, next_y, platform_width))
                    path_platforms.append((next_x, next_y, platform_width))
                    current_x = next_x + platform_width
                    current_y = next_y
        
        # Final platform near the top center (where portal will be)
        # Ensure it's reachable from the last path platform
        # Use the most recent platform (in case we added intermediate ones)
        if path_platforms:
            # Get the last platform from the actual platforms list or path_platforms
            last_platform_x, last_platform_y, last_platform_width = path_platforms[-1]
            last_platform_right = last_platform_x + last_platform_width
            last_platform_center_x = last_platform_x + last_platform_width // 2
            
            # Place final platform near top center, but ensure it's reachable
            final_platform_width = 300  # Wider platform for easier landing
            target_x = self.world_width // 2
            
            # Calculate safe position - ensure gap is jumpable
            gap_to_target = abs(target_x - last_platform_right)
            
            if gap_to_target <= config.MAX_JUMP_DISTANCE:
                # Target is reachable
                final_platform_x = target_x - final_platform_width // 2
            else:
                # Place it closer to last platform but still near center
                if target_x > last_platform_right:
                    # Target is to the right
                    final_platform_x = last_platform_right + config.MAX_JUMP_DISTANCE - 100
                else:
                    # Target is to the left
                    final_platform_x = last_platform_right - config.MAX_JUMP_DISTANCE - final_platform_width + 100
                
                # Clamp to world bounds
                final_platform_x = max(100, min(self.world_width - final_platform_width - 100, final_platform_x))
            
            # Place near top, ensure it's reachable (can go up a bit more)
            height_diff_to_top = last_platform_y - 150
            if height_diff_to_top <= config.MAX_HEIGHT_DIFF:
                # Can reach top from last platform
                final_platform_y = 150
            else:
                # Can't reach top in one jump, place it closer
                final_platform_y = last_platform_y - config.MAX_HEIGHT_DIFF
                final_platform_y = max(150, final_platform_y)
        else:
            # Fallback if no path platforms
            final_platform_x = self.world_width // 2 - 150
            final_platform_y = 200
            final_platform_width = 300
        
        self.platforms.append(Platform(final_platform_x, final_platform_y, final_platform_width))
        
        # Add multiple layers of platforms at different heights
        # Layers are 310px apart
        layer_spacing = 310
        
        for layer in range(num_layers):
            layer_y = 200 + (layer * layer_spacing)
            
            # Add platforms per layer based on difficulty
            platforms_count = random.randint(platforms_per_layer[0], platforms_per_layer[1])
            for _ in range(platforms_count):
                x = random.randint(100, self.world_width - 350)
                width = random.randint(config.MIN_PLATFORM_WIDTH, config.MAX_PLATFORM_WIDTH)
                
                # Check if it overlaps too much with existing platforms
                overlap = False
                for existing_platform in self.platforms:
                    existing_rect = existing_platform.get_rect()
                    new_rect = pygame.Rect(x, layer_y, width, config.PLATFORM_HEIGHT)
                    
                    # Check if too close horizontally
                    if abs(existing_rect.centerx - new_rect.centerx) < config.PLATFORM_SPACING_X:
                        overlap = True
                        break
                
                if not overlap:
                    self.platforms.append(Platform(x, layer_y, width))
        
        # Add some additional random platforms for variety (fewer on harder levels)
        if level == 1:
            num_extra_platforms = random.randint(8, 12)
        elif level == 2:
            num_extra_platforms = random.randint(5, 8)
        else:  # level == 3
            num_extra_platforms = random.randint(3, 6)
        
        for _ in range(num_extra_platforms):
            x = random.randint(50, self.world_width - 250)
            y = random.randint(150, self.world_height - 200)
            width = random.randint(config.MIN_PLATFORM_WIDTH, config.MAX_PLATFORM_WIDTH)
            
            # Check if it overlaps too much with existing platforms
            overlap = False
            for existing_platform in self.platforms:
                existing_rect = existing_platform.get_rect()
                new_rect = pygame.Rect(x, y, width, config.PLATFORM_HEIGHT)
                
                # Check if too close horizontally and vertically
                if (abs(existing_rect.centerx - new_rect.centerx) < config.PLATFORM_SPACING_X and
                    abs(existing_rect.centery - new_rect.centery) < config.PLATFORM_SPACING_Y):
                    overlap = True
                    break
            
                if not overlap:
                    self.platforms.append(Platform(x, y, width))
        
        # Generate spikes with increasing difficulty
        # Each platform has a chance to have spikes based on level
        if level == 1:
            spike_chance = 0.15  # 15% chance per platform
        elif level == 2:
            spike_chance = 0.25  # 25% chance per platform
        else:  # level == 3
            spike_chance = 0.60  # 60% chance per platform
        
        # Iterate through all platforms and add spikes based on probability
        for platform in self.platforms:
            # Skip spawn platform - never add spikes to it to prevent instant death
            # Check by position (spawn platform is at x=0, y=start_y)
            if (abs(platform.x - 0) < 5 and 
                abs(platform.y - (self.world_height - 150)) < 5):
                continue
            
            # Skip portal platform - never add spikes to it
            # Check by position (portal is above final_platform)
            if (abs(platform.x - final_platform_x) < platform.width // 2 + 10 and 
                abs(platform.y - final_platform_y) < 10):
                continue
                
            # Check if this platform should have spikes
            if random.random() < spike_chance:
                # Leave 50 pixels of space on each edge
                edge_space = 50
                available_width = platform.width - (2 * edge_space)
                
                # Only add spikes if platform is wide enough
                if available_width >= 60:  # Minimum spike width
                    # Calculate spike width (use available space, but at least 60px)
                    min_spike_width = 60
                    max_spike_width = available_width
                    spike_width = random.randint(min_spike_width, max(max_spike_width, min_spike_width))
                    
                    # Center the spikes in the available space
                    spike_x = platform.x + edge_space + (available_width - spike_width) // 2
                    
                    # Check if spikes already exist here (avoid duplicates)
                    overlap = False
                    for existing_spike in self.spikes:
                        if (abs(existing_spike.x - spike_x) < 30 and 
                            abs(existing_spike.y - platform.y) < 30):
                            overlap = True
                            break
                    
                    if not overlap:
                        # Pass platform.y (top of platform), Spikes will position itself on top
                        self.spikes.append(Spikes(spike_x, platform.y, spike_width, "up"))
        
        # Add ceiling spikes on harder levels
        if level >= 2:
            num_ceiling_spikes = random.randint(2, 4) if level == 2 else random.randint(4, 8)
            for _ in range(num_ceiling_spikes):
                x = random.randint(200, self.world_width - 200)
                y = random.randint(100, 400)  # Upper part of world
                width = random.randint(80, 200)
                
                # Check overlap
                overlap = False
                for existing_spike in self.spikes:
                    if abs(existing_spike.x - x) < 100 and abs(existing_spike.y - y) < 50:
                        overlap = True
                        break
                
                if not overlap:
                    # Ceiling spikes point down
                    self.spikes.append(Spikes(x, y, width, "down"))
        
        # Add moving platforms with increasing difficulty
        if level == 1:
            num_moving_platforms = random.randint(2, 4)
        elif level == 2:
            num_moving_platforms = random.randint(4, 6)
        else:  # level == 3
            num_moving_platforms = random.randint(6, 8)
        
        for _ in range(num_moving_platforms):
            # Choose random position
            x = random.randint(300, self.world_width - 300)
            y = random.randint(200, self.world_height - 300)
            width = random.randint(120, 200)
            
            # Random direction and parameters
            direction = random.choice(["horizontal", "vertical"])
            distance = random.randint(150, 300)
            speed = random.uniform(1.5, 3.0) if level == 1 else random.uniform(2.0, 4.0) if level == 2 else random.uniform(2.5, 5.0)
            
            # Check overlap with existing platforms and spikes
            overlap = False
            new_rect = pygame.Rect(x, y, width, config.PLATFORM_HEIGHT)
            
            for platform in self.platforms:
                if new_rect.colliderect(platform.get_rect()):
                    overlap = True
                    break
            
            for spike in self.spikes:
                if new_rect.colliderect(spike.get_rect()):
                    overlap = True
                    break
            
            if not overlap:
                self.moving_platforms.append(MovingPlatform(x, y, width, direction, distance, speed))
        
        # Place goal at the top, above the final platform
        self.goal_x = final_platform_x + final_platform_width // 2
        self.goal_y = max(50, final_platform_y - 80)  # Above the final platform, near top
        self.goal_size = config.GOAL_SIZE
    
    def _generate_grid_map(self):
        """Generate a minimalist grid pattern of platforms for level 3"""
        # Grid parameters - cleaner, more uniform layout
        # Spacing must be within jump distance (MAX_JUMP_DISTANCE = 180, MAX_JUMP_HEIGHT = 280)
        # For diagonal jumps, need to account for both horizontal and vertical distance
        grid_cols = 12  # Number of columns
        grid_rows = 12   # Number of rows - increased for more vertical space
        platform_width = 200  # Wider platforms for cleaner look
        horizontal_spacing = 180 # Horizontal distance between platforms
        vertical_spacing = 140
        # Vertical distance between platforms
        
        # Calculate starting position (centered in world)
        # Account for full grid width: (grid_cols - 1) * spacing + platform_width
        total_grid_width = ((grid_cols - 1) * horizontal_spacing) + platform_width
        start_x = (self.world_width - total_grid_width) // 2
        # Start lower to accommodate more rows - calculate based on total grid height
        total_grid_height = ((grid_rows - 1) * vertical_spacing) + config.PLATFORM_HEIGHT
        start_y = max(150, (self.world_height - total_grid_height) // 2)  # Center vertically or start at 150, whichever is higher
        
        # Find spawn platform position first
        bottom_row = grid_rows - 1
        if bottom_row % 2 == 0:
            # Even row - spawn on column 0
            spawn_col = 0
        else:
            # Odd row - spawn on column 1
            spawn_col = 1
        
        spawn_platform_x = start_x + (spawn_col * horizontal_spacing)
        spawn_platform_y = start_y + (bottom_row * vertical_spacing)
        
        # Create spawn platform first (guaranteed to exist, no spikes)
        spawn_platform = Platform(spawn_platform_x, spawn_platform_y, platform_width)
        self.platforms.append(spawn_platform)
        
        # Create grid of platforms in diagonal/checkerboard pattern
        # Platforms are arranged diagonally so player can jump from one to the next
        for row in range(grid_rows):
            for col in range(grid_cols):
                # Skip spawn platform position (already created)
                if row == bottom_row and col == spawn_col:
                    continue
                    
                # Create diagonal pattern - alternate columns per row
                # Row 0: columns 0, 2, 4, 6, 8, 10 (even columns)
                # Row 1: columns 1, 3, 5, 7, 9, 11 (odd columns)
                # Row 2: columns 0, 2, 4, 6, 8, 10 (even columns)
                # etc.
                if (row % 2 == 0 and col % 2 == 0) or (row % 2 == 1 and col % 2 == 1):
                    x = start_x + (col * horizontal_spacing)
                    y = start_y + (row * vertical_spacing)
                    
                    # Create platform
                    self.platforms.append(Platform(x, y, platform_width))
        
        # Set spawn position on top of the spawn platform
        # Make sure player is safely above the platform with some clearance
        if spawn_platform:
            self.spawn_x = spawn_platform.x + (spawn_platform.width // 2)
            self.spawn_y = spawn_platform.y - config.PLAYER_SIZE - 5  # Extra 5px clearance above platform
        else:
            # Fallback if platform not found
            self.spawn_x = start_x + (spawn_col * horizontal_spacing) + (platform_width // 2)
            self.spawn_y = start_y + (bottom_row * vertical_spacing) - config.PLAYER_SIZE - 5
        
        # Place goal at top-right of grid
        # Find the rightmost platform in the top row
        top_row = 0
        if top_row % 2 == 0:
            # Even row - rightmost even column
            goal_col = grid_cols - 1 if (grid_cols - 1) % 2 == 0 else grid_cols - 2
        else:
            # Odd row - rightmost odd column
            goal_col = grid_cols - 1 if (grid_cols - 1) % 2 == 1 else grid_cols - 2
        
        # Find the goal platform
        goal_platform_x = start_x + (goal_col * horizontal_spacing)
        goal_platform_y = start_y + (top_row * vertical_spacing)
        
        # Place goal above the goal platform, but within jump reach
        self.goal_x = goal_platform_x + (platform_width // 2)
        self.goal_y = goal_platform_y - 60  # Above the platform, but reachable (within 280px jump height)
        self.goal_size = config.GOAL_SIZE
        
        # Add spikes to grid platforms (60% chance per platform)
        spike_chance = 0.60
        edge_space = 50  # 50 pixels space on edges
        
        for platform in self.platforms:
            # Skip spawn platform - never add spikes to it to prevent instant death
            # Check by position to ensure we skip it reliably
            if (abs(platform.x - spawn_platform_x) < 5 and 
                abs(platform.y - spawn_platform_y) < 5):
                continue
            
            # Skip portal platform - never add spikes to it
            # Check by position to ensure we skip it reliably
            if (abs(platform.x - goal_platform_x) < 5 and 
                abs(platform.y - goal_platform_y) < 5):
                continue
                
            if random.random() < spike_chance:
                # Only add spikes if platform is wide enough
                available_width = platform.width - (2 * edge_space)
                if available_width >= 60:
                    spike_width = random.randint(60, max(available_width, 60))
                    spike_x = platform.x + edge_space + (available_width - spike_width) // 2
                    
                    # Check overlap
                    overlap = False
                    for existing_spike in self.spikes:
                        if (abs(existing_spike.x - spike_x) < 30 and 
                            abs(existing_spike.y - platform.y) < 30):
                            overlap = True
                            break
                    
                    if not overlap:
                        self.spikes.append(Spikes(spike_x, platform.y, spike_width, "up"))
        
        # Add fewer moving platforms for cleaner look (3-5 moving platforms)
        num_moving = random.randint(3, 5)
        for _ in range(num_moving):
            # Pick a random platform from the grid
            if len(self.platforms) > 0:
                base_platform = random.choice(self.platforms)
                
                # Create moving platform near the base platform
                direction = random.choice(["horizontal", "vertical"])
                distance = random.randint(150, 300)
                speed = random.uniform(2.5, 5.0)
                
                # Offset the moving platform slightly
                offset_x = random.randint(-50, 50)
                offset_y = random.randint(-100, 100)
                
                x = base_platform.x + offset_x
                y = base_platform.y + offset_y
                width = random.randint(120, 200)
                
                # Check overlap
                overlap = False
                new_rect = pygame.Rect(x, y, width, config.PLATFORM_HEIGHT)
                
                for platform in self.platforms:
                    if new_rect.colliderect(platform.get_rect()):
                        overlap = True
                        break
                
                for spike in self.spikes:
                    if new_rect.colliderect(spike.get_rect()):
                        overlap = True
                        break
                
                if not overlap:
                    self.moving_platforms.append(MovingPlatform(x, y, width, direction, distance, speed))
    
    def handle_input(self):
        """Handle keyboard input"""
        keys = pygame.key.get_pressed()
        
        # Update shift state
        self.shift_pressed = keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        
        # Movement controls (WASD or Arrow keys)
        if not self.player.dashing:
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.player.move_left()
            elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.player.move_right()
            else:
                self.player.stop_horizontal()
    
    def check_win_condition(self):
        """Check if player has reached the goal"""
        player_rect = self.player.get_rect()
        goal_rect = pygame.Rect(
            self.goal_x - self.goal_size // 2,
            self.goal_y - self.goal_size // 2,
            self.goal_size,
            self.goal_size
        )
        
        if player_rect.colliderect(goal_rect):
            if self.current_level < self.max_level:
                # Move to next level
                self.current_level += 1
                # Show level transition
                self.state = "level_complete"
                self.level_complete_timer = 120  # 2 seconds
                # Start celebration for level completion
                self.firecrackers.create_celebration(
                    self.goal_x, self.goal_y, 
                    self.screen_width, self.screen_height
                )
            elif self.current_level == 3:
                # Level 3 - trigger boss fight instead of victory
                if self.state != "boss_fight":  # Only trigger once
                    self.state = "boss_fight"
                    # Initialize boss fight but don't spawn boss yet
                    self.boss = None
                    self.orbs = []
                    self.orbs_collected = 0
                    # Set spawn timer for 2 seconds (120 frames at 60fps)
                    self.boss_spawn_timer = 120
            else:
                # All levels completed - victory!
                if self.state != "victory":  # Only trigger once
                    self.state = "victory"
                    # Start celebration effect
                    self.firecrackers.create_celebration(
                        self.goal_x, self.goal_y, 
                        self.screen_width, self.screen_height
                    )
                    self.celebration_started = True
    
    def check_death(self):
        """Check if player has touched the deadly floor, spikes, or boss"""
        player_rect = self.player.get_rect()
        floor_rect = self.deadly_floor.get_rect()
        
        # Check if player is touching the floor
        if player_rect.colliderect(floor_rect):
            # Player touched the deadly floor
            return True
        
        # Check if player is touching any spikes (only if spike damage is enabled)
        if self.spike_damage_enabled:
            for spike in self.spikes:
                spike_rect = spike.get_rect()
                if player_rect.colliderect(spike_rect):
                    # Player touched spikes
                    return True
        
        # Check if player is touching boss (during boss fight)
        if self.state == "boss_fight" and self.boss:
            boss_rect = self.boss.get_rect()
            if player_rect.colliderect(boss_rect):
                # Player touched boss
                return True
        
        return False
    
    def spawn_orb(self):
        """Spawn a new orb on a random reachable platform, at least 60px away from spikes"""
        if not self.platforms:
            return
        
        min_spike_distance = 60  # Minimum distance from spikes
        max_attempts = 20  # Increased attempts to find valid position
        
        for attempt in range(max_attempts):
            # Select random platform
            platform = random.choice(self.platforms)
            
            # Place orb on top center of platform
            orb_x = platform.x + platform.width // 2
            orb_y = platform.y - config.ORB_SIZE - 5  # Above platform
            
            # Verify it's reachable (not too far from player)
            player_distance = math.sqrt((orb_x - self.player.x) ** 2 + (orb_y - self.player.y) ** 2)
            if player_distance >= config.WORLD_WIDTH // 2:  # Too far from player
                continue
            
            # Check distance from all spikes
            too_close_to_spike = False
            for spike in self.spikes:
                spike_rect = spike.get_rect()
                # Calculate distance from orb center to spike rectangle
                # Find closest point on spike rectangle to orb
                closest_x = max(spike_rect.left, min(orb_x, spike_rect.right))
                closest_y = max(spike_rect.top, min(orb_y, spike_rect.bottom))
                
                distance = math.sqrt((orb_x - closest_x) ** 2 + (orb_y - closest_y) ** 2)
                
                if distance < min_spike_distance:
                    too_close_to_spike = True
                    break
            
            # If position is valid (reachable and far enough from spikes), spawn orb
            if not too_close_to_spike:
                orb = Orb(orb_x, orb_y)
                self.orbs.append(orb)
                return
        
        # If all attempts failed, try to find any platform without spikes nearby
        for platform in self.platforms:
            orb_x = platform.x + platform.width // 2
            orb_y = platform.y - config.ORB_SIZE - 5
            
            # Check distance from all spikes
            too_close_to_spike = False
            for spike in self.spikes:
                spike_rect = spike.get_rect()
                closest_x = max(spike_rect.left, min(orb_x, spike_rect.right))
                closest_y = max(spike_rect.top, min(orb_y, spike_rect.bottom))
                distance = math.sqrt((orb_x - closest_x) ** 2 + (orb_y - closest_y) ** 2)
                
                if distance < min_spike_distance:
                    too_close_to_spike = True
                    break
            
            if not too_close_to_spike:
                orb = Orb(orb_x, orb_y)
                self.orbs.append(orb)
                return
        
        # Last resort: place on first platform even if near spikes (shouldn't happen often)
        if self.platforms:
            platform = self.platforms[0]
            orb_x = platform.x + platform.width // 2
            orb_y = platform.y - config.ORB_SIZE - 5
            orb = Orb(orb_x, orb_y)
            self.orbs.append(orb)
    
    def toggle_fullscreen(self):
        """Toggle between fullscreen and windowed mode"""
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.screen_width = self.fullscreen_width
            self.screen_height = self.fullscreen_height
            self.screen = pygame.display.set_mode((self.screen_width, self.screen_height), pygame.FULLSCREEN)
        else:
            self.screen_width = config.WINDOW_WIDTH
            self.screen_height = config.WINDOW_HEIGHT
            self.screen = pygame.display.set_mode((self.screen_width, self.screen_height), pygame.RESIZABLE)
        # Update config
        config.WINDOW_WIDTH = self.screen_width
        config.WINDOW_HEIGHT = self.screen_height
        # Regenerate background with new size
        if self.background:
            self.background = get_background(self.background_names[self.selected_background_index],
                                           self.screen_width, self.screen_height)
    
    def draw_ui_buttons(self):
        """Draw close and fullscreen toggle buttons in top left corner"""
        button_y = 10
        
        # Close button (X)
        close_rect = pygame.Rect(10, button_y, self.button_size, self.button_size)
        pygame.draw.rect(self.screen, (200, 50, 50), close_rect)
        pygame.draw.rect(self.screen, (150, 30, 30), close_rect, 2)
        
        # Draw X
        font = pygame.font.Font(None, 32)
        x_text = font.render("×", True, (255, 255, 255))
        x_rect = x_text.get_rect(center=close_rect.center)
        self.screen.blit(x_text, x_rect)
        
        # Fullscreen toggle button
        fs_rect = pygame.Rect(10 + self.button_size + self.button_spacing, button_y, 
                             self.button_size, self.button_size)
        if self.fullscreen:
            button_color = (50, 150, 200)
            border_color = (30, 100, 150)
        else:
            button_color = (100, 100, 100)
            border_color = (70, 70, 70)
        
        pygame.draw.rect(self.screen, button_color, fs_rect)
        pygame.draw.rect(self.screen, border_color, fs_rect, 2)
        
        # Draw fullscreen icon (text)
        icon_font = pygame.font.Font(None, 20)
        if self.fullscreen:
            icon_text = icon_font.render("FS", True, (255, 255, 255))  # Fullscreen indicator
        else:
            icon_text = icon_font.render("FS", True, (255, 255, 255))  # Fullscreen toggle
        icon_rect = icon_text.get_rect(center=fs_rect.center)
        self.screen.blit(icon_text, icon_rect)
    
    def check_button_click(self, pos):
        """Check if a button was clicked and handle it"""
        close_rect = pygame.Rect(10, 10, self.button_size, self.button_size)
        fs_rect = pygame.Rect(10 + self.button_size + self.button_spacing, 10, 
                             self.button_size, self.button_size)
        
        if close_rect.collidepoint(pos):
            self.running = False
            return True
        elif fs_rect.collidepoint(pos):
            self.toggle_fullscreen()
            return True
        return False
    
    def update(self):
        """Update game state"""
        if self.state == "menu":
            # Update background preview
            if self.background:
                self.background.update()
        elif self.state == "paused":
            # Don't update game state when paused, but update background animation
            if self.background:
                self.background.update()
        elif self.state == "playing":
            self.handle_input()
            # Update moving platforms
            for moving_platform in self.moving_platforms:
                moving_platform.update()
            self.player.update(self.platforms, self.moving_platforms)
            
            # Check for death (touching deadly floor)
            if self.check_death():
                self.state = "dead"
                self.death_timer = 180  # 3 seconds before respawn (60 FPS * 3)
                # Pick a random humiliating message
                self.current_death_message = random.choice(self.death_messages)
            
            self.check_win_condition()
            # Update camera to follow player
            self.update_camera()
            # Update background animation
            if self.background:
                self.background.update()
            # Update portal animation
            self.portal_animation_time += 1
        elif self.state == "boss_fight":
            self.handle_input()
            # Update boss spawn timer
            if self.boss_spawn_timer > 0:
                self.boss_spawn_timer -= 1
                # Spawn boss when timer reaches 0
                if self.boss_spawn_timer == 0:
                    self.boss = Boss(self.goal_x, self.goal_y)
                    # Spawn first orb
                    self.spawn_orb()
            
            # Update moving platforms
            for moving_platform in self.moving_platforms:
                moving_platform.update()
            # Update player
            self.player.update(self.platforms, self.moving_platforms)
            # Update boss (only if spawned)
            if self.boss:
                self.boss.update(self.platforms, self.player.x, self.player.y)
            # Update orbs
            for orb in self.orbs:
                orb.update()
            # Check for orb collection
            player_rect = self.player.get_rect()
            for orb in self.orbs[:]:  # Copy list to avoid modification during iteration
                if not orb.collected and player_rect.colliderect(orb.get_rect()):
                    orb.collected = True
                    self.orbs.remove(orb)
                    if self.boss:
                        self.boss.take_damage(1)
                    self.orbs_collected += 1
                    # Spawn new orb if not all collected
                    if self.orbs_collected < 5:
                        self.spawn_orb()
                    # Check victory condition
                    if self.orbs_collected >= 5 and self.boss and self.boss.health <= 0:
                        self.state = "victory"
                        self.firecrackers.create_celebration(
                            self.boss.x, self.boss.y,
                            self.screen_width, self.screen_height
                        )
                        self.celebration_started = True
            # Check for death (boss contact, spikes, floor)
            if self.check_death():
                # Restart level 3 - reset boss fight
                self.current_level = 3
                self.generate_map(self.current_level)
                self.player = Player(self.spawn_x, self.spawn_y, self.selected_skin_index)
                self.camera_x = 0
                self.camera_y = 0
                self.boss = None
                self.orbs = []
                self.orbs_collected = 0
                self.boss_spawn_timer = 0  # Reset spawn timer
                self.state = "playing"
            # Update camera to follow player
            self.update_camera()
            # Update background animation
            if self.background:
                self.background.update()
            # Update portal animation
            self.portal_animation_time += 1
        elif self.state == "dead":
            # Countdown before respawn
            if hasattr(self, 'death_timer'):
                self.death_timer -= 1
                if self.death_timer <= 0:
                    # Respawn player
                    self.state = "playing"
                    self.player = Player(self.spawn_x, self.spawn_y, self.selected_skin_index)
                    self.camera_x = 0
                    self.camera_y = 0
        elif self.state == "level_complete":
            # Update firecracker particles
            self.firecrackers.update()
            # Update background animation
            if self.background:
                self.background.update()
            # Countdown before next level
            if hasattr(self, 'level_complete_timer'):
                self.level_complete_timer -= 1
                if self.level_complete_timer <= 0:
                    # Load next level
                    self.generate_map(self.current_level)
                    # Reset player position
                    self.player = Player(self.spawn_x, self.spawn_y, self.selected_skin_index)
                    self.camera_x = 0
                    self.camera_y = 0
                    self.state = "playing"
                    self.firecrackers = FirecrackerSystem()
        elif self.state == "victory":
            # Update firecracker particles
            self.firecrackers.update()
            # Update background animation
            if self.background:
                self.background.update()
    
    def draw_goal(self):
        """Draw the goal/exit point as an animated portal with stone frame and swirling energy"""
        # Apply camera offset
        screen_x = self.goal_x - self.camera_x
        screen_y = self.goal_y - self.camera_y
        
        # Portal dimensions
        portal_width = 120
        portal_height = 150
        frame_thickness = 20
        
        # Only draw if goal is visible on screen
        if (screen_x + portal_width // 2 > 0 and screen_x - portal_width // 2 < self.screen_width and
            screen_y + portal_height // 2 > 0 and screen_y - portal_height // 2 < self.screen_height):
            
            time = self.portal_animation_time * 0.05
            
            # Create portal surface for the energy field
            portal_surface = pygame.Surface((portal_width, portal_height), pygame.SRCALPHA)
            
            # Draw swirling blue-green energy interior
            center_x = portal_width // 2
            center_y = portal_height // 2
            
            # Base energy color (light blue-green/cyan)
            base_color = (100, 200, 220)  # Cyan/aqua
            light_color = (150, 255, 255)  # Bright cyan for highlights
            dark_color = (60, 150, 170)  # Darker cyan for depth
            
            # Fill with base energy color
            portal_surface.fill((*base_color, 200))
            
            # Draw swirling wave pattern
            num_waves = 8
            for wave in range(num_waves):
                wave_phase = wave * math.pi * 2 / num_waves
                for y in range(0, portal_height, 3):
                    # Calculate horizontal wave offset
                    wave_offset = math.sin(time * 2 + y * 0.15 + wave_phase) * (portal_width // 4)
                    wave_x = center_x + wave_offset
                    
                    # Vary color intensity
                    intensity = 0.7 + 0.3 * math.sin(time * 1.5 + y * 0.1 + wave_phase)
                    
                    # Draw brighter swirling lines
                    if wave % 2 == 0:
                        bright_intensity = 0.9 + 0.1 * math.sin(time * 3 + y * 0.2)
                        color = (
                            int(light_color[0] * bright_intensity),
                            int(light_color[1] * bright_intensity),
                            int(light_color[2] * bright_intensity)
                        )
                        # Draw thicker lines for main swirls
                        for offset in range(-2, 3):
                            x_pos = int(wave_x) + offset
                            if 0 <= x_pos < portal_width:
                                pygame.draw.line(portal_surface, color, 
                                               (x_pos, y), (x_pos, y + 2), 2)
                    else:
                        color = (
                            int(base_color[0] * intensity),
                            int(base_color[1] * intensity),
                            int(base_color[2] * intensity)
                        )
                        x_pos = int(wave_x)
                        if 0 <= x_pos < portal_width:
                            pygame.draw.line(portal_surface, color, 
                                           (x_pos, y), (x_pos, y + 2), 1)
            
            # Add radial swirls from center for depth
            for angle_step in range(0, 360, 20):
                angle = math.radians(angle_step + time * 40)
                for r in range(5, min(portal_width, portal_height) // 2 - 5, 8):
                    x = center_x + math.cos(angle) * r
                    y = center_y + math.sin(angle) * r
                    if 0 <= x < portal_width and 0 <= y < portal_height:
                        alpha = int(150 * (1 - r / (min(portal_width, portal_height) // 2)))
                        color_with_alpha = (*light_color, alpha)
                        pygame.draw.circle(portal_surface, color_with_alpha, (int(x), int(y)), 3)
            
            # Draw the portal frame (chunky purple-blue stones)
            frame_rect = pygame.Rect(
                int(screen_x - portal_width // 2 - frame_thickness),
                int(screen_y - portal_height // 2 - frame_thickness),
                portal_width + frame_thickness * 2,
                portal_height + frame_thickness * 2
            )
            
            # Draw stone blocks for the frame
            stone_colors = [
                (80, 50, 120),   # Deep purple
                (100, 60, 140),  # Purple
                (70, 40, 110),   # Dark indigo
                (90, 55, 130),   # Medium purple
            ]
            
            # Top frame stones
            num_stones_top = 6
            stone_width = (portal_width + frame_thickness * 2) // num_stones_top
            for i in range(num_stones_top):
                stone_x = frame_rect.x + i * stone_width
                stone_color = stone_colors[i % len(stone_colors)]
                # Add slight variation for texture
                highlight = (min(255, stone_color[0] + 20), 
                            min(255, stone_color[1] + 15), 
                            min(255, stone_color[2] + 20))
                stone_rect = pygame.Rect(stone_x, frame_rect.y, stone_width, frame_thickness)
                pygame.draw.rect(self.screen, stone_color, stone_rect)
                # Add highlight on top edge
                pygame.draw.line(self.screen, highlight, 
                               (stone_rect.x, stone_rect.y), 
                               (stone_rect.right, stone_rect.y), 2)
                # Add shadow on bottom edge
                shadow = (max(0, stone_color[0] - 20), 
                         max(0, stone_color[1] - 15), 
                         max(0, stone_color[2] - 20))
                pygame.draw.line(self.screen, shadow,
                               (stone_rect.x, stone_rect.bottom), 
                               (stone_rect.right, stone_rect.bottom), 2)
            
            # Bottom frame stones
            for i in range(num_stones_top):
                stone_x = frame_rect.x + i * stone_width
                stone_color = stone_colors[(i + 2) % len(stone_colors)]
                highlight = (min(255, stone_color[0] + 20), 
                            min(255, stone_color[1] + 15), 
                            min(255, stone_color[2] + 20))
                stone_rect = pygame.Rect(stone_x, frame_rect.bottom - frame_thickness, stone_width, frame_thickness)
                pygame.draw.rect(self.screen, stone_color, stone_rect)
                pygame.draw.line(self.screen, highlight, 
                               (stone_rect.x, stone_rect.y), 
                               (stone_rect.right, stone_rect.y), 2)
                shadow = (max(0, stone_color[0] - 20), 
                         max(0, stone_color[1] - 15), 
                         max(0, stone_color[2] - 20))
                pygame.draw.line(self.screen, shadow,
                               (stone_rect.x, stone_rect.bottom), 
                               (stone_rect.right, stone_rect.bottom), 2)
            
            # Left frame stones
            num_stones_side = 4
            stone_height = (portal_height + frame_thickness * 2) // num_stones_side
            for i in range(num_stones_side):
                stone_y = frame_rect.y + frame_thickness + i * stone_height
                stone_color = stone_colors[(i + 1) % len(stone_colors)]
                highlight = (min(255, stone_color[0] + 20), 
                            min(255, stone_color[1] + 15), 
                            min(255, stone_color[2] + 20))
                stone_rect = pygame.Rect(frame_rect.x, stone_y, frame_thickness, stone_height)
                pygame.draw.rect(self.screen, stone_color, stone_rect)
                pygame.draw.line(self.screen, highlight, 
                               (stone_rect.x, stone_rect.y), 
                               (stone_rect.x, stone_rect.bottom), 2)
                shadow = (max(0, stone_color[0] - 20), 
                         max(0, stone_color[1] - 15), 
                         max(0, stone_color[2] - 20))
                pygame.draw.line(self.screen, shadow,
                               (stone_rect.right, stone_rect.y), 
                               (stone_rect.right, stone_rect.bottom), 2)
            
            # Right frame stones
            for i in range(num_stones_side):
                stone_y = frame_rect.y + frame_thickness + i * stone_height
                stone_color = stone_colors[(i + 3) % len(stone_colors)]
                highlight = (min(255, stone_color[0] + 20), 
                            min(255, stone_color[1] + 15), 
                            min(255, stone_color[2] + 20))
                stone_rect = pygame.Rect(frame_rect.right - frame_thickness, stone_y, frame_thickness, stone_height)
                pygame.draw.rect(self.screen, stone_color, stone_rect)
                pygame.draw.line(self.screen, highlight, 
                               (stone_rect.x, stone_rect.y), 
                               (stone_rect.x, stone_rect.bottom), 2)
                shadow = (max(0, stone_color[0] - 20), 
                         max(0, stone_color[1] - 15), 
                         max(0, stone_color[2] - 20))
                pygame.draw.line(self.screen, shadow,
                               (stone_rect.right, stone_rect.y), 
                               (stone_rect.right, stone_rect.bottom), 2)
            
            # Draw the energy portal interior
            portal_rect = pygame.Rect(
                int(screen_x - portal_width // 2),
                int(screen_y - portal_height // 2),
                portal_width,
                portal_height
            )
            self.screen.blit(portal_surface, portal_rect)
            
            # Add outer glow effect
            glow_surface = pygame.Surface((portal_width + 40, portal_height + 40), pygame.SRCALPHA)
            glow_intensity = int(60 + 20 * math.sin(time * 2))
            for i in range(3):
                alpha = glow_intensity - i * 15
                if alpha > 0:
                    glow_rect = pygame.Rect(20 - i * 5, 20 - i * 5, 
                                           portal_width + i * 10, portal_height + i * 10)
                    glow_color = (*base_color, alpha)
                    pygame.draw.rect(glow_surface, glow_color, glow_rect, 3 - i)
            self.screen.blit(glow_surface, (portal_rect.x - 20, portal_rect.y - 20))
            
            # Inner particles (swirling energy)
            for i in range(8):
                particle_angle = (time * 3 + i * math.pi * 2 / 8) % (2 * math.pi)
                particle_radius = min(portal_width, portal_height) // 4 + int(5 * math.sin(time * 2 + i))
                px = screen_x + math.cos(particle_angle) * particle_radius
                py = screen_y + math.sin(particle_angle) * particle_radius
                particle_size = int(2 + math.sin(time * 2 + i))
                # Use light cyan for particles
                particle_color = (
                    int(150 + 50 * math.sin(time + i)),
                    int(255),
                    int(255)
                )
                pygame.draw.circle(self.screen, particle_color,
                                 (int(px), int(py)), particle_size)
    
    def draw_boss_health_bar(self):
        """Draw boss health bar at top center of screen"""
        if not self.boss:
            return
        
        bar_width = 300
        bar_height = 30
        bar_x = (self.screen_width - bar_width) // 2
        bar_y = 20
        
        # Background bar
        pygame.draw.rect(self.screen, (50, 50, 50), 
                       (bar_x, bar_y, bar_width, bar_height))
        pygame.draw.rect(self.screen, (100, 100, 100), 
                       (bar_x, bar_y, bar_width, bar_height), 2)
        
        # Health bar
        health_ratio = self.boss.health / self.boss.max_health
        health_width = int(bar_width * health_ratio)
        if health_width > 0:
            health_color = (200, 50, 50) if health_ratio > 0.5 else (255, 100, 0)
            pygame.draw.rect(self.screen, health_color,
                           (bar_x, bar_y, health_width, bar_height))
        
        # Text
        health_font = pygame.font.Font(None, 24)
        health_text = health_font.render("BOSS", True, config.TEXT_COLOR)
        text_rect = health_text.get_rect(center=(self.screen_width // 2, bar_y + bar_height // 2))
        self.screen.blit(health_text, text_rect)
    
    def draw(self):
        """Render all game objects"""
        # Draw background
        if self.background:
            self.background.draw(self.screen)
        else:
            # Fallback if no background selected
            self.screen.fill(config.BACKGROUND_COLOR)
        
        # Draw UI buttons in top left corner (always visible)
        self.draw_ui_buttons()
        
        if self.state == "menu":
            # Reset hover states
            self.hovered_bg_index = None
            self.hovered_skin_index = None
            
            # Draw menu
            title_font = pygame.font.Font(None, 72)
            title_text = title_font.render("Lost Soul Platformer", True, config.TEXT_COLOR)
            title_rect = title_text.get_rect(center=(self.screen_width // 2, 80))
            self.screen.blit(title_text, title_rect)
            
            menu_font = pygame.font.Font(None, 48)
            
            # Draw section headers
            bg_header_color = (255, 200, 100) if self.menu_mode == "background" else config.TEXT_COLOR
            skin_header_color = (255, 200, 100) if self.menu_mode == "skin" else config.TEXT_COLOR
            
            bg_header = menu_font.render("Background (Press B)", True, bg_header_color)
            bg_header_rect = bg_header.get_rect(center=(self.screen_width // 2, 150))
            self.screen.blit(bg_header, bg_header_rect)
            
            skin_header = menu_font.render("Skin (Press S)", True, skin_header_color)
            skin_header_rect = skin_header.get_rect(center=(self.screen_width // 2, 400))
            self.screen.blit(skin_header, skin_header_rect)
            
            # Draw background options
            option_font = pygame.font.Font(None, 36)
            bg_start_y = 200
            self.bg_option_rects = []
            mouse_pos = pygame.mouse.get_pos()
            
            for i, desc in enumerate(self.background_descriptions):
                option_text = option_font.render(f"{i+1}. {desc}", True, config.TEXT_COLOR)
                option_rect = option_text.get_rect(center=(self.screen_width // 2, bg_start_y + i * 40))
                
                # Expand rect for easier clicking
                clickable_rect = option_rect.inflate(20, 10)
                self.bg_option_rects.append(clickable_rect)
                
                # Determine color based on selection and hover
                if self.menu_mode == "background":
                    if i == self.selected_background_index:
                        color = (255, 255, 100)  # Selected
                    elif clickable_rect.collidepoint(mouse_pos):
                        color = (200, 200, 255)  # Hovered
                        self.hovered_bg_index = i
                    else:
                        color = config.TEXT_COLOR
                else:
                    color = config.TEXT_COLOR
                
                # Redraw with correct color
                option_text = option_font.render(f"{i+1}. {desc}", True, color)
                self.screen.blit(option_text, option_rect)
            
            # Draw skin options
            skin_start_y = 450
            self.skin_option_rects = []
            mouse_pos = pygame.mouse.get_pos()
            
            for i, desc in enumerate(self.skin_descriptions):
                option_text = option_font.render(f"{i+1}. {desc}", True, config.TEXT_COLOR)
                option_rect = option_text.get_rect(center=(self.screen_width // 2, skin_start_y + i * 40))
                
                # Expand rect for easier clicking
                clickable_rect = option_rect.inflate(20, 10)
                self.skin_option_rects.append(clickable_rect)
                
                # Determine color based on selection and hover
                if self.menu_mode == "skin":
                    if i == self.selected_skin_index:
                        color = (255, 255, 100)  # Selected
                    elif clickable_rect.collidepoint(mouse_pos):
                        color = (200, 200, 255)  # Hovered
                        self.hovered_skin_index = i
                    else:
                        color = config.TEXT_COLOR
                else:
                    color = config.TEXT_COLOR
                
                # Redraw with correct color
                option_text = option_font.render(f"{i+1}. {desc}", True, color)
                self.screen.blit(option_text, option_rect)
            
            # Draw player preview with selected skin
            preview_x = self.screen_width - 150
            preview_y = self.screen_height // 2
            if self.preview_player.skin != self.selected_skin_index:
                self.preview_player.skin = self.selected_skin_index
            self.preview_player.animation_time = getattr(self.background, 'time', 0) if self.background else 0
            self.preview_player.x = preview_x
            self.preview_player.y = preview_y
            self.preview_player.draw(self.screen)
            
            # Draw preview label
            preview_label = option_font.render("Preview", True, config.TEXT_COLOR)
            preview_label_rect = preview_label.get_rect(center=(preview_x, preview_y + 60))
            self.screen.blit(preview_label, preview_label_rect)
            
            # Draw start instruction
            start_font = pygame.font.Font(None, 32)
            start_text = start_font.render("Press SPACE to start", True, (100, 255, 100))
            start_rect = start_text.get_rect(center=(self.screen_width // 2, self.screen_height - 80))
            self.screen.blit(start_text, start_rect)
            
            # Draw mode switch instruction
            mode_text = start_font.render("Press B for Background, S for Skin", True, (150, 150, 150))
            mode_rect = mode_text.get_rect(center=(self.screen_width // 2, self.screen_height - 40))
            self.screen.blit(mode_text, mode_rect)
            
        elif self.state == "playing" or self.state == "paused" or self.state == "boss_fight":
            # Draw background
            if self.background:
                self.background.draw(self.screen)
            else:
                # Fallback if no background selected
                self.screen.fill(config.BACKGROUND_COLOR)
            
            # Draw UI buttons in top left corner (always visible)
            self.draw_ui_buttons()
            
            # Draw deadly floor (red/dangerous looking)
            floor_screen_x = self.deadly_floor.x - self.camera_x
            floor_screen_y = self.deadly_floor.y - self.camera_y
            if (floor_screen_x + self.deadly_floor.width > 0 and floor_screen_x < self.screen_width and
                floor_screen_y + self.deadly_floor.height > 0 and floor_screen_y < self.screen_height):
                # Draw deadly floor in red/dangerous color
                pygame.draw.rect(self.screen, (200, 50, 50),
                               (floor_screen_x, floor_screen_y, self.deadly_floor.width, self.deadly_floor.height))
                # Add warning pattern
                for i in range(0, int(self.deadly_floor.width), 40):
                    if (i // 40) % 2 == 0:
                        pygame.draw.rect(self.screen, (150, 30, 30),
                                       (floor_screen_x + i, floor_screen_y, 20, self.deadly_floor.height))
            
            # Draw platforms with camera offset
            for platform in self.platforms:
                platform.draw(self.screen, self.camera_x, self.camera_y)
            
            # Draw moving platforms with camera offset
            for moving_platform in self.moving_platforms:
                moving_platform.draw(self.screen, self.camera_x, self.camera_y)
            
            # Draw spikes with camera offset
            for spike in self.spikes:
                spike.draw(self.screen, self.camera_x, self.camera_y)
            
            # Draw goal (only if not in boss fight)
            if self.state != "boss_fight":
                self.draw_goal()
            
            # Draw boss and orbs during boss fight
            if self.state == "boss_fight":
                # Draw countdown message if boss hasn't spawned yet
                if self.boss_spawn_timer > 0:
                    countdown_font = pygame.font.Font(None, 72)
                    countdown_seconds = (self.boss_spawn_timer // 60) + 1
                    countdown_text = countdown_font.render(f"BOSS INCOMING: {countdown_seconds}", True, (255, 50, 50))
                    countdown_rect = countdown_text.get_rect(center=(self.screen_width // 2, self.screen_height // 2))
                    # Draw with shadow for visibility
                    shadow_text = countdown_font.render(f"BOSS INCOMING: {countdown_seconds}", True, (0, 0, 0))
                    shadow_rect = shadow_text.get_rect(center=(self.screen_width // 2 + 2, self.screen_height // 2 + 2))
                    self.screen.blit(shadow_text, shadow_rect)
                    self.screen.blit(countdown_text, countdown_rect)
                
                # Draw orbs
                for orb in self.orbs:
                    orb.draw(self.screen, self.camera_x, self.camera_y)
                
                # Draw boss (only if spawned)
                if self.boss:
                    self.boss.draw(self.screen, self.camera_x, self.camera_y)
                
                # Draw boss health bar (only if boss spawned)
                if self.boss:
                    self.draw_boss_health_bar()
            
            # Draw level indicator
            level_font = pygame.font.Font(None, 48)
            level_text = level_font.render(f"Level {self.current_level}/{self.max_level}", True, config.TEXT_COLOR)
            self.screen.blit(level_text, (20, 60))
            
            # Draw orbs collected indicator during boss fight
            if self.state == "boss_fight":
                orb_font = pygame.font.Font(None, 36)
                orb_text = orb_font.render(f"Orbs: {self.orbs_collected}/5", True, (255, 100, 100))
                self.screen.blit(orb_text, (20, 110))
            
            # Draw player with camera offset
            # Create a temporary surface to draw player, then blit with offset
            player_screen_x = self.player.x - self.camera_x
            player_screen_y = self.player.y - self.camera_y
            
            # Only draw if player is visible (or slightly off-screen for smooth transitions)
            if (player_screen_x > -100 and player_screen_x < self.screen_width + 100 and
                player_screen_y > -100 and player_screen_y < self.screen_height + 100):
                # Save original position
                orig_x, orig_y = self.player.x, self.player.y
                # Temporarily set player position for drawing
                self.player.x = player_screen_x
                self.player.y = player_screen_y
                self.player.draw(self.screen)
                # Restore original position
                self.player.x, self.player.y = orig_x, orig_y
            
            # Draw pause overlay if paused
            if self.state == "paused":
                # Draw semi-transparent overlay
                overlay = pygame.Surface((self.screen_width, self.screen_height))
                overlay.set_alpha(180)
                overlay.fill((0, 0, 0))
                self.screen.blit(overlay, (0, 0))
                
                if self.dev_console_open:
                    # Draw dev console
                    console_font = pygame.font.Font(None, 48)
                    console_title = console_font.render("DEV CONSOLE", True, (100, 255, 100))
                    title_rect = console_title.get_rect(center=(self.screen_width // 2, 
                                                               self.screen_height // 2 - 100))
                    self.screen.blit(console_title, title_rect)
                    
                    # Draw level selection
                    level_font = pygame.font.Font(None, 36)
                    level_text = level_font.render("Press 1, 2, or 3 to teleport to level", True, config.TEXT_COLOR)
                    level_rect = level_text.get_rect(center=(self.screen_width // 2,
                                                           self.screen_height // 2 - 40))
                    self.screen.blit(level_text, level_rect)
                    
                    # Draw current level info
                    current_level_text = level_font.render(f"Current Level: {self.current_level}", True, (255, 200, 100))
                    current_rect = current_level_text.get_rect(center=(self.screen_width // 2,
                                                                     self.screen_height // 2))
                    self.screen.blit(current_level_text, current_rect)
                    
                    # Draw spike damage toggle info
                    spike_status = "ON" if self.spike_damage_enabled else "OFF"
                    spike_color = (100, 255, 100) if self.spike_damage_enabled else (255, 100, 100)
                    spike_text = level_font.render(f"Spike Damage: {spike_status} (Press S to toggle)", True, spike_color)
                    spike_rect = spike_text.get_rect(center=(self.screen_width // 2,
                                                             self.screen_height // 2 + 40))
                    self.screen.blit(spike_text, spike_rect)
                    
                    # Draw close instruction
                    close_font = pygame.font.Font(None, 32)
                    close_text = close_font.render("Press ESC or Q to close", True, (150, 150, 150))
                    close_rect = close_text.get_rect(center=(self.screen_width // 2,
                                                           self.screen_height // 2 + 100))
                    self.screen.blit(close_text, close_rect)
                else:
                    # Draw pause text
                    pause_font = pygame.font.Font(None, 72)
                    pause_text = pause_font.render("PAUSED", True, config.TEXT_COLOR)
                    pause_rect = pause_text.get_rect(center=(self.screen_width // 2, 
                                                             self.screen_height // 2 - 40))
                    self.screen.blit(pause_text, pause_rect)
                    
                    # Draw instructions
                    instruction_font = pygame.font.Font(None, 32)
                    instruction_text = instruction_font.render("Press ESC to resume", True, config.TEXT_COLOR)
                    instruction_rect = instruction_text.get_rect(center=(self.screen_width // 2,
                                                                       self.screen_height // 2 + 20))
                    self.screen.blit(instruction_text, instruction_rect)
                    
                    # Draw dev console hint
                    dev_hint = instruction_font.render("Press Q for dev console", True, (100, 100, 100))
                    dev_rect = dev_hint.get_rect(center=(self.screen_width // 2,
                                                        self.screen_height // 2 + 50))
                    self.screen.blit(dev_hint, dev_rect)
            
        elif self.state == "dead":
            # Draw death screen with humiliating message
            death_font = pygame.font.Font(None, 72)
            death_text = death_font.render("You Died!", True, (255, 50, 50))
            death_rect = death_text.get_rect(center=(self.screen_width // 2, 
                                                     self.screen_height // 2 - 80))
            self.screen.blit(death_text, death_rect)
            
            # Draw humiliating message
            if hasattr(self, 'current_death_message') and self.current_death_message:
                humiliate_font = pygame.font.Font(None, 48)
                humiliate_text = humiliate_font.render(self.current_death_message, True, (255, 200, 0))
                humiliate_rect = humiliate_text.get_rect(center=(self.screen_width // 2,
                                                                 self.screen_height // 2 - 20))
                self.screen.blit(humiliate_text, humiliate_rect)
            
            respawn_font = pygame.font.Font(None, 32)
            if hasattr(self, 'death_timer'):
                respawn_text = respawn_font.render(f"Respawning in {self.death_timer // 60 + 1}...", 
                                                  True, config.TEXT_COLOR)
            else:
                respawn_text = respawn_font.render("Respawning...", True, config.TEXT_COLOR)
            respawn_rect = respawn_text.get_rect(center=(self.screen_width // 2,
                                                         self.screen_height // 2 + 40))
            self.screen.blit(respawn_text, respawn_rect)
            
        elif self.state == "level_complete":
            # Draw level complete screen with firecrackers
            self.firecrackers.draw(self.screen, self.camera_x, self.camera_y)
            
            complete_font = pygame.font.Font(None, 72)
            complete_text = complete_font.render(f"Level {self.current_level - 1} Complete!", 
                                                True, (100, 255, 100))
            complete_rect = complete_text.get_rect(center=(self.screen_width // 2, 
                                                           self.screen_height // 2 - 40))
            self.screen.blit(complete_text, complete_rect)
            
            next_font = pygame.font.Font(None, 32)
            if self.current_level <= self.max_level:
                next_text = next_font.render(f"Loading Level {self.current_level}...", 
                                            True, config.TEXT_COLOR)
            else:
                next_text = next_font.render("All levels complete!", True, config.TEXT_COLOR)
            next_rect = next_text.get_rect(center=(self.screen_width // 2,
                                                  self.screen_height // 2 + 20))
            self.screen.blit(next_text, next_rect)
            
        elif self.state == "victory":
            # Draw firecracker celebration effect with camera offset
            self.firecrackers.draw(self.screen, self.camera_x, self.camera_y)
            
            # Victory message
            victory_text = self.font.render("You Completed All Levels!", True, config.TEXT_COLOR)
            text_rect = victory_text.get_rect(center=(self.screen_width // 2, 
                                                      self.screen_height // 2 - 20))
            self.screen.blit(victory_text, text_rect)
            
            restart_text = pygame.font.Font(None, 24).render(
                "Press R to restart or ESC to quit", True, config.TEXT_COLOR)
            restart_rect = restart_text.get_rect(center=(self.screen_width // 2,
                                                         self.screen_height // 2 + 20))
            self.screen.blit(restart_text, restart_rect)
        
        pygame.display.flip()
    
    def handle_events(self):
        """Handle pygame events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left mouse button
                    # Check UI buttons first
                    if self.check_button_click(event.pos):
                        continue
                    
                    # Check menu option clicks
                    if self.state == "menu":
                        # Check background option clicks
                        for i, rect in enumerate(self.bg_option_rects):
                            if rect.collidepoint(event.pos):
                                self.selected_background_index = i
                                self.menu_mode = "background"
                                self.background = get_background(self.background_names[self.selected_background_index],
                                                                self.screen_width, self.screen_height)
                                break
                        
                        # Check skin option clicks
                        for i, rect in enumerate(self.skin_option_rects):
                            if rect.collidepoint(event.pos):
                                self.selected_skin_index = i
                                self.menu_mode = "skin"
                                break
                        
                        # Check if clicking on section headers
                        bg_header_rect = pygame.Rect(self.screen_width // 2 - 200, 130, 400, 40)
                        skin_header_rect = pygame.Rect(self.screen_width // 2 - 200, 380, 400, 40)
                        
                        if bg_header_rect.collidepoint(event.pos):
                            self.menu_mode = "background"
                        elif skin_header_rect.collidepoint(event.pos):
                            self.menu_mode = "skin"
                        
                        # Check if clicking start button area
                        start_rect = pygame.Rect(self.screen_width // 2 - 150, self.screen_height - 100, 300, 30)
                        if start_rect.collidepoint(event.pos):
                            # Start game
                            self.state = "playing"
                            if not self.background:
                                self.background = get_background(self.background_names[self.selected_background_index],
                                                                self.screen_width, self.screen_height)
                            self.player.skin = self.selected_skin_index
            elif event.type == pygame.KEYDOWN:
                # Dev console - Q opens when paused, Q closes when console is open
                if event.key == pygame.K_q:
                    if self.dev_console_open:
                        # Close console
                        self.dev_console_open = False
                        self.paused = False
                        self.state = "playing"
                    elif self.state == "paused":
                        # Open console
                        self.dev_console_open = True
                
                # Level teleport (1, 2, 3 keys when console is open)
                if self.dev_console_open and self.state == "paused":
                    if event.key == pygame.K_1:
                        self.current_level = 1
                        self.generate_map(self.current_level)
                        self.player = Player(self.spawn_x, self.spawn_y, self.selected_skin_index)
                        self.camera_x = 0
                        self.camera_y = 0
                        self.dev_console_open = False
                        self.paused = False
                        self.state = "playing"
                    elif event.key == pygame.K_2:
                        self.current_level = 2
                        self.generate_map(self.current_level)
                        self.player = Player(self.spawn_x, self.spawn_y, self.selected_skin_index)
                        self.camera_x = 0
                        self.camera_y = 0
                        self.dev_console_open = False
                        self.paused = False
                        self.state = "playing"
                    elif event.key == pygame.K_3:
                        self.current_level = 3
                        self.generate_map(self.current_level)
                        self.player = Player(self.spawn_x, self.spawn_y, self.selected_skin_index)
                        self.camera_x = 0
                        self.camera_y = 0
                        self.dev_console_open = False
                        self.paused = False
                        self.state = "playing"
                    elif event.key == pygame.K_s:
                        # Toggle spike damage
                        self.spike_damage_enabled = not self.spike_damage_enabled
                
                if event.key == pygame.K_ESCAPE:
                    if self.dev_console_open:
                        # Close console
                        self.dev_console_open = False
                        self.paused = False
                        # Restore previous state
                        if hasattr(self, '_previous_state'):
                            self.state = self._previous_state
                        else:
                            self.state = "playing"
                    elif self.state == "playing" or self.state == "boss_fight":
                        # Toggle pause - store current state before pausing
                        self._previous_state = self.state
                        self.paused = not self.paused
                        if self.paused:
                            self.state = "paused"
                        else:
                            # Restore previous state when unpausing
                            self.state = self._previous_state
                    elif self.state == "paused":
                        # Unpause - restore previous state
                        self.paused = False
                        if hasattr(self, '_previous_state'):
                            self.state = self._previous_state
                        else:
                            self.state = "playing"
                    elif self.state == "menu":
                        self.running = False
                    else:
                        self.state = "menu"
                elif event.key == pygame.K_r:
                    # Restart game with new random map
                    self.state = "playing"
                    self.celebration_started = False
                    self.firecrackers = FirecrackerSystem()
                    self.generate_map(self.current_level)
                    # Reset boss fight state
                    self.boss = None
                    self.orbs = []
                    self.orbs_collected = 0
                    # Reset player position
                    if not hasattr(self, 'spawn_x'):
                        self.spawn_x = 100
                    if not hasattr(self, 'spawn_y'):
                        self.spawn_y = self.world_height - 150
                    self.player = Player(self.spawn_x, self.spawn_y, self.selected_skin_index)
                    self.camera_x = 0
                    self.camera_y = 0
                elif self.state == "menu":
                    # Menu navigation
                    if event.key == pygame.K_b:
                        # Switch to background selection mode
                        self.menu_mode = "background"
                    elif event.key == pygame.K_s:
                        # Switch to skin selection mode
                        self.menu_mode = "skin"
                    elif event.key == pygame.K_UP or event.key == pygame.K_w:
                        if self.menu_mode == "background":
                            self.selected_background_index = (self.selected_background_index - 1) % len(self.background_names)
                            self.background = get_background(self.background_names[self.selected_background_index],
                                                            self.screen_width, self.screen_height)
                        else:
                            self.selected_skin_index = (self.selected_skin_index - 1) % len(self.skin_names)
                    elif event.key == pygame.K_DOWN:
                        if self.menu_mode == "background":
                            self.selected_background_index = (self.selected_background_index + 1) % len(self.background_names)
                            self.background = get_background(self.background_names[self.selected_background_index],
                                                            self.screen_width, self.screen_height)
                        else:
                            self.selected_skin_index = (self.selected_skin_index + 1) % len(self.skin_names)
                    elif event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                        # Start game with selected background and skin
                        self.state = "playing"
                        if not self.background:
                            self.background = get_background(self.background_names[self.selected_background_index],
                                                            self.screen_width, self.screen_height)
                        # Update player skin
                        self.player.skin = self.selected_skin_index
                    elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5):
                        # Direct selection with number keys
                        index = event.key - pygame.K_1
                        if self.menu_mode == "background" and index < len(self.background_names):
                            self.selected_background_index = index
                            self.background = get_background(self.background_names[self.selected_background_index],
                                                            self.screen_width, self.screen_height)
                        elif self.menu_mode == "skin" and index < len(self.skin_names):
                            self.selected_skin_index = index
                elif event.key == pygame.K_f:
                    # Toggle fullscreen (optional feature)
                    pass
                # Dash controls - check for Shift+direction combination
                elif event.key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                    # Shift was pressed, check if direction key is held
                    keys = pygame.key.get_pressed()
                    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                        self.player.dash(-1)
                    elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                        self.player.dash(1)
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    # Left key pressed, check if shift is held
                    if self.shift_pressed:
                        self.player.dash(-1)
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    # Right key pressed, check if shift is held
                    if self.shift_pressed:
                        self.player.dash(1)
                elif event.key == pygame.K_SPACE:
                    # Jump with spacebar
                    self.player.jump()
    
    def run(self):
        """Main game loop"""
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(config.FPS)
        
        pygame.quit()

