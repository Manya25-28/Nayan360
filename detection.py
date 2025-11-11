"""
🚨 Nayan360 - Full Multi-Emergency Detection (Final Version)
🔥 Fire & Smoke | 🧍 Fall Detection | 🚗 Vehicle Collision
✅ YOLO + OpenCV only (no MediaPipe)
✅ Red boxes + alert images + cooldown
✅ Works on Python 3.13 perfectly
"""

from ultralytics import YOLO
import cv2
import numpy as np
import math, os, time

# ---------------- CONFIG ----------------
YOLO_WEIGHTS = "yolov8s.pt"
CONF_THRESH = 0.5
OUTPUT_DIR = "detection_outputs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# Fire/Smoke thresholds
FIRE_PIXELS_THRESHOLD = 800
SMOKE_PIXELS_THRESHOLD = 900

# Person fall thresholds
PERSON_CONF_THRESH = 0.6
FALL_RATIO_THRESHOLD = 1.2  # width > height * 1.2 means likely lying down
PERSON_MIN_AREA = 1500

# Vehicle collision thresholds
VEHICLE_CLASSES = ("car", "truck", "bus", "motorbike", "bicycle")
VEHICLE_CONF_THRESH = 0.45
COLLISION_IOU_THRESHOLD = 0.2
COLLISION_SPEED_THRESHOLD = 30.0  # px/sec

# Cooldown between alerts
COOLDOWN_TIME = 5.0

# ---------------- UTILS ----------------
def iou(boxA, boxB):
    xA = max(boxA[0], boxB[0])
    yA = max(boxA[1], boxB[1])
    xB = min(boxA[2], boxB[2])
    yB = min(boxA[3], boxB[3])
    interW = max(0, xB - xA)
    interH = max(0, yB - yA)
    interArea = interW * interH
    if interArea == 0:
        return 0.0
    boxAArea = (boxA[2]-boxA[0])*(boxA[3]-boxA[1])
    boxBArea = (boxB[2]-boxB[0])*(boxB[3]-boxB[1])
    return interArea / float(boxAArea + boxBArea - interArea)

