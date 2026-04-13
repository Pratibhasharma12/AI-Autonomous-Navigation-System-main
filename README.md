# AI-Based Autonomous Navigation System

A beginner-friendly, industry-style autonomous navigation project built in Python using a virtual 2D warehouse simulation. The system performs perception from rendered frames, obstacle detection with OpenCV, A* path planning, dynamic obstacle avoidance, robot control, and result visualization without requiring real robot hardware.

## Why this project matters

Autonomous navigation systems help robots and self-driving platforms move safely from one place to another while understanding obstacles, deciding a route, and adapting to changes. Similar ideas are used in warehouse robots, delivery bots, mobile industrial robots, drones, and autonomous vehicle research.

This project is designed to be:

- beginner-friendly
- laptop-friendly
- executable without GPU
- clean enough for GitHub and resume proof
- easy to extend later to ROS, CARLA, YOLO, or SLAM

## Project workflow

1. The simulation builds a warehouse-like map with shelves and moving obstacles.
2. The renderer produces a camera-like top-view frame.
3. The perception module uses OpenCV color segmentation to detect the robot, goal, and obstacle cells.
4. The planner converts perception output into an occupancy grid and computes a safe route with A*.
5. The controller follows the path and requests replanning when the route is blocked.
6. The pipeline visualizes the run and stores screenshots, metrics, and summary artifacts.

## Tech stack

- Python
- NumPy
- OpenCV
- Pygame
- Matplotlib
- Pytest

## Architecture

```text
Simulation Map
    ->
Rendered Sensor Frame
    ->
Perception Module
    ->
Occupancy Grid
    ->
A* Path Planner
    ->
Waypoint Controller
    ->
Robot Motion Update
    ->
Visualization + Saved Outputs
```

## Folder structure

```text
AI-Autonomous-Navigation-System/
├── assets/
├── docs/
├── notebooks/
├── outputs/
├── src/
├── tests/
├── config.py
├── main.py
├── README.md
├── requirements.txt
└── .gitignore
```

## Installation

### Windows

```powershell
cd D:\tmp\AI-Autonomous-Navigation-System
python -m venv .venv
.venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

### Mac/Linux

```bash
cd /path/to/AI-Autonomous-Navigation-System
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## How to run

### Interactive simulation

```powershell
python main.py
```

### Headless run

```powershell
python main.py --headless
```

### Save a demo video

```powershell
python main.py --save-video
```

## Expected outputs

After a successful run, these files are created:

- `outputs/screenshots/final_run.png`
- `outputs/navigation_metrics.png`
- `outputs/run_summary.json`
- `outputs/videos/autonomous_navigation_demo.avi` if `--save-video` is used

## Future improvements

- YOLO-based object detection
- ROS2 integration
- CARLA or Webots migration
- lane detection from road images
- reinforcement learning policy control
- SLAM and localization
- multi-robot coordination

## Author

**Your Name**  
Student project for robotics, AI, and autonomous systems portfolio building.

See the full guide in [docs/project_guide.md](docs/project_guide.md).

