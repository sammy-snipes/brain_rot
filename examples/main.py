"""
Main Application - AI Sports Video Generator with Reaction-based Learning
"""

import time
import cv2
from pathlib import Path

from reaction_analyzer import ReactionAnalyzer
from preference_agent import PreferenceAgent
from prompt_generator import PromptGenerator
from video_generator import VideoGenerator


class SportsVideoApp:
    def __init__(self, sport="basketball"):
        """
        Initialize the application

        Args:
            sport: Type of sport to generate (basketball, football, soccer)
        """
        print("🏀 Initializing AI Sports Video Generator...")

        self.reaction_analyzer = ReactionAnalyzer()
        self.preference_agent = PreferenceAgent()
        self.prompt_generator = PromptGenerator(sport=sport)
        self.video_generator = VideoGenerator()

        self.current_sport = sport
        self.is_running = False

    def run_loop(self, num_generations=10):
        """
        Main generation loop

        Args:
            num_generations: Number of videos to generate in this session
        """
        print(f"\n{'='*60}")
        print(f"Starting generation loop - {num_generations} videos")
        print(f"Sport: {self.current_sport}")
        print(f"{'='*60}\n")

        try:
            # Start reaction analyzer
            print("📹 Starting webcam for reaction detection...")
            self.reaction_analyzer.start()
            time.sleep(1)  # Give camera time to initialize

            self.is_running = True

            for i in range(num_generations):
                if not self.is_running:
                    break

                print(f"\n{'='*60}")
                print(f"Generation {i+1}/{num_generations}")
                print(f"{'='*60}")

                # Clear previous reactions
                self.reaction_analyzer.clear_reactions()

                # Generate prompt based on learned preferences
                prompt, tags, mode = self.prompt_generator.build_prompt(self.preference_agent)

                print(f"\n📝 Prompt ({mode} mode):")
                print(f"   {prompt}")
                print(f"\n🏷️  Tags: {', '.join(tags)}")

                # Generate video
                video_path = self.video_generator.generate(prompt)

                # Play video and capture reactions
                print(f"\n▶️  Playing video and capturing reactions...")
                start_time = time.time()
                self._play_video(video_path)
                end_time = time.time()

                # Get reactions during video playback
                reactions = self.reaction_analyzer.get_reactions_since(start_time)

                # Compute reward
                reward = self.reaction_analyzer.compute_reward(reactions)

                print(f"\n📊 Reaction Analysis:")
                print(f"   Reactions captured: {len(reactions)}")
                if reactions:
                    emotions = [r['emotion'] for r in reactions]
                    print(f"   Emotions: {', '.join(emotions)}")
                print(f"   Reward: {reward:.3f}")

                # Update preferences
                self.preference_agent.update_preferences(tags, reward)

                # Show learning progress
                summary = self.preference_agent.get_summary()
                print(f"\n🧠 Learning Progress:")
                print(f"   Total generations: {summary['total_generations']}")
                print(f"   Average reward: {summary['average_reward']:.3f}")
                print(f"   Top tags: {', '.join(summary['top_tags'][:3])}")

                # Short pause between generations
                if i < num_generations - 1:
                    print(f"\nNext generation in 3 seconds...")
                    time.sleep(3)

        except KeyboardInterrupt:
            print("\n\n⚠️  Interrupted by user")

        finally:
            self.stop()

    def run_interactive(self):
        """
        Interactive mode - generate one video at a time with user control
        """
        print(f"\n{'='*60}")
        print("Interactive Mode")
        print(f"{'='*60}")
        print("Press 'n' for next video, 'q' to quit, 's' for statistics")

        try:
            self.reaction_analyzer.start()
            time.sleep(1)

            self.is_running = True
            generation_count = 0

            while self.is_running:
                generation_count += 1
                print(f"\n{'='*60}")
                print(f"Generation {generation_count}")
                print(f"{'='*60}")

                self.reaction_analyzer.clear_reactions()

                # Generate
                prompt, tags, mode = self.prompt_generator.build_prompt(self.preference_agent)
                print(f"\n📝 Prompt ({mode}): {prompt}")
                print(f"🏷️  Tags: {', '.join(tags)}")

                video_path = self.video_generator.generate(prompt)

                # Play and analyze
                start_time = time.time()
                self._play_video(video_path)

                reactions = self.reaction_analyzer.get_reactions_since(start_time)
                reward = self.reaction_analyzer.compute_reward(reactions)

                print(f"\n📊 Reward: {reward:.3f}")

                self.preference_agent.update_preferences(tags, reward)

                # Wait for user input
                print("\nPress 'n' for next, 'q' to quit, 's' for stats: ", end='', flush=True)
                # Note: In a real implementation, you'd use a proper input method
                # For now, auto-continue after a delay
                time.sleep(2)

        except KeyboardInterrupt:
            print("\n\n⚠️  Interrupted by user")

        finally:
            self.stop()

    def _play_video(self, video_path):
        """
        Play video using OpenCV

        Args:
            video_path: Path to video file
        """
        cap = cv2.VideoCapture(str(video_path))

        if not cap.isOpened():
            print(f"Error: Could not open video {video_path}")
            return

        window_name = "AI Sports Highlight"
        cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                break

            cv2.imshow(window_name, frame)

            # Wait for the appropriate time between frames
            # 1 = 1ms, adjust based on video fps
            key = cv2.waitKey(42) & 0xFF  # ~24 fps
            if key == ord('q') or key == 27:  # q or ESC
                break

        cap.release()
        cv2.destroyWindow(window_name)

    def show_statistics(self):
        """Display detailed learning statistics"""
        print(f"\n{'='*60}")
        print("📊 Learning Statistics")
        print(f"{'='*60}")

        summary = self.preference_agent.get_summary()
        print(f"\nTotal Generations: {summary['total_generations']}")
        print(f"Average Reward: {summary['average_reward']:.3f}")
        print(f"Unique Tags Tried: {summary['unique_tags_tried']}")

        print(f"\n{'='*60}")
        print("Top Performing Tags")
        print(f"{'='*60}")

        stats = self.preference_agent.get_tag_statistics()
        for i, stat in enumerate(stats[:10], 1):
            print(f"{i:2d}. {stat['tag']:20s} | "
                  f"Avg: {stat['avg_reward']:6.3f} | "
                  f"Count: {stat['count']:3d} | "
                  f"Total: {stat['total_reward']:7.3f}")

    def change_sport(self, sport):
        """
        Change the sport type

        Args:
            sport: New sport (basketball, football, soccer)
        """
        self.current_sport = sport
        self.prompt_generator.set_sport(sport)
        print(f"Sport changed to: {sport}")

    def stop(self):
        """Stop the application and cleanup"""
        print("\n🛑 Stopping application...")
        self.is_running = False
        self.reaction_analyzer.stop()
        print("✅ Stopped cleanly")


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(description="AI Sports Video Generator with Reaction Learning")
    parser.add_argument("--sport", choices=["basketball", "football", "soccer"],
                       default="basketball", help="Sport type to generate")
    parser.add_argument("--num-generations", type=int, default=10,
                       help="Number of videos to generate")
    parser.add_argument("--interactive", action="store_true",
                       help="Run in interactive mode")
    parser.add_argument("--stats", action="store_true",
                       help="Show statistics and exit")

    args = parser.parse_args()

    app = SportsVideoApp(sport=args.sport)

    if args.stats:
        app.show_statistics()
    elif args.interactive:
        app.run_interactive()
    else:
        app.run_loop(num_generations=args.num_generations)


if __name__ == "__main__":
    main()