def send_alert(alert_type, frame, info=""):
    ts = int(time.time())
    fn = os.path.join(OUTPUT_DIR, f"{alert_type}_{ts}.jpg")

    alert_frame = frame.copy()
    cv2.putText(alert_frame, f"{alert_type.upper()} ALERT", (30, 50),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
    cv2.imwrite(fn, alert_frame)
    print(f"\n🚨 ALERT: {alert_type.upper()} saved: {fn}")
    if info:
        print("   Info:", info)

def detect_fire_smoke(frame):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    # Fire mask (orange/yellow)
    fire_mask = cv2.inRange(hsv, np.array([5, 120, 150]), np.array([35, 255, 255]))
    # Smoke mask (grayish low saturation)
    smoke_mask = cv2.inRange(hsv, np.array([0, 0, 90]), np.array([180, 60, 230]))
    fire_count = cv2.countNonZero(fire_mask)
    smoke_count = cv2.countNonZero(smoke_mask)
    return fire_count, smoke_count, fire_mask, smoke_mask

# Simple centroid tracker for vehicles
class CentroidTracker:
    def __init__(self, max_age=2.0):
        self.next_id = 0
        self.tracks = {}
        self.max_age = max_age

    def update(self, boxes, now):
        det_centroids = [((b[0]+b[2])//2, (b[1]+b[3])//2) for b in boxes]
        results = {}
        for i, c in enumerate(det_centroids):
            best_id = None
            best_d = 1e12
            for tid, tr in list(self.tracks.items()):
                if now - tr['last_time'] > self.max_age:
                    continue
                tx, ty = tr['centroid']
                d = (tx-c[0])**2 + (ty-c[1])**2
                if d < best_d:
                    best_d = d
                    best_id = tid
            if best_id is not None and best_d < (200**2):
                self.tracks[best_id]['box'] = boxes[i]
                self.tracks[best_id]['centroid'] = det_centroids[i]
                self.tracks[best_id]['last_time'] = now
                self.tracks[best_id]['history'].append((now, det_centroids[i]))
                results[best_id] = self.tracks[best_id]
            else:
                tid = self.next_id
                self.next_id += 1
                self.tracks[tid] = {'box': boxes[i], 'centroid': det_centroids[i],
                                    'last_time': now, 'history': [(now, det_centroids[i])]}
                results[tid] = self.tracks[tid]
        # remove stale
        for tid in list(self.tracks.keys()):
            if now - self.tracks[tid]['last_time'] > self.max_age:
                del self.tracks[tid]
        return results

    def speed_px_per_sec(self, tid):
        tr = self.tracks.get(tid)
        if not tr or len(tr['history']) < 2:
            return 0.0
        (t1, c1), (t2, c2) = tr['history'][-2], tr['history'][-1]
        dt = max(1e-6, t2 - t1)
        return math.hypot(c2[0]-c1[0], c2[1]-c1[1]) / dt

# ---------------- MAIN DETECTOR ----------------
class Nayan360Detector:
    def __init__(self):
        print("Loading YOLO model...")
        self.model = YOLO(YOLO_WEIGHTS)
        self.names = self.model.names
        print("Classes:", self.names)
        self.tracker = CentroidTracker()
        # cooldown timers
        self.last_fire = 0
        self.last_smoke = 0
        self.last_fall = 0
        self.last_collision = 0

    def process_video(self, video_path):
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print("❌ ERROR: cannot open video:", video_path)
            return

        fps = cap.get(cv2.CAP_PROP_FPS) or 30
        print(f"Video FPS: {fps:.2f}")

        while True:
            ret, frame = cap.read()
            if not ret:
                break
            now = time.time()

            # --- YOLO Detections ---
            results = self.model(frame, imgsz=640, conf=CONF_THRESH, verbose=False)
            persons, vehicles = [], []
            for r in results:
                for box in r.boxes:
                    cls = int(box.cls[0])
                    conf = float(box.conf[0])
                    label = self.names[cls]
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    if label == "person" and conf >= PERSON_CONF_THRESH:
                        area = (x2-x1)*(y2-y1)
                        if area > PERSON_MIN_AREA:
                            persons.append((x1,y1,x2,y2))
                    elif label in VEHICLE_CLASSES and conf >= VEHICLE_CONF_THRESH:
                        vehicles.append((x1,y1,x2,y2))

            # --- FALL Detection ---
            for (x1,y1,x2,y2) in persons:
                w = x2 - x1
                h = y2 - y1
                ratio = w / (h + 1e-6)
                if ratio > FALL_RATIO_THRESHOLD and (now - self.last_fall > COOLDOWN_TIME):
                    cv2.rectangle(frame, (x1,y1), (x2,y2), (0,0,255), 4)
                    cv2.putText(frame, "FALL DETECTED", (x1, max(20, y1-10)),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,255), 2)
                    send_alert("fall_detected", frame, f"ratio={ratio:.2f}")
                    self.last_fall = now

            # --- VEHICLE Collision Detection ---
            tracked = self.tracker.update(vehicles, now)
            items = list(tracked.items())
            for i in range(len(items)):
                id1, tr1 = items[i]
                for j in range(i+1, len(items)):
                    id2, tr2 = items[j]
                    b1, b2 = tr1['box'], tr2['box']
                    iou_val = iou(b1, b2)
                    if iou_val > COLLISION_IOU_THRESHOLD:
                        sp1 = self.tracker.speed_px_per_sec(id1)
                        sp2 = self.tracker.speed_px_per_sec(id2)
                        if (sp1 > COLLISION_SPEED_THRESHOLD or sp2 > COLLISION_SPEED_THRESHOLD) and (now - self.last_collision > COOLDOWN_TIME):
                            x1,y1,x2,y2 = b1
                            a1,b1,a2,b2 = b2
                            cv2.rectangle(frame, (x1,y1), (x2,y2), (0,0,255), 4)
                            cv2.rectangle(frame, (a1,b1), (a2,b2), (0,0,255), 4)
                            cv2.putText(frame, "COLLISION", (min(x1,a1), max(20,y1-10)),
                                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,255), 2)
                            send_alert("vehicle_collision", frame, f"IoU={iou_val:.2f}, speed={sp1:.1f}/{sp2:.1f}")
                            self.last_collision = now

            # --- FIRE/SMOKE Detection ---
            fire_count, smoke_count, fire_mask, smoke_mask = detect_fire_smoke(frame)
            combined_mask = cv2.bitwise_or(fire_mask, smoke_mask)
            contours, _ = cv2.findContours(combined_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for c in contours:
                if cv2.contourArea(c) > 700:
                    x, y, w, h = cv2.boundingRect(c)
                    cv2.rectangle(frame, (x,y), (x+w,y+h), (0,0,255), 3)

            if fire_count > FIRE_PIXELS_THRESHOLD and (now - self.last_fire > COOLDOWN_TIME):
                send_alert("fire_detected", frame, f"fire_pixels={fire_count}")
                self.last_fire = now

            if smoke_count > SMOKE_PIXELS_THRESHOLD and (now - self.last_smoke > COOLDOWN_TIME):
                send_alert("smoke_detected", frame, f"smoke_pixels={smoke_count}")
                self.last_smoke = now

            # --- Display Info ---
            cv2.putText(frame, "Press 'Q' to Quit", (10, frame.shape[0]-15),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255,255,255), 2)
            cv2.imshow("🚨 Nayan360 Full Detection", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()
        print("✅ Video processing complete.")

# ---------------- RUN ----------------
if __name__ == "__main__":
    print("="*70)
    print("🚨 Nayan360 - Full YOLO + OpenCV Emergency Detection System")
    print("="*70)
    detector = Nayan360Detector()

    # 🔹 Update this with your real video path
    video_file = r"test_videos\fall_1.mp4.mp4"

    start = time.time()
    detector.process_video(video_file)
    end = time.time()
    print(f"⏱️ Total time: {end-start:.2f}s")
