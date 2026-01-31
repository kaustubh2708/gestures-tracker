import math
import numpy as np
import time

class GestureProcessor:
    """
    Analyzes hand landmarks to detect activation and gestures.
    """
    def __init__(self, activation_threshold=0.05):
        self.activation_threshold = activation_threshold
        # State tracking per hand (Left/Right)
        # Structure: 'Left': {'active': False, 'angle': 0, ...}
        self.state = {
            'Left': {'active': False, 'prev_angle': None, 'accumulator': 0},
            'Right': {'active': False, 'prev_angle': None, 'accumulator': 0}
        }

    def is_pinch_active(self, landmarks):
        """
        Check if Thumb(4), Index(8), and Middle(12) are close together.
        """
        # Get coordinates
        thumb = np.array([landmarks.landmark[4].x, landmarks.landmark[4].y])
        index = np.array([landmarks.landmark[8].x, landmarks.landmark[8].y])
        middle = np.array([landmarks.landmark[12].x, landmarks.landmark[12].y])

        # Simple distance check: max distance between any pair < threshold
        d1 = np.linalg.norm(thumb - index)
        d2 = np.linalg.norm(index - middle)
        d3 = np.linalg.norm(thumb - middle)

        return (d1 < self.activation_threshold) and \
               (d2 < self.activation_threshold) and \
               (d3 < self.activation_threshold)

    def process_hand(self, hand_label, landmarks):
        """
        Process a single hand's landmarks and return actions based on pinch distance.
        """
        if hand_label == 'Right':
            return self._process_right_hand(landmarks)
        else:
            return self._process_left_hand(landmarks)

    def _process_right_hand(self, landmarks):
        """
        Right Hand: Volume Control (Pinch Distance).
        """
        actions = []
        current_dist = self._calculate_distance(landmarks, 4, 8) # Thumb-Index
        
        # Track previous distance
        prev_dist = self.state['Right'].get('prev_dist', None)
        
        if prev_dist is not None:
             delta = current_dist - prev_dist
             # Threshold: 0.005 is good for responsiveness
             if abs(delta) > 0.005:
                 if delta > 0:
                     actions.append('INCREASE')
                 else:
                     actions.append('DECREASE')
                 
                 self.state['Right']['prev_dist'] = current_dist
        else:
            self.state['Right']['prev_dist'] = current_dist

        return {'actions': actions, 'active': True}

    def _process_left_hand(self, landmarks):
        """
        Left Hand: Commander (Media, Window, Shortcuts).
        """
        actions = []
        now = time.time()
        
        # Debounce/Cooldown check
        last_action_time = self.state['Left'].get('last_action_time', 0)
        if now - last_action_time < 1.0: # 1 second cooldown between discrete actions
            return {'actions': [], 'active': True}

        # 1. Detect Fingers Up (Boolean List [Index, Middle, Ring, Pinky])
        fingers = self._fingers_up(landmarks)
        
        # 2. Check Static Poses
        pose = None
        # Strict checks!
        if fingers == [1, 1, 1, 1]: # All 4 non-thumb fingers up (Open Palm)
            pose = 'OPEN_PALM'
        elif fingers == [1, 1, 0, 0]: # Peace (Index+Middle UP, Ring+Pinky DOWN)
            pose = 'PEACE'
        elif fingers == [1, 0, 0, 1]: # Rock (Index+Pinky UP, Middle+Ring DOWN)
            pose = 'ROCK'
        
        # Static Pose Logic with "Hold" Verification
        # prevents accidental triggers during transition (e.g. opening hand passes through Peace)
        if pose:
            # Check if this pose is same as last frame
            if self.state['Left'].get('last_pose') == pose:
                self.state['Left']['pose_frames'] = self.state['Left'].get('pose_frames', 0) + 1
            else:
                self.state['Left']['last_pose'] = pose
                self.state['Left']['pose_frames'] = 1
            
            # TRIGGER only if held for X frames (e.g. 5 frames @ 30fps = ~0.15s)
            if self.state['Left']['pose_frames'] >= 5:
                 if pose == 'OPEN_PALM':
                     actions.append('PLAY_PAUSE')
                 elif pose == 'PEACE':
                     actions.append('SPOTLIGHT')
                 elif pose == 'ROCK':
                     actions.append('MUTE')
                 
                 # Reset to avoid rapid fire? 
                 # The cooldown at top takes care of it once we return action.
                 # But we might want to reset frames.
        else:
            self.state['Left']['last_pose'] = None
            self.state['Left']['pose_frames'] = 0

        if actions:
            self.state['Left']['last_action_time'] = now
            self.state['Left']['pose_frames'] = 0 # Reset hold
            return {'actions': actions, 'active': True}

        # 3. Check Dynamic Swipes (if no static pose matched)
        # Only check swipes if NO static pose is being held?
        # Or simultaneous?
        # Let's check swipes only if pose is None to avoid noise.
        
        # Track Wrist Position
        wrist = landmarks.landmark[0]
        x, y = wrist.x, wrist.y
        
        prev_pos = self.state['Left'].get('prev_pos', (x, y))
        dx = x - prev_pos[0]
        dy = y - prev_pos[1]
        
        # Update prev pos
        self.state['Left']['prev_pos'] = (x, y)
        
        # Threshold for swipe 
        swipe_threshold = 0.08 # Increased threshold for intent
        
        if abs(dx) > swipe_threshold or abs(dy) > swipe_threshold:
            # Dominant axis
            if abs(dx) > abs(dy):
                if dx > 0: actions.append('SWIPE_RIGHT')
                else: actions.append('SWIPE_LEFT')
            else:
                if dy > 0: actions.append('SWIPE_DOWN')
                else: actions.append('SWIPE_UP')
            
            if actions:
                self.state['Left']['last_action_time'] = now

        return {'actions': actions, 'active': True}

    def _calculate_distance(self, landmarks, idx1, idx2):
        """
        Calculate normalized distance between two landmarks.
        """
        p1 = np.array([landmarks.landmark[idx1].x, landmarks.landmark[idx1].y])
        p2 = np.array([landmarks.landmark[idx2].x, landmarks.landmark[idx2].y])
        return np.linalg.norm(p1 - p2)

    def _fingers_up(self, landmarks):
        """
        Returns list of 5 booleans [Thumb, Index, Middle, Ring, Pinky] (1 if extended, 0 if folded).
        """
        fingers = []
        
        # Tips identifiers: 4, 8, 12, 16, 20
        # PIP/MCP identifiers for comparison (to check if bent)
        
        # Thumb: compare x dim (if hand is vertical). 
        # Better: compare Tip x to IP x? 
        # Thumb is tricky depending on hand orientation.
        # Simple heuristic: Tip is "outside" relative to Knuckle?
        # For simplicity, let's assume Right Hand Thumb is Left of Index, Left Hand Thumb is Right of Index.
        # This is `process_left_hand`, so it's a Left Hand.
        # Left Hand (Palm facing camera): Thumb [4] should be to the Right (larger x) of knuckle [2]? 
        # Or just use y check for all non-thumbs?
        
        # Coordinates (y increases down)
        
        # Thumb: Check if tip is "far" from Index MCP? 
        # Let's use standard y-check for 4 fingers.
        # Tip < PIP (Tip is higher than joint) -> Extended.
        
        # Index (8), Middle (12), Ring (16), Pinky (20)
        # Compare Tip y vs PIP y (6, 10, 14, 18)
        
        # Thumb (4) vs IP (3). If x distance?
        # Let's try x-based for Thumb.
        # Left Hand: Thumb is on Right side of hand (visually).
        # Extended: Tip x > IP x ?
        # This breaks if hand rotates.
        # Let's skip Thumb for strictly simplified poses. 
        # Peace = Index+Middle. Rock = Index+Pinky. Palm = All.
        # We can implement a robust one later.
        
        # Index
        fingers.append(1 if landmarks.landmark[8].y < landmarks.landmark[6].y else 0)
        # Middle
        fingers.append(1 if landmarks.landmark[12].y < landmarks.landmark[10].y else 0)
        # Ring
        fingers.append(1 if landmarks.landmark[16].y < landmarks.landmark[14].y else 0)
        # Pinky
        fingers.append(1 if landmarks.landmark[20].y < landmarks.landmark[18].y else 0)
        
        # Add Thumb dummy (always 0 or smart check)
        # Let's try a simple Thumb check: Is tip x > (or <) MCP x?
        # Actually for Open Palm we need thumb.
        # For Peace/Rock we usually fold thumb.
        # Let's just track 4 fingers for now and infer thumb implicitly or ignore it.
        # Wait, the signature expects 5 items in the list based on my logic above.
        
        # Let's add Thumb at index 0.
        # Check alignment with Index finger?
        # If distance(ThumbTip, IndexMCP) > Threshold ?
        # Let's just say for "Open Palm", we expect 4 fingers up.
        # For "Peace", 2 fingers.
        # For "Rock", 2 fingers (Split).
        
        # Re-mapping:
        # [Index, Middle, Ring, Pinky]
        
        # OPEN_PALM: [1, 1, 1, 1] (Forget thumb for robust detection)
        # PEACE: [1, 1, 0, 0]
        # ROCK: [1, 0, 0, 1]
        
        # So return 5 items but logic uses 4?
        # Let's fix process_left_hand logic to use this 4-bit signature.
        
        return fingers # Returns [Index, Middle, Ring, Pinky] logic.

