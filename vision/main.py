"""Lê a câmera, detecta a mão com MediaPipe e envia o comando ao Arduino pela serial.

Uso:
    python vision/main.py --port COM3        (Windows)
    python vision/main.py --port /dev/ttyACM0 (Linux)
    python vision/main.py --dry-run          (sem Arduino, só mostra o comando)
"""
from __future__ import annotations

import argparse
import time

import cv2
import mediapipe as mp

from gestures import Debouncer, command_for

LABELS = {"G": "verde", "Y": "amarelo", "A": "alternando", "O": "apagado"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", help="porta serial do Arduino")
    ap.add_argument("--camera", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    serial_port = None
    if not args.dry_run:
        import serial
        serial_port = serial.Serial(args.port, 9600, timeout=0)
        time.sleep(2)                       # o Arduino reinicia ao abrir a serial

    hands = mp.solutions.hands.Hands(max_num_hands=1, min_detection_confidence=0.7, min_tracking_confidence=0.6)
    draw = mp.solutions.drawing_utils
    cap = cv2.VideoCapture(args.camera)
    debounce = Debouncer(frames=3)
    last_sent = 0.0
    try:
        while cap.isOpened():
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)
            result = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            landmarks = None
            if result.multi_hand_landmarks:
                hand = result.multi_hand_landmarks[0]
                draw.draw_landmarks(frame, hand, mp.solutions.hands.HAND_CONNECTIONS)
                landmarks = [(p.x, p.y) for p in hand.landmark]
            cmd = debounce.update(command_for(landmarks))
            now = time.time()
            if now - last_sent > 0.2:          # reenvia 5x por segundo (o Arduino apaga se parar de receber)
                if serial_port:
                    serial_port.write(cmd.encode())
                last_sent = now
            cv2.putText(frame, f"LED: {LABELS[cmd]}", (12, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
            cv2.imshow("Gesture LED (q para sair)", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
    finally:
        if serial_port:
            serial_port.write(b"O")
            serial_port.close()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
