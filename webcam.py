import cv2

print("Opening camera...")
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("❌ Camera not found!")
    exit()

print("✅ Camera opened! Press 'q' to quit")

while True:
    ret, frame = cap.read()
    
    if not ret:
        print("Can't read frame")
        break
    
    # Show the frame
    cv2.imshow('Nayan360 Camera', frame)
    
    # Press 'q' to quit
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()