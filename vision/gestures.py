"""Regras de gesto: quais dedos estão estendidos e qual comando mandar ao Arduino.

Separado da câmera para poder ser testado sem hardware.
Os pontos seguem o modelo de 21 marcos da mão do MediaPipe:
    indicador: ponta 8, articulação 6
    anelar:    ponta 16, articulação 14
"""
from __future__ import annotations

INDEX_TIP, INDEX_PIP = 8, 6
RING_TIP, RING_PIP = 16, 14


def finger_up(landmarks, tip: int, pip: int, margin: float = 0.02) -> bool:
    """Dedo estendido = ponta acima da articulação (y cresce para baixo na imagem)."""
    return landmarks[tip][1] < landmarks[pip][1] - margin


def command_for(landmarks) -> str:
    """'G' indicador, 'Y' anelar, 'A' os dois, 'O' nenhum."""
    if landmarks is None:
        return "O"
    index = finger_up(landmarks, INDEX_TIP, INDEX_PIP)
    ring = finger_up(landmarks, RING_TIP, RING_PIP)
    if index and ring:
        return "A"
    if index:
        return "G"
    if ring:
        return "Y"
    return "O"


class Debouncer:
    """Só troca de comando depois de N quadros seguidos iguais (evita piscar à toa)."""

    def __init__(self, frames: int = 3):
        self.frames = frames
        self.current = "O"
        self._candidate = "O"
        self._count = 0

    def update(self, cmd: str) -> str:
        if cmd == self.current:
            self._count = 0
        elif cmd == self._candidate:
            self._count += 1
            if self._count >= self.frames:
                self.current, self._count = cmd, 0
        else:
            self._candidate, self._count = cmd, 1
        return self.current
