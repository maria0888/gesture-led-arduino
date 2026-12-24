# Gesture LED: LEDs controlados por gestos da mão

![status](https://img.shields.io/badge/status-funcional-brightgreen)
![arduino](https://img.shields.io/badge/Arduino-C%2B%2B-00979D)
![python](https://img.shields.io/badge/Python-OpenCV%20%2B%20MediaPipe-blue)

Visão computacional e hardware conversando em tempo real: a webcam reconhece quais dedos estão estendidos e o Arduino acende os LEDs de acordo.

| Gesto | LEDs |
|---|---|
| Indicador estendido | verde pisca |
| Anelar estendido | amarelo pisca |
| Indicador e anelar | verde e amarelo piscam alternados |
| Nenhum dos dois, ou mão fora da câmera | tudo apagado |

## Como funciona

```
webcam ──► OpenCV ──► MediaPipe Hands (21 pontos da mão)
                              │
                     regra de gesto + filtro de tremida
                              │   1 byte: G / Y / A / O
                              ▼
                     serial USB (9600 baud)
                              │
                              ▼
                 Arduino ──► LED verde (pino 9) e LED amarelo (pino 10)
```

**Detecção do dedo.** O MediaPipe entrega 21 pontos da mão. Um dedo está estendido quando a ponta fica acima da articulação do meio (na imagem, o eixo y cresce para baixo): indicador = pontos 8 e 6, anelar = pontos 16 e 14.

**Filtro de tremida.** O comando só muda depois de 3 quadros seguidos iguais, para a luz não piscar à toa quando a detecção oscila.

**Falha segura.** O script reenvia o comando 5 vezes por segundo. Se o Arduino ficar 1,5 s sem receber nada (câmera travou, cabo saiu), ele apaga tudo sozinho.

**Protocolo mínimo.** Um único byte por comando. Qualquer outro byte é ignorado pelo Arduino.

## Montagem

| Componente | Ligação |
|---|---|
| LED verde | pino 9 → resistor 220 Ω → LED → GND |
| LED amarelo | pino 10 → resistor 220 Ω → LED → GND |
| Arduino Uno | USB no computador |

## Rodando

1. Abra `arduino/gesture_leds/gesture_leds.ino` na IDE do Arduino e envie para a placa.
2. No computador:

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
python vision/main.py --port COM3
```

Sem Arduino por perto, `python vision/main.py --dry-run` mostra o comando na tela.

## Testes

A regra de gesto fica separada da câmera, então dá para testar sem hardware:

```bash
pytest -q
```

## Estrutura

```
arduino/gesture_leds/gesture_leds.ino   firmware (C++)
vision/gestures.py                      regras de gesto e filtro de tremida
vision/main.py                          câmera, MediaPipe e serial
tests/                                  testes das regras
```

## Próximos passos

- [ ] Mais gestos (punho fechado, mão aberta) e um LED RGB
- [ ] Calibração automática da margem de detecção
- [ ] Versão sem fio com ESP32 e MQTT

## Licença

MIT
