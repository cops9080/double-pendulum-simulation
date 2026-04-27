# Double Pendulum Simulation

A realistic double pendulum simulation built with Python and Pygame. It uses Runge-Kutta (RK4) integration for stable physics and supports real-time interaction.

## Features
- **Realistic Physics**: Uses Lagrangian mechanics and RK4 integration.
- **Interactive**: Drag the pendulum bobs with your mouse to change the initial state.
- **Real-time Sync**: The simulation speed is synced with real time.
- **Visual Trail**: Displays the path of the second pendulum bob.

## Requirements
- Python 3.x
- Pygame
- NumPy

## Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/cops9080/double-pendulum-simulation.git
   cd double-pendulum-simulation
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage
Run the simulation:
```bash
python double_pendulum.py
```

- **Left Click & Drag**: Move the pendulum bobs.
- **Release**: Start/Resume the simulation.

## License
MIT License
