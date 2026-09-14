# 🐍 3D Cyberpunk Voxel Snake Game

An autonomous 3D Spatial Voxel Snake game built using **Python** and **Pygame** with real-time mathematical perspective projection.

---

## 🌟 Key Features

- **True 3D Volumetric Movement**: Navigate the snake across three physical dimensions ($X, Y, Z$) inside a glowing wireframe boundary cage.
- **Dynamic 3D Camera Orbit**: Left-click and drag with your mouse to rotate and orbit the 3D camera at any angle in real-time.
- **Depth-Sorted Voxel Rendering**: Implements the Painter's Algorithm with directional lighting and depth shading for realistic 3D voxels.
- **Pulsating 3D Food**: Glowing animated voxel food targets with dynamic respawn logic.
- **Zero Heavy 3D Engine Dependencies**: Runs purely on standard Pygame at 60 FPS without complex OpenGL or driver setup issues.

---

## 🎮 Controls

| Key / Input | Action |
| :--- | :--- |
| **`W` / `Up Arrow`** | Move Up ($+Y$) |
| **`S` / `Down Arrow`** | Move Down ($-Y$) |
| **`A` / `Left Arrow`** | Move Left ($-X$) |
| **`D` / `Right Arrow`** | Move Right ($+X$) |
| **`E` / `Page Up`** | Move Forward / Deeper ($+Z$) |
| **`Q` / `Page Down`** | Move Backward ($-Z$) |
| **`Mouse Left-Click + Drag`** | Orbit 3D Camera around the cage |
| **`Spacebar`** | Pause / Resume game |
| **`R`** | Instant Restart after Game Over |
| **`Escape`** | Exit game |

---

## 🚀 Quick Start

### 1. Install Requirements
```bash
pip install pygame
```

### 2. Run the Game
```bash
python snake_3d.py
```

---

## 🛠️ Architecture & Tech Stack

- **Language**: Python 3.10+
- **Graphics Engine**: Pygame (2.6.1+)
- **Mathematical 3D Perspective**: Euler rotational transformation matrices:
  $$\begin{pmatrix} x' \\ y' \\ z' \end{pmatrix} = R_x(\text{pitch}) \cdot R_y(\text{yaw}) \cdot \begin{pmatrix} x \\ y \\ z \end{pmatrix}$$
- **Perspective Factor**:
  $$k = \frac{f}{z' + d}, \quad px = \frac{W}{2} + x' \cdot k, \quad py = \frac{H}{2} - y' \cdot k$$

---

## 👤 Author
Developed by **Aryan** with **JARVIS 2.0 Autonomous AI**.
