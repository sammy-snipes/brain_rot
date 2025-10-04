"""
Configuration settings for AI Sports Video Generator
"""

# ============================================================================
# SSH / Remote Video Generation Settings
# ============================================================================

SSH_SETTINGS = {
    "host": "nixos",  # SSH hostname (from .ssh/config) or user@host
    "remote_dir": "/home/sammysnipes/Desktop/personal/sandman",
    "prompt_file": "prompt.py",  # Relative to remote_dir
    "test_script": "test.py",    # Relative to remote_dir
    "output_file": "output.mp4", # Relative to remote_dir
    "generation_timeout": 600,   # Seconds (10 minutes)
    "transfer_timeout": 120      # Seconds (2 minutes)
}

# ============================================================================
# Emotion & Reward Settings
# ============================================================================

# Emotion to reward mapping
REWARD_MAP = {
    "happy": 1.0,
    "surprise": 0.8,
    "neutral": 0.0,
    "sad": -0.3,
    "angry": -0.5,
    "disgust": -0.7,
    "fear": -0.2
}

# Sports prompt tags pool
SPORTS_TAGS = {
    "basketball": [
        "slam dunk", "three pointer", "fast break", "alley-oop", "crossover",
        "block", "steal", "buzzer beater", "ankle breaker", "behind the back pass"
    ],
    "football": [
        "touchdown", "interception", "sack", "hail mary", "juke move",
        "stiff arm", "diving catch", "fumble recovery", "field goal", "tackle"
    ],
    "soccer": [
        "goal", "bicycle kick", "nutmeg", "header", "penalty kick",
        "save", "dribble", "through ball", "volley", "chip shot"
    ],
    "general": [
        "slow motion", "close-up", "wide angle", "crowd cheering",
        "dramatic lighting", "cinematic", "replay", "celebration"
    ]
}

# Base prompts for video generation
BASE_PROMPTS = {
    "basketball": "professional basketball highlight, high quality, 4k, dynamic camera movement",
    "football": "NFL football highlight, cinematic, high action, stadium atmosphere",
    "soccer": "premier league soccer highlight, dramatic, intense action, packed stadium"
}

# Video generation settings
VIDEO_SETTINGS = {
    "duration": 5,  # seconds
    "fps": 24,
    "resolution": (512, 512),  # adjust based on your GPU model capabilities
    "num_inference_steps": 20  # balance quality vs speed
}

# Reaction detection settings
REACTION_SETTINGS = {
    "camera_index": 0,
    "detection_interval": 0.5,  # seconds between emotion checks
    "min_face_confidence": 0.5
}

# Learning parameters
LEARNING_SETTINGS = {
    "exploration_rate": 0.2,  # 20% chance to try random tags
    "top_tags_count": 5,  # number of best-performing tags to use
    "min_samples_before_learning": 3  # minimum clips before using learned preferences
}
