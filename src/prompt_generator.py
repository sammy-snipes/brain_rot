"""
Prompt Generator - Creates video generation prompts based on learned preferences
"""

import random
from src.config import SPORTS_TAGS, BASE_PROMPTS, LEARNING_SETTINGS


class PromptGenerator:
    def __init__(self, sport="basketball"):
        """
        Initialize prompt generator for a specific sport

        Args:
            sport: Type of sport (basketball, football, soccer)
        """
        self.sport = sport
        self.base_prompt = BASE_PROMPTS.get(sport, BASE_PROMPTS["basketball"])

        # Combine sport-specific and general tags
        self.available_tags = (
            SPORTS_TAGS.get(sport, SPORTS_TAGS["basketball"]) +
            SPORTS_TAGS["general"]
        )

    def build_prompt(self, preference_agent):
        """
        Build a prompt using the preference agent's learned preferences

        Args:
            preference_agent: PreferenceAgent instance with learned preferences

        Returns:
            tuple: (prompt_string, list_of_tags_used)
        """
        # Decide whether to explore or exploit
        if preference_agent.should_explore():
            # Exploration: use random tags
            selected_tags = preference_agent.get_exploration_tags(
                self.available_tags,
                n=LEARNING_SETTINGS["top_tags_count"]
            )
            mode = "explore"
        else:
            # Exploitation: use best performing tags
            best_tags = preference_agent.get_best_tags()

            # Filter to only include tags from our available pool
            selected_tags = [t for t in best_tags if t in self.available_tags]

            # If we don't have enough learned tags, supplement with random ones
            if len(selected_tags) < LEARNING_SETTINGS["top_tags_count"]:
                remaining = LEARNING_SETTINGS["top_tags_count"] - len(selected_tags)
                available = [t for t in self.available_tags if t not in selected_tags]
                if available:
                    selected_tags += random.sample(available, min(remaining, len(available)))

            mode = "exploit"

        # Build final prompt
        if selected_tags:
            tags_string = ", ".join(selected_tags)
            full_prompt = f"{self.base_prompt}, {tags_string}"
        else:
            full_prompt = self.base_prompt
            selected_tags = []

        return full_prompt, selected_tags, mode

    def build_custom_prompt(self, tags):
        """
        Build a prompt with specific tags (for testing)

        Args:
            tags: List of tags to include

        Returns:
            str: Complete prompt
        """
        if tags:
            tags_string = ", ".join(tags)
            return f"{self.base_prompt}, {tags_string}"
        return self.base_prompt

    def set_sport(self, sport):
        """
        Change the sport type

        Args:
            sport: New sport type
        """
        self.sport = sport
        self.base_prompt = BASE_PROMPTS.get(sport, BASE_PROMPTS["basketball"])
        self.available_tags = (
            SPORTS_TAGS.get(sport, SPORTS_TAGS["basketball"]) +
            SPORTS_TAGS["general"]
        )

    def get_available_tags(self):
        """Get list of all available tags for current sport"""
        return self.available_tags.copy()

    def add_custom_tag(self, tag):
        """
        Add a custom tag to the available pool

        Args:
            tag: Tag string to add
        """
        if tag not in self.available_tags:
            self.available_tags.append(tag)

    def remove_tag(self, tag):
        """
        Remove a tag from the available pool

        Args:
            tag: Tag string to remove
        """
        if tag in self.available_tags:
            self.available_tags.remove(tag)
