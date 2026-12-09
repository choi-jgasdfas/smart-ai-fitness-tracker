import cv2
import socket
import struct
import numpy as np
import pygame
from ultralytics import YOLO

# Pygame 오디오 초기화 (음성 안내용)
pygame.mixer.init()

def play_voice(sound_file):
    try:
        pygame.mixer.music.load(sound_file)
        pygame.mixer.music.play()
    except Exception as e:
        print(f"음성 출력 생략 ({sound_file}): {e}")

# 3점(골반-무릎-발목) 사이의 각도 계산 함수
def calculate_angle(a, b, c):
    a, b, c = np.array(a), np.array(b), np.array(c)
    radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
    angle = np.abs(radians * 180.0 / np.pi)
    if angle > 180.0:
        angle = 360 - angle
    return int(angle)

# YOLO11 Pose 모델 로드
model = YOLO("yolo11n-pose.pt")

# TCP 서버 소켓 설정
HOST = "0.0.0.0"
PORT = 9999
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.bind((HOST, PORT))
server_socket.listen(1)
print("라즈베리파이 연결 대기 중...")

conn, addr = server_socket.accept()
print(f"클라이언트 연결됨: {addr}")

data_buffer = b""
payload_size = struct.calcsize(">L")

# 운동 상태 변수 초기화
stage = None
counter = 0
sets = 0
TARGET_REPS = 10
is_counted = False

while True:
    # 1. 프레임 크기 헤더 수신
    while len(data_buffer) < payload_size:
        packet = conn.recv(4096)
        if not packet:
            break
        data_buffer += packet
    if not data_buffer:
        break

    packed_msg_size = data_buffer[:payload_size]
    data_buffer = data_buffer[payload_size:]
    msg_size = struct.unpack(">L", packed_msg_size)[0]

    # 2. 실제 이미지 데이터 수신
    while len(data_buffer) < msg_size:
        data_buffer += conn.recv(4096)
    frame_data = data_buffer[:msg_size]
    data_buffer = data_buffer[msg_size:]

    # 이미지 디코딩
    frame = cv2.imdecode(np.frombuffer(frame_data, dtype=np.uint8), cv2.IMREAD_COLOR)

    # 3. YOLO11 Pose 추론
    results = model(frame, verbose=False)
    annotated_frame = results[0].plot()

    if len(results[0].keypoints) > 0:
        keypoints = results[0].keypoints.xy[0].cpu().numpy()
        confs = results[0].keypoints.conf[0].cpu().numpy()

        # 오른쪽 하체 관절 인덱스 (12: 오른쪽 골반, 14: 오른쪽 무릎, 16: 오른쪽 발목)
        # 왼쪽 측면 촬영 시에는 11(골반), 13(무릎), 15(발목) 사용
        if confs[12] > 0.5 and confs[14] > 0.5 and confs[16] > 0.5:
            hip = keypoints[12]
            knee = keypoints[14]
            ankle = keypoints[16]

            angle = calculate_angle(hip, knee, ankle)

            # 무릎 옆에 현재 각도 표시
            cv2.putText(annotated_frame, str(angle), tuple(knee.astype(int)),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2, cv2.LINE_AA)

            # 핵심 카운팅 로직 적용
            if angle > 160:
                stage = "up"
                is_counted = False
            if angle < 100 and stage == 'up':
                stage = "down"
                counter += 1
                is_counted = True
                play_voice("count.mp3")  # 렙 카운트 음성 안내

                # 10개 완료 시 세트 증가 및 초기화
                if counter >= TARGET_REPS:
                    sets += 1
                    counter = 0
                    play_voice("set_complete.mp3")  # 세트 완료 음성 안내

    # 좌측 상단 상태 UI 박스
    cv2.rectangle(annotated_frame, (0, 0), (260, 130), (245, 117, 16), -1)
    cv2.putText(annotated_frame, "Mode: SQUAT", (15, 35),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    cv2.putText(annotated_frame, f"Reps: {counter} / {TARGET_REPS}", (15, 75),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    cv2.putText(annotated_frame, f"Sets: {sets}", (15, 115),
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    cv2.imshow("YOLO11 Smart Fitness Tracker", annotated_frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

conn.close()
server_socket.close()
cv2.destroyAllWindows()
