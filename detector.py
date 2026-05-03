from config import HEAD_TURN_THRESHOLD, LOOK_DOWN_THRESHOLD

def is_head_turned(mesh_results, frame_width):
    if not mesh_results.multi_face_landmarks:
        return False
    
    landmarks = mesh_results.multi_face_landmarks[0].landmark

    nose_x = landmarks[1].x
    left_face_x = landmarks[234].x
    right_face_x = landmarks[454].x

    face_center_x = (left_face_x + right_face_x) / 2
    turn_amount = abs(nose_x - face_center_x)

    return turn_amount > HEAD_TURN_THRESHOLD

def is_looking_down(mesh_results):
    if not mesh_results.multi_face_landmarks:
        return False
    
    landmarks = mesh_results.multi_face_landmarks[0].landmark

    nose_y = landmarks[1].y
    forehead_y = landmarks[10].y
    chin_y = landmarks[152].y

    face_height = chin_y - forehead_y

    if face_height <= 0:
        return False
    
    nose_position = (nose_y - forehead_y) / face_height

    return nose_position > 0.58 + LOOK_DOWN_THRESHOLD