import cv2
import time
from vision_engine import VisionEngine
from gesture_processor import GestureProcessor
from system_controller import SystemController
from utils import draw_text_with_background, get_hand_label

def main():
    # Initialize modules
    vision = VisionEngine()
    gestures = GestureProcessor()
    controller = SystemController()

    # Open Camera
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: Could not open camera.")
        return

    print("Starting Hand Gesture Control... Press 'q' to exit.")
    
    # Explicitly create window
    cv2.namedWindow('Hand Gesture Control', cv2.WINDOW_NORMAL)
    cv2.moveWindow('Hand Gesture Control', 100, 100)
    # cv2.startWindowThread() # Disabled: can conflict on some macOS setups

    frame_count = 0
    
    # Popup state
    popup_text = ""
    popup_start_time = 0
    popup_duration = 1.0 

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame")
            break

        # Flip
        frame = cv2.flip(frame, 1)

        # Force window update logs
        if frame_count == 0:
            print("First frame captured. Processing...")

        # Process Vision (Enable again since test_cv passed)
        try:
            results = vision.process_frame(frame)
        except Exception as e:
            print(f"Vision crash: {e}")
            break

        vision.draw_landmarks(frame, results)

        # Process Gestures
        if results and results.multi_hand_landmarks:
            for i, hand_landmarks in enumerate(results.multi_hand_landmarks):
                label = get_hand_label(i, hand_landmarks, results)
                if not label: continue

                gesture_data = gestures.process_hand(label, hand_landmarks)
                
                # Visual Debug
                h, w, c = frame.shape
                cx, cy = int(hand_landmarks.landmark[0].x * w), int(hand_landmarks.landmark[0].y * h)
                status_text = f"{label}: Active" if gesture_data['active'] else f"{label}: Idle"
                draw_text_with_background(frame, status_text, (cx, cy), code_color=(0, 255, 0))

                # Handle Actions
                for action in gesture_data['actions']:
                    # Trigger System Control
                    triggered = False
                    
                    # Volume (Right Hand)
                    if label == 'Right':
                        if action == 'INCREASE': 
                            controller.set_volume(5)
                            popup_text = "Volume UP"
                            triggered = True
                        elif action == 'DECREASE': 
                            controller.set_volume(-5)
                            popup_text = "Volume DOWN"
                            triggered = True
                    
                    # Left Hand Commands
                    elif label == 'Left':
                        triggered = True
                        if action == 'PLAY_PAUSE':
                            controller.control_media('PLAY_PAUSE')
                            popup_text = "⏯ PLAY/PAUSE"
                        elif action == 'SWIPE_RIGHT':
                            controller.control_media('NEXT')
                            popup_text = "⏭ NEXT"
                        elif action == 'SWIPE_LEFT':
                            controller.control_media('PREV')
                            popup_text = "⏮ PREV"
                        elif action == 'SWIPE_UP':
                            controller.control_window('MISSION_CONTROL')
                            popup_text = "Mission Control"
                        elif action == 'SWIPE_DOWN':
                            controller.control_window('SHOW_DESKTOP')
                            popup_text = "Show Desktop"
                        elif action == 'SPOTLIGHT':
                            controller.control_system('SPOTLIGHT')
                            popup_text = "🔍 Spotlight"
                        elif action == 'MUTE':
                            controller.control_system('MUTE')
                            popup_text = "🔇 Mute"
                    
                    if triggered:
                        popup_start_time = time.time()

        # Draw Popup HUD
        if time.time() - popup_start_time < popup_duration:
            # Draw centered text
            h, w, _ = frame.shape
            font = cv2.FONT_HERSHEY_SIMPLEX
            scale = 2
            thickness = 5
            (text_w, text_h), _ = cv2.getTextSize(popup_text, font, scale, thickness)
            
            # Center
            px, py = (w - text_w) // 2, (h + text_h) // 2
            
            # Semi-transparent BG
            overlay = frame.copy()
            cv2.rectangle(overlay, (px - 20, py - text_h - 20), (px + text_w + 20, py + 20), (0, 0, 0), -1)
            alpha = 0.6
            frame = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)
            
            cv2.putText(frame, popup_text, (px, py), font, scale, (255, 255, 255), thickness)

        cv2.imshow('Hand Gesture Control', frame)

        if cv2.waitKey(5) & 0xFF == ord('q'):
            break
            
        frame_count += 1

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nExiting Gracefully.")
        cv2.destroyAllWindows()
