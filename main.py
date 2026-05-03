import cv2
import mediapipe as mp
import time
import random
from datetime import datetime

from config import (
        DISTRACTION_THRESHOLD,
        MISSING_GRACE_PERIOD,
        HEAD_TURN_TIME_THRESHOLD,
        LOOK_DOWN_TIME_THRESHOLD,
        TOO_FAR_BOX_AREA_THRESHOLD,
        TOO_FAR_TIME_THRESHOLD,
        TIPS
)

from detector import is_head_turned, is_looking_down
from notifier import send_notification
from logger import log_distraction_event
from session import FocusSession

mp_face_detection = mp.solutions.face_detection
mp_drawing = mp.solutions.drawing_utils
mp_face_mesh = mp.solutions.face_mesh

cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Error: Could not open webcam.")
    exit()

print("press 's' to start session")
print("Press 'e' to end the session")
print("Press 'q' to quit")

session = FocusSession()

too_far_start_time = None
look_down_start_time = None
head_turn_start_time = None
face_lost_time = None
missing_start_time = None
distraction_active = False
last_alert_time = 0
distraction_level = 0

with mp_face_detection.FaceDetection(
    model_selection=0,
    min_detection_confidence=0.7
) as face_detection, mp_face_mesh.FaceMesh(
    max_num_faces=1,
    refine_landmarks=True,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7,
)as face_mesh:
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not read frame.")
            break 

        frame = cv2.flip(frame, 1)

        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = face_detection.process(rgb_frame)
        mesh_results = face_mesh.process(rgb_frame)

        face_present = False
        face_box_area = 0

        if results.detections:
            h, w, _ = frame.shape
            
            for detection in results.detections:
                score = detection.score[0]
                bbox = detection.location_data.relative_bounding_box

                box_width = bbox.width * w
                box_height = bbox.height * h
                box_area = box_width * box_height

                if score >= 0.65 and box_area > 10000:
                    face_present = True
                    face_box_area = box_area
                    mp_drawing.draw_detection(frame, detection) 


        head_turned = False
        looking_down = False
        too_far = False
        if face_present:
            head_turned = is_head_turned(mesh_results, frame.shape[1])
            looking_down = is_looking_down(mesh_results)
            toor_far = face_box_area < TOO_FAR_BOX_AREA_THRESHOLD
 
        current_time = time.time()

        if face_present:
            face_lost_time = None
            missing_start_time = None
            missing_duration = 0

            if head_turned:
                look_down_start_time = None
                too_far_start_time = None

                if head_turn_start_time is None:
                    head_turn_start_time = current_time
                
                head_turn_duration = current_time - head_turn_start_time

                if head_turn_duration >= HEAD_TURN_TIME_THRESHOLD:
                    status_text = f"Head Turned: {head_turn_duration:.1f}s"
                    color = (0, 165, 265)

                    if distraction_level == 0:
                        print("Heard Turn Distraction Started")

                        if session.active:
                            log_distraction_event("head_turned", head_turn_duration)
                            session.record_distraction("head_turned")

                            message = f"Looking away for {head_turn_duration:.1f}s - refocus"
                            send_notification("Looking Away", message, priority="high")

                       

                        distraction_level = 1
                else:
                    status_text = f"Looking Away: {head_turn_duration:.1f}s"
                    color = (0, 255, 255)
                
            elif looking_down:
                head_turn_start_time = None
                too_far_start_time = None

                if look_down_start_time is None:
                    look_down_start_time = current_time

                look_down_duration = current_time - look_down_start_time

                if look_down_duration >= LOOK_DOWN_TIME_THRESHOLD:
                    status_text = f"Looking Down: {look_down_duration:.1f}s"
                    color = (255, 0, 255)

                    if distraction_level == 0:
                        print("Looking Down Distraction Started")

                        if session.active:
                            log_distraction_event("looking_down", look_down_duration)
                            session.record_distraction("looking_down")

                            message = f"📱 Looking down for {look_down_duration:.1f}s - stay focused"
                            send_notification("Looking Down", message, priority="high")


                        distraction_level = 1
                else:
                    status_text = f"Possible Phone Use: {look_down_duration:.1f}s"
                    color = (0, 255, 255)

            elif too_far:
                head_turn_start_time = None
                look_down_start_time = None


                if too_far_start_time is None:
                    too_far_start_time = current_time
                
                too_far_duration = current_time - too_far_start_time

                if too_far_duration >= TOO_FAR_TIME_THRESHOLD:
                    status_text = f"Too Far: {too_far_duration:.1f}s"
                    color = (255, 255, 0)

                    if distraction_level == 0:
                        print("Too Far Distraction Started")

                        if session.active:
                            log_distraction_event("too_far", too_far_duration)
                            session.record_distraction("too_far")

                            message = f"Too far from the screen for {too_far_duration:.1f}s"
                            send_notification("Too Far From the Screen", message, priority="default")


                        distraction_level = 1
                else:
                    status_text = f"Leaning back: {too_far_duration:.1f}s"
                    color = (0, 255, 255)
                
             
            else:
                if distraction_level > 0:
                    print("Returned to Focus")
                
                head_turn_start_time = None
                look_down_start_time = None
                too_far_start_time = None
                distraction_level = 0
                status_text = "Focused"
                color = (0, 255, 0)
        
        
        else:
            head_turn_start_time = None
            look_down_start_time = None
            too_far_start_time = None

            if face_lost_time is None:
                face_lost_time = current_time

            time_since_face_lost = current_time - face_lost_time

            if time_since_face_lost < MISSING_GRACE_PERIOD:
                status_text = "Focused"
                color = (0, 255, 0)
                missing_duration = 0

            else: 
                if missing_start_time is None:
                    missing_start_time = current_time
                
                missing_duration = current_time - missing_start_time

                if missing_duration >= DISTRACTION_THRESHOLD:
                    status_text = "Distracted"
                    color = (0, 0, 255)

                    current_time_str = datetime.now().strftime("%H:%M:%S")
                    tip = random.choice(TIPS)

                    if distraction_level == 0:
                        print("Distraction Started")

                        if session.active:
                            log_distraction_event("face_missing", missing_duration)
                            session.record_distraction("face_missing")
                        
                            title = "Brief Distraction"
                            message =  (
                                f"⏰ {current_time_str}\n"
                                f"Distracted for {missing_duration:.1f}s\n"
                                f"{tip}"
                            )
                        
                            send_notification(title, message, priority="default")
                        
                        distraction_level = 1
                    
                    elif missing_duration >= 8 and distraction_level == 1:
                        if session.active:
                            title = "Refocus Reminder"
                            message = (
                                f"⚠️ {current_time_str}\n"
                                f"Distracted for {missing_duration:.1f}s\n"
                                f"{tip}"
                            )
                        
                            send_notification(title, message, priority="high")


                        distraction_level = 2
                    
                    elif missing_duration >=15 and distraction_level == 2:
                        if session.active:
                            title = "Long Distraction"
                            message = (
                                f"🚨 {current_time_str}\n"
                                f"Long distraction: {missing_duration:.1f}s\n"
                                f"Lock-IN."
                            )
                        
                            send_notification(title, message, priority="urgent")


                        distraction_level = 3
                
                else:
                    status_text = f"Face Missing: {missing_duration:.1f}s"
                    color = (0, 255, 255)

        session_text = "Session: ACTIVE (tracking)" if session.active else "Session: OFF (press 's')"

        if session.active:
            elapsed = time.time() - session.start_time
            timer_text = f"Time: {elapsed/60:.1f} min"
            timer_color = (0, 255, 0)
        else:
            timer_text = "Time: 0.0 min"
            timer_color = (150, 150, 150)

        cv2.putText(
            frame,
            status_text,
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            color,
            2,
            cv2.LINE_AA
        )

        cv2.putText(
            frame,
            session_text,
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (255, 255, 255),
            2,
            cv2.LINE_AA
        )

        cv2.putText(
           frame,
           "S: start | E: end | Q/ESC: quit",
           (20, 120),
           cv2.FONT_HERSHEY_SIMPLEX,
           0.7,
           (200, 200, 200),
           2,
           cv2.LINE_AA
       )
        
        cv2.putText(
            frame,
            timer_text,
            (20, 160),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            timer_color,
            2, 
            cv2.LINE_AA
       )
        
        cv2.imshow("Distraction Detection", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord('s'):
            session.start()
        
        elif key == ord('p'):
            session.active = not session.active

        elif key == ord('e'):
            session.end()

        elif key == ord('q') or key == 27:
            print("Exiting program...")
            break 

cap.release()
cv2.destroyAllWindows()

   