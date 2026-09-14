"""
Snake 3D - Cyberpunk Spatial Voxel Edition
Engineered for JARVIS 2.0 using Pygame & Pure 3D Perspective Math
Features:
- True 3D movement in volumetric grid (X, Y, Z)
- Dynamic 3D Camera Rotation (orbit around the cage)
- Depth-sorted 3D voxel rendering with lighting shading
- Translucent bounding cage and glowing food orb
- Real-time HUD: 3D coordinates, score, length
"""

import sys
import math
import random
import pygame

# Initialize Pygame
pygame.init()
pygame.display.set_caption("🐍 JARVIS 3D Voxel Snake")

# Constants
WIDTH, HEIGHT = 900, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.DOUBLEBUF)
clock = pygame.time.Clock()

# Color Palette (Futuristic Dark Cyberpunk)
COLOR_BG = (10, 14, 20)
COLOR_GRID = (30, 45, 60)
COLOR_CAGE = (0, 200, 255)
COLOR_SNAKE_HEAD = (0, 255, 200)
COLOR_SNAKE_BODY = (0, 180, 140)
COLOR_FOOD = (255, 50, 80)
COLOR_TEXT = (220, 230, 245)
COLOR_ACCENT = (255, 200, 50)

# Fonts
try:
    font_hud = pygame.font.SysFont("consolas", 18, bold=True)
    font_title = pygame.font.SysFont("consolas", 32, bold=True)
except Exception:
    font_hud = pygame.font.Font(None, 24)
    font_title = pygame.font.Font(None, 40)

# Grid Settings
GRID_HALF = 8  # Grid extends from -8 to +8 in X, Y, Z
VOXEL_SIZE = 1.0

# 3D Directions
DIRS = {
    "RIGHT":   (1, 0, 0),
    "LEFT":    (-1, 0, 0),
    "UP":      (0, 1, 0),
    "DOWN":    (0, -1, 0),
    "FORWARD": (0, 0, 1),
    "BACK":    (0, 0, -1),
}


class Camera:
    def __init__(self):
        self.yaw = math.radians(35)
        self.pitch = math.radians(25)
        self.distance = 36.0
        self.fov = 650.0

    def rotate(self, dyaw, dpitch):
        self.yaw += dyaw
        self.pitch = max(-math.pi / 2.2, min(math.pi / 2.2, self.pitch + dpitch))

    def project(self, x, y, z):
        """Projects 3D world coordinate to 2D screen coordinate with depth."""
        # 1. Rotate around Y (yaw)
        cos_y, sin_y = math.cos(self.yaw), math.sin(self.yaw)
        x1 = x * cos_y - z * sin_y
        z1 = x * sin_y + z * cos_y

        # 2. Rotate around X (pitch)
        cos_p, sin_p = math.cos(self.pitch), math.sin(self.pitch)
        y2 = y * cos_p - z1 * sin_p
        z2 = y * sin_p + z1 * cos_p

        # 3. Camera distance translation
        depth = z2 + self.distance
        if depth <= 1.0:
            depth = 1.0

        factor = self.fov / depth
        sx = WIDTH / 2 + x1 * factor
        sy = HEIGHT / 2 - y2 * factor
        return sx, sy, depth


camera = Camera()


def draw_wireframe_cage():
    """Renders the 3D bounding boundary cage."""
    g = GRID_HALF
    corners = [
        (-g, -g, -g), (g, -g, -g), (g, g, -g), (-g, g, -g),
        (-g, -g,  g), (g, -g,  g), (g, g,  g), (-g, g,  g)
    ]
    edges = [
        (0, 1), (1, 2), (2, 3), (3, 0),  # back face
        (4, 5), (5, 6), (6, 7), (7, 4),  # front face
        (0, 4), (1, 5), (2, 6), (3, 7)   # connecting edges
    ]
    proj = [camera.project(x, y, z) for x, y, z in corners]
    for i, j in edges:
        p1, p2 = proj[i], proj[j]
        pygame.draw.line(screen, COLOR_GRID, (p1[0], p1[1]), (p2[0], p2[1]), 1)


