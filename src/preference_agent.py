"""
Preference Agent - Learns user preferences based on reaction rewards
"""

import json
import random
from collections import defaultdict
from pathlib import Path
from src.config import LEARNING_SETTINGS


class PreferenceAgent:
    def __init__(self, save_path="preferences.json"):
        self.save_path = Path(save_path)
        # Track stats for each tag: {tag: {"reward": total, "count": num_occurrences}}
        self.tag_stats = defaultdict(lambda: {"reward": 0.0, "count": 0})
        self.generation_history = []
        self.load()

    def update_preferences(self, tags, reward):
        """
        Update preference scores based on which tags were used and the reward received

        Args:
            tags: List of tags used in the generation
            reward: Reward score from user reaction
        """
        for tag in tags:
            tag = tag.strip()
            self.tag_stats[tag]["reward"] += reward
            self.tag_stats[tag]["count"] += 1

        # Save history
        self.generation_history.append({
            "tags": tags,
            "reward": reward
        })

        # Auto-save after each update
        self.save()

    def get_best_tags(self, n=None):
        """
        Get the N highest-scoring tags based on average reward

        Args:
            n: Number of tags to return (default from config)

        Returns:
            List of top-performing tags
        """
        if n is None:
            n = LEARNING_SETTINGS["top_tags_count"]

        if not self.tag_stats:
            return []

        # Calculate average reward for each tag
        scored_tags = []
        for tag, stats in self.tag_stats.items():
            avg_reward = stats["reward"] / max(1, stats["count"])
            scored_tags.append((tag, avg_reward, stats["count"]))

        # Sort by average reward (descending)
        scored_tags.sort(key=lambda x: x[1], reverse=True)

        # Return top N tags
        return [tag for tag, _, _ in scored_tags[:n]]

    def get_exploration_tags(self, tag_pool, n=5):
        """
        Get random tags for exploration

        Args:
            tag_pool: List of available tags to choose from
            n: Number of tags to select

        Returns:
            List of random tags
        """
        return random.sample(tag_pool, min(n, len(tag_pool)))

    def should_explore(self):
        """
        Decide whether to explore (random tags) or exploit (best tags)

        Returns:
            bool: True if should explore, False if should exploit
        """
        # Check if we have enough data to learn from
        total_generations = len(self.generation_history)
        if total_generations < LEARNING_SETTINGS["min_samples_before_learning"]:
            return True

        # Random exploration based on exploration rate
        return random.random() < LEARNING_SETTINGS["exploration_rate"]

    def get_tag_statistics(self):
        """
        Get detailed statistics about tag performance

        Returns:
            List of dicts with tag stats, sorted by performance
        """
        stats = []
        for tag, data in self.tag_stats.items():
            avg_reward = data["reward"] / max(1, data["count"])
            stats.append({
                "tag": tag,
                "avg_reward": avg_reward,
                "total_reward": data["reward"],
                "count": data["count"]
            })

        stats.sort(key=lambda x: x["avg_reward"], reverse=True)
        return stats

    def save(self):
        """Save preferences to disk"""
        # Convert numpy types to Python native types for JSON serialization
        def convert_to_native(obj):
            """Recursively convert numpy types to Python native types"""
            if isinstance(obj, dict):
                return {k: convert_to_native(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_to_native(item) for item in obj]
            elif hasattr(obj, 'item'):  # numpy scalar
                return obj.item()
            else:
                return float(obj) if isinstance(obj, (int, float)) else obj

        data = {
            "tag_stats": convert_to_native(dict(self.tag_stats)),
            "generation_history": convert_to_native(self.generation_history)
        }

        with open(self.save_path, 'w') as f:
            json.dump(data, f, indent=2)

    def load(self):
        """Load preferences from disk"""
        if not self.save_path.exists():
            return

        try:
            with open(self.save_path, 'r') as f:
                data = json.load(f)

            # Restore tag stats
            for tag, stats in data.get("tag_stats", {}).items():
                self.tag_stats[tag] = stats

            self.generation_history = data.get("generation_history", [])

        except Exception as e:
            print(f"Error loading preferences: {e}")

    def reset(self):
        """Reset all learned preferences"""
        self.tag_stats.clear()
        self.generation_history = []
        self.save()

    def get_summary(self):
        """Get a summary of learning progress"""
        total_gens = len(self.generation_history)
        if total_gens == 0:
            return "No generations yet"

        avg_reward = sum(h["reward"] for h in self.generation_history) / total_gens
        best_tags = self.get_best_tags(3)

        return {
            "total_generations": total_gens,
            "average_reward": avg_reward,
            "top_tags": best_tags,
            "unique_tags_tried": len(self.tag_stats)
        }
