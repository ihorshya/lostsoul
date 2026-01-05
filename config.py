"""
Game configuration constants for Lost Soul Platformer
"""

# Window settings
WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 800
FPS = 60

# Colors (dark atmospheric theme)
BACKGROUND_COLOR = (20, 20, 30)  # Dark purple/black
SOUL_COLOR = (200, 220, 255)  # Ethereal blue/white
PLATFORM_COLOR = (60, 60, 80)  # Dark gray
GOAL_COLOR = (255, 200, 100)  # Warm golden light
TEXT_COLOR = (255, 255, 255)  # White
SPIKES_COLOR = (200, 50, 50)  # Red spikes
SPIKES_BASE_COLOR = (80, 40, 40)  # Dark red base
SPIKES_BORDER_COLOR = (150, 30, 30)  # Darker red border

# Player physics
GRAVITY = 0.8
JUMP_STRENGTH = -15
MOVE_SPEED = 5
DASH_SPEED = 15
DASH_DURATION = 10  # frames
DASH_COOLDOWN = 60  # frames
PLAYER_SIZE = 20  # Size for player (cube will be PLAYER_SIZE * 2)
COYOTE_TIME = 5  # frames - allows jump shortly after leaving ground
GROUND_TOLERANCE = 3  # pixels - tolerance for ground detection

# Platform settings
PLATFORM_HEIGHT = 20

# Goal settings
GOAL_SIZE = 30

# Map generation settings
WORLD_WIDTH = 8000  # World is much larger than screen
WORLD_HEIGHT = 3000  # World height
MIN_PLATFORMS = 25
MAX_PLATFORMS = 40
MIN_PLATFORM_WIDTH = 100
MAX_PLATFORM_WIDTH = 250
PLATFORM_SPACING_X = 150
PLATFORM_SPACING_Y = 100
MAX_JUMP_DISTANCE = 180  # Maximum horizontal gap that can be jumped (without dash)
MAX_JUMP_HEIGHT = 280  # Maximum vertical distance that can be jumped
MAX_HEIGHT_DIFF = 120  # Maximum height difference between consecutive platforms

# Boss settings
BOSS_SIZE = 40  # 2x player size
BOSS_SPEED = 5  # Same as player
BOSS_MAX_HEALTH = 5
BOSS_MOVE_DURATION = 300  # 5 seconds at 60fps
BOSS_REST_DURATION = 180  # 3 seconds at 60fps

# Orb settings
ORB_SIZE = 15
ORB_GLOW_SPEED = 0.1