def get_cube_faces(x, y, z, size, base_color):
    """Generates 6 shaded 2D quad polygons for a 3D cube with depth."""
    s = size / 2.0
    v = [
        (x - s, y - s, z - s), (x + s, y - s, z - s),
        (x + s, y + s, z - s), (x - s, y + s, z - s),
        (x - s, y - s, z + s), (x + s, y - s, z + s),
        (x + s, y + s, z + s), (x - s, y + s, z + s)
    ]
    # Faces: indices, normal shading factor
    faces_def = [
        ([4, 5, 6, 7], 1.0),   # Front (+Z)
        ([1, 0, 3, 2], 0.65),  # Back (-Z)
        ([3, 2, 6, 7], 0.9),   # Top (+Y)
        ([0, 1, 5, 4], 0.5),   # Bottom (-Y)
        ([5, 1, 2, 6], 0.8),   # Right (+X)
        ([0, 4, 7, 3], 0.7),   # Left (-X)
    ]
    pv = [camera.project(px, py, pz) for px, py, pz in v]

    rendered_faces = []
    for indices, shade in faces_def:
        pts = [(pv[i][0], pv[i][1]) for i in indices]
        avg_depth = sum(pv[i][2] for i in indices) / 4.0
        r = min(255, int(base_color[0] * shade))
        g_c = min(255, int(base_color[1] * shade))
        b = min(255, int(base_color[2] * shade))
        rendered_faces.append((avg_depth, pts, (r, g_c, b)))
    return rendered_faces


class Snake3D:
    def __init__(self):
        self.reset()

    def reset(self):
        self.segments = [(0, 0, 0), (0, 0, -1), (0, 0, -2)]
        self.direction = DIRS["FORWARD"]
        self.next_direction = self.direction
        self.grow_pending = False
        self.dead = False
        self.score = 0

    def change_direction(self, new_dir):
        # Prevent exact 180-degree reversal
        rev = (-self.direction[0], -self.direction[1], -self.direction[2])
        if new_dir != rev:
            self.next_direction = new_dir

    def update(self):
        if self.dead:
            return
        self.direction = self.next_direction
        head = self.segments[0]
        new_head = (
            head[0] + self.direction[0],
            head[1] + self.direction[1],
            head[2] + self.direction[2]
        )

        # Collision with walls
        g = GRID_HALF
        if abs(new_head[0]) > g or abs(new_head[1]) > g or abs(new_head[2]) > g:
            self.dead = True
            return

        # Collision with self
        if new_head in self.segments:
            self.dead = True
            return

        self.segments.insert(0, new_head)
        if self.grow_pending:
            self.grow_pending = False
            self.score += 10
        else:
            self.segments.pop()


class Food3D:
    def __init__(self, snake):
        self.pos = (0, 0, 0)
        self.respawn(snake)

    def respawn(self, snake):
        g = GRID_HALF - 1
        while True:
            candidate = (
                random.randint(-g, g),
                random.randint(-g, g),
                random.randint(-g, g)
            )
            if candidate not in snake.segments:
                self.pos = candidate
                break


