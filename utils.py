import cv2
import numpy as np

def draw_text_with_background(img, text, position, font_scale=0.7, thickness=2, text_color=(255, 255, 255), code_color=(0, 0, 0)):
    """
    Draws text with a background rectangle for better visibility.
    """
    font = cv2.FONT_HERSHEY_SIMPLEX
    (text_width, text_height), baseline = cv2.getTextSize(text, font, font_scale, thickness)
    
    x, y = position
    
    # Background rectangle
    cv2.rectangle(img, (x, y - text_height - 10), (x + text_width + 10, y + 5), code_color, -1)
    
    # Text
    cv2.putText(img, text, (x + 5, y), font, font_scale, text_color, thickness)

def get_hand_label(index, hand_landmarks, results):
    """
    Helper to get 'Left' or 'Right' label from MediaPipe results.
    MediaPipe mirrors inputs by default for selfie-view logic, so 'Left' might mean the user's right hand if not flipped.
    We'll handle this logic centrally here.
    """
    output = None
    if results.multi_handedness:
        # multi_handedness is a list of Message objects
        # We need the one corresponding to the index of the landmarks
        if index < len(results.multi_handedness):
            label_obj = results.multi_handedness[index].classification[0]
            output = label_obj.label # 'Left' or 'Right'
    return output
