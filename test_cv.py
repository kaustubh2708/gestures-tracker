import cv2
import time

def test():
    print("Initializing Camera...")
    cap = cv2.VideoCapture(0)
    
    print("Creating Window...")
    cv2.namedWindow('Test Window', cv2.WINDOW_NORMAL)
    cv2.moveWindow('Test Window', 100, 100)
    
    print("Starting Loop. Press 'q' to exit.")
    frame_count = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to read frame")
            break
            
        cv2.imshow('Test Window', frame)
        
        # Critical: Valid waitKey
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            print("Exit requested.")
            break
            
        frame_count += 1
        if frame_count % 30 == 0:
            print(f"Frame {frame_count} processed")

    cap.release()
    cv2.destroyAllWindows()
    print("Done.")

if __name__ == "__main__":
    test()
