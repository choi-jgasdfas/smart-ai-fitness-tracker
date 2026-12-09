# 🏋️ 스마트 AI 피트니스 트래커 (Smart AI Fitness Tracker)

라즈베리파이 3B+와 YOLO11 Pose 모델을 결합한 **실시간 운동 자세 인식 및 자동 카운팅 시스템**입니다.

## 📌 프로젝트 개요
- **개발 인원**: 최정규, 이성무 (신라대학교 인공지능학과)
- **주요 기능**:
  - 스쿼트, 숄더 프레스 등 주요 운동 실시간 자세 분석 및 횟수/세트 자동 카운팅
  - 관절 신뢰도 필터링 및 각도 기반 상태 머신(`up` / `down`)을 통한 오작동 방지
  - Pygame 기반 실시간 음성 피드백(카운트, 세트 완료 안내)

## 🏗️ 시스템 아키텍처 (문제 해결 과정)
- **기존 한계**: 라즈베리파이 3B+ 단독으로 MediaPipe 및 AI 추론 구동 시 **1~2 FPS**의 심각한 지연과 키포인트 불안정 현상 발생
- **해결 방안 (Client-Server 분리)**:
  1. **Raspberry Pi 3B+ (Client)**: 카메라 모듈 프레임 캡처 및 TCP 소켓을 통한 실시간 저지연 영상 스트리밍
  2. **Desktop PC (Server)**: 고성능 GPU 기반 **YOLO11 Pose** 추론(17개 관절 키포인트 추출) 및 로직 처리로 **30 FPS 이상** 확보

## 🛠️ 기술 스택
- **Hardware**: Raspberry Pi 3B+, Pi Camera Module, Desktop PC (GPU)
- **Language & Library**: Python, OpenCV, Ultralytics (YOLO11 Pose), NumPy, Pygame, Socket

## 🚀 실행 방법

### 1. 환경 설정
```bash
pip install -r requirements.txt
```

### 2. 서버 실행 (Desktop PC)
```bash
python pc_server.py
```

### 3. 클라이언트 실행 (Raspberry Pi)
`pi_client.py` 내의 `SERVER_IP`를 PC의 로컬 IP로 수정한 후 실행합니다.
```bash
python pi_client.py
```
