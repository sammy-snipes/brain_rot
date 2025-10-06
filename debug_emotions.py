"""
Debug tool to see what DeepFace is detecting in real-time
Shows the webcam feed with emotion labels and all emotion scores
"""

import cv2
import time
from deepface import DeepFace

def main():
    # Open webcam
    camera_index = 0  # Change if needed
    cap = cv2.VideoCapture(camera_index)

    if not cap.isOpened():
        print("Error: Could not open webcam")
        return

    print("Starting emotion debug viewer...")
    print("Press 'q' to quit")
    print("Press 's' to save current frame\n")

    last_analysis_time = 0
    analysis_interval = 0.5  # Analyze every 0.5 seconds
    current_emotions = {}
    dominant_emotion = "neutral"

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame")
            break

        current_time = time.time()

        # Analyze emotions at intervals
        if current_time - last_analysis_time >= analysis_interval:
            try:
                result = DeepFace.analyze(
                    frame,
                    actions=['emotion'],
                    enforce_detection=False,
                    silent=True
                )

                if isinstance(result, list):
                    result = result[0]

                current_emotions = result['emotion']
                dominant_emotion = result['dominant_emotion']
                last_analysis_time = current_time

            except Exception as e:
                current_emotions = {}
                dominant_emotion = f"Error: {str(e)}"

        # Create a copy for drawing
        display_frame = frame.copy()

        # Draw dominant emotion
        cv2.putText(
            display_frame,
            f"DOMINANT: {dominant_emotion}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (0, 255, 0),
            2
        )

        # Draw all emotion scores
        y_offset = 70
        if current_emotions:
            sorted_emotions = sorted(current_emotions.items(), key=lambda x: x[1], reverse=True)
            for emotion, score in sorted_emotions:
                color = (0, 255, 0) if emotion == dominant_emotion else (255, 255, 255)
                text = f"{emotion}: {score:.1f}%"
                cv2.putText(
                    display_frame,
                    text,
                    (10, y_offset),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    color,
                    2
                )
                y_offset += 30

        # Show the frame
        cv2.imshow('Emotion Debug Viewer', display_frame)

        # Handle key presses
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('s'):
            filename = f"debug_frame_{int(time.time())}.jpg"
            cv2.imwrite(filename, frame)
            print(f"Saved frame to {filename}")
            print(f"Emotions: {current_emotions}")

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
