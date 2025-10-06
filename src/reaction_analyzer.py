"""
Reaction Analyzer - Captures and analyzes user emotions from webcam
"""

import cv2
import time
from collections import defaultdict
from deepface import DeepFace
import threading
import queue
from src.config import REACTION_SETTINGS, REWARD_MAP


class ReactionAnalyzer:
    def __init__(self):
        self.camera = None
        self.is_running = False
        self.reactions = []
        self.reaction_queue = queue.Queue()
        self.thread = None

    def start(self):
        """Start the webcam and emotion detection"""
        self.camera = cv2.VideoCapture(REACTION_SETTINGS["camera_index"])
        if not self.camera.isOpened():
            raise RuntimeError("Could not open webcam")

        self.is_running = True
        self.reactions = []
        self.thread = threading.Thread(target=self._capture_loop, daemon=True)
        self.thread.start()

    def stop(self):
        """Stop capturing and release camera"""
        self.is_running = False
        if self.thread:
            self.thread.join(timeout=2)
        if self.camera:
            self.camera.release()

    def _capture_loop(self):
        """Background thread that captures emotions"""
        last_check = 0

        while self.is_running:
            ret, frame = self.camera.read()
            if not ret:
                continue

            current_time = time.time()

            # Check emotion at specified interval
            if current_time - last_check >= REACTION_SETTINGS["detection_interval"]:
                try:
                    # Analyze emotion using DeepFace
                    result = DeepFace.analyze(
                        frame,
                        actions=['emotion'],
                        enforce_detection=False,
                        silent=True
                    )

                    if isinstance(result, list):
                        result = result[0]

                    # Get dominant emotion
                    emotion = result['dominant_emotion']

                    # Get emotion scores for intensity
                    emotion_scores = result['emotion']
                    intensity = emotion_scores[emotion] / 100.0  # normalize to 0-1

                    reaction = {
                        "timestamp": current_time,
                        "emotion": emotion,
                        "intensity": intensity
                    }

                    self.reactions.append(reaction)
                    self.reaction_queue.put(reaction)

                except Exception as e:
                    # No face detected or other error - log neutral
                    reaction = {
                        "timestamp": current_time,
                        "emotion": "neutral",
                        "intensity": 0.0
                    }
                    self.reactions.append(reaction)

                last_check = current_time

            # Small sleep to prevent CPU overuse
            time.sleep(0.1)

    def get_reactions_since(self, start_time):
        """Get all reactions since a specific timestamp"""
        return [r for r in self.reactions if r["timestamp"] >= start_time]

    def clear_reactions(self):
        """Clear stored reactions"""
        self.reactions = []
        # Clear queue
        while not self.reaction_queue.empty():
            try:
                self.reaction_queue.get_nowait()
            except queue.Empty:
                break

    def compute_reward(self, reactions):
        """
        Compute overall reward from a list of reactions

        Args:
            reactions: List of reaction dicts with 'emotion' and 'intensity'

        Returns:
            float: Total reward score
        """
        if not reactions:
            return 0.0

        total_reward = 0.0
        for reaction in reactions:
            emotion = reaction["emotion"]
            intensity = reaction["intensity"]
            base_reward = REWARD_MAP.get(emotion, 0.0)
            total_reward += base_reward * intensity

        # Normalize by number of reactions
        return total_reward / len(reactions)

    def get_latest_emotion(self):
        """Get the most recent emotion detected"""
        if self.reactions:
            return self.reactions[-1]
        return {"emotion": "neutral", "intensity": 0.0, "timestamp": time.time()}
