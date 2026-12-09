import cv2
import socket
import struct

# 데스크탑 PC(서버)의 로컬 IP 주소와 포트 번호
SERVER_IP = "192.168.0.10"  # 실제 PC의 IP로 변경 필요
SERVER_PORT = 9999

# TCP 소켓 생성 및 서버 연결
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect((SERVER_IP, SERVER_PORT))
print(f"서버({SERVER_IP}:{SERVER_PORT}) 연결 완료")

# 카메라 캡처 초기화 (해상도 640x480 설정으로 전송 지연 최소화)
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

try:
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        # 네트워크 대역폭 절약을 위해 JPEG 인코딩
        _, encoded = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 80])
        data = encoded.tobytes()

        # 데이터 길이를 4바이트 빅엔디안 정수로 패킹하여 먼저 전송 후 데이터 본문 전송
        client_socket.sendall(struct.pack(">L", len(data)) + data)

except KeyboardInterrupt:
    print("스트리밍 종료")
finally:
    cap.release()
    client_socket.close()
