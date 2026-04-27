import pygame
import sys
import numpy as np
from collections import deque
import time

# 설정
WIDTH, HEIGHT = 800, 800
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
RED = (255, 50, 50)
BLUE = (50, 50, 255)
GREEN = (50, 200, 50)

# 물리 상수 (MKS 단위계로 변환하여 계산)
G = 9.81      # m/s^2
PIXELS_PER_METER = 150 # 150픽셀을 1미터로 가정

L1_m = 1.0    # 1미터
L2_m = 1.0    # 1미터
M1 = 1.0      # 1kg
M2 = 1.0      # 1kg

# 화면 표시용 길이
L1 = L1_m * PIXELS_PER_METER
L2 = L2_m * PIXELS_PER_METER

class DoublePendulum:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Double Pendulum - Realistic Physics Speed")
        
        # 상태 변수: [theta1, theta2, omega1, omega2]
        self.state = np.array([np.pi / 2, np.pi / 2, 0.0, 0.0])
        
        self.trail = deque(maxlen=300)
        self.clock = pygame.time.Clock()
        self.origin = (WIDTH // 2, HEIGHT // 3)
        
        self.is_paused = False
        self.dragging_bob = None
        self.last_time = time.time()

    def get_bob_positions(self):
        t1, t2 = self.state[0], self.state[1]
        x1 = self.origin[0] + L1 * np.sin(t1)
        y1 = self.origin[1] + L1 * np.cos(t1)
        x2 = x1 + L2 * np.sin(t2)
        y2 = y1 + L2 * np.cos(t2)
        return (x1, y1), (x2, y2)

    def derivatives(self, state):
        t1, t2, w1, w2 = state
        
        # 실제 물리 공식 (L1_m, L2_m 사용)
        delta = t1 - t2
        
        den1 = (2 * M1 + M2 - M2 * np.cos(2 * t1 - 2 * t2)) * L1_m
        a1 = (-G * (2 * M1 + M2) * np.sin(t1) - M2 * G * np.sin(t1 - 2 * t2) - 
              2 * np.sin(delta) * M2 * (w2**2 * L2_m + w1**2 * L1_m * np.cos(delta))) / den1
        
        den2 = (2 * M1 + M2 - M2 * np.cos(2 * t1 - 2 * t2)) * L2_m
        a2 = (2 * np.sin(delta) * (w1**2 * L1_m * (M1 + M2) + G * (M1 + M2) * np.cos(t1) + 
              w2**2 * L2_m * M2 * np.cos(delta))) / den2
        
        return np.array([w1, w2, a1, a2])

    def update(self, dt):
        if self.is_paused: return
        
        # dt가 너무 크면 물리 엔진이 불안정해지므로 작은 단계로 나누어 계산 (Sub-stepping)
        sub_steps = 10
        sub_dt = dt / sub_steps
        
        for _ in range(sub_steps):
            k1 = self.derivatives(self.state)
            k2 = self.derivatives(self.state + k1 * sub_dt / 2)
            k3 = self.derivatives(self.state + k2 * sub_dt / 2)
            k4 = self.derivatives(self.state + k3 * sub_dt)
            self.state += (k1 + 2*k2 + 2*k3 + k4) * sub_dt / 6

    def draw(self):
        self.screen.fill(WHITE)
        p1, p2 = self.get_bob_positions()
        
        if not self.is_paused:
            self.trail.append(p2)
        
        if len(self.trail) > 2:
            pygame.draw.lines(self.screen, GRAY, False, list(self.trail), 2)
            
        pygame.draw.line(self.screen, BLACK, self.origin, p1, 3)
        pygame.draw.line(self.screen, BLACK, p1, p2, 3)
        
        color1 = GREEN if self.dragging_bob == 1 else BLUE
        color2 = GREEN if self.dragging_bob == 2 else RED
        pygame.draw.circle(self.screen, color1, (int(p1[0]), int(p1[1])), 12)
        pygame.draw.circle(self.screen, color2, (int(p2[0]), int(p2[1])), 14)

    def run(self):
        while True:
            # 실제 흐른 시간을 계산하여 물리 업데이트에 반영 (Real-time sync)
            current_time = time.time()
            dt = current_time - self.last_time
            self.last_time = current_time
            
            # FPS가 너무 낮아져서 dt가 커지는 현상 방지 (최대 0.05초)
            dt = min(dt, 0.05)
            
            mx, my = pygame.mouse.get_pos()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        p1, p2 = self.get_bob_positions()
                        if np.hypot(mx - p1[0], my - p1[1]) < 20:
                            self.dragging_bob = 1
                            self.is_paused = True
                        elif np.hypot(mx - p2[0], my - p2[1]) < 20:
                            self.dragging_bob = 2
                            self.is_paused = True
                        
                        if self.is_paused:
                            self.trail.clear()
                            self.state[2:] = 0

                elif event.type == pygame.MOUSEBUTTONUP:
                    if event.button == 1:
                        self.dragging_bob = None
                        self.is_paused = False

                elif event.type == pygame.MOUSEMOTION:
                    if self.dragging_bob:
                        if self.dragging_bob == 1:
                            self.state[0] = np.arctan2(mx - self.origin[0], my - self.origin[1])
                        else:
                            p1, _ = self.get_bob_positions()
                            self.state[1] = np.arctan2(mx - p1[0], my - p1[1])

            self.update(dt)
            self.draw()
            pygame.display.flip()
            self.clock.tick(120) # 부드러운 화면 표시를 위해 120 FPS 타겟

if __name__ == "__main__":
    DoublePendulum().run()