def main():
    snake = Snake3D()
    food = Food3D(snake)
    paused = False

    # Auto-stepping clock timer for snake movement (tick every 140ms)
    MOVE_EVENT = pygame.USEREVENT + 1
    pygame.time.set_timer(MOVE_EVENT, 140)

    mouse_dragging = False
    last_mouse_pos = (0, 0)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                    break
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_r and snake.dead:
                    snake.reset()
                    food.respawn(snake)

                # 3D Directional Controls
                # XY Plane
                elif event.key in (pygame.K_RIGHT, pygame.K_d):
                    snake.change_direction(DIRS["RIGHT"])
                elif event.key in (pygame.K_LEFT, pygame.K_a):
                    snake.change_direction(DIRS["LEFT"])
                elif event.key in (pygame.K_UP, pygame.K_w):
                    snake.change_direction(DIRS["UP"])
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    snake.change_direction(DIRS["DOWN"])
                # Z Depth Axis (PageUp/PageDown or Q/E)
                elif event.key in (pygame.K_e, pygame.K_PAGEUP):
                    snake.change_direction(DIRS["FORWARD"])
                elif event.key in (pygame.K_q, pygame.K_PAGEDOWN):
                    snake.change_direction(DIRS["BACK"])

            elif event.type == MOVE_EVENT:
                if not paused and not snake.dead:
                    snake.update()
                    # Check eating food
                    if snake.segments and snake.segments[0] == food.pos:
                        snake.grow_pending = True
                        food.respawn(snake)

            # Camera Orbiting via Mouse Drag
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    mouse_dragging = True
                    last_mouse_pos = event.pos
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    mouse_dragging = False
            elif event.type == pygame.MOUSEMOTION and mouse_dragging:
                dx = event.pos[0] - last_mouse_pos[0]
                dy = event.pos[1] - last_mouse_pos[1]
                camera.rotate(dx * 0.008, dy * 0.008)
                last_mouse_pos = event.pos

        # Rendering
        screen.fill(COLOR_BG)

        # 1. Draw 3D Cage
        draw_wireframe_cage()

        # 2. Collect 3D voxel faces (Food + Snake)
        all_faces = []

        # Food (Glowing Red/Pink Voxel)
        pulsate = 0.9 + 0.15 * math.sin(pygame.time.get_ticks() * 0.008)
        all_faces.extend(get_cube_faces(food.pos[0], food.pos[1], food.pos[2], VOXEL_SIZE * pulsate, COLOR_FOOD))

        # Snake Voxel Segments
        for idx, (sx, sy, sz) in enumerate(snake.segments):
            color = COLOR_SNAKE_HEAD if idx == 0 else COLOR_SNAKE_BODY
            all_faces.extend(get_cube_faces(sx, sy, sz, VOXEL_SIZE * 0.92, color))

        # 3. Depth Sort (Painter's Algorithm: Furthest Z rendered first)
        all_faces.sort(key=lambda f: f[0], reverse=True)

        # 4. Render Sorted Polygons
        for _, pts, color in all_faces:
            pygame.draw.polygon(screen, color, pts)
            pygame.draw.polygon(screen, (0, 0, 0), pts, 1)

        # 5. Render HUD Overlay
        head_pos = snake.segments[0] if snake.segments else (0, 0, 0)
        hud_lines = [
            f"⚡ SCORE: {snake.score}  |  LENGTH: {len(snake.segments)}",
            f"📍 HEAD: X={head_pos[0]:+02d}, Y={head_pos[1]:+02d}, Z={head_pos[2]:+02d}",
            "🎮 CONTROLS: [W/A/S/D] X/Y Axis | [Q/E] Z Depth | [Drag Mouse] 3D Orbit",
            "⏯️ [SPACE] Pause | [R] Restart"
        ]
        for i, text in enumerate(hud_lines):
            surf = font_hud.render(text, True, COLOR_TEXT)
            screen.blit(surf, (20, 20 + i * 24))

        # Game Over Banner
        if snake.dead:
            over_surf = font_title.render("💀 SIMULATION TERMINATED - PRESS [R] TO RESTART", True, COLOR_ACCENT)
            rect = over_surf.get_rect(center=(WIDTH / 2, HEIGHT / 2))
            # Background plate
            bg_rect = rect.inflate(30, 20)
            pygame.draw.rect(screen, (20, 25, 35), bg_rect, border_radius=8)
            pygame.draw.rect(screen, COLOR_ACCENT, bg_rect, 2, border_radius=8)
            screen.blit(over_surf, rect)

        elif paused:
            pause_surf = font_title.render("⏸️ SIMULATION PAUSED", True, COLOR_CAGE)
            rect = pause_surf.get_rect(center=(WIDTH / 2, HEIGHT / 2))
            screen.blit(pause_surf, rect)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
