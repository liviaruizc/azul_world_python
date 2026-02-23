# Azul World - Python

A Python/Pygame project for controlling Azul through different board exercises.

## Requirements

- Python 3.10+ (3.11 recommended)
- `pip`

## Clone and Run

1. Clone the repository:

   ```bash
   git clone <your-repo-url>
   cd "Azul World - Python"
   ```

2. Create and activate a virtual environment:

   **Windows (PowerShell):**

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   **macOS/Linux:**

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install pygame
   ```

4. Run the project:

   ```bash
   python main.py
   ```

## Project Structure

- `main.py` — example script that drives Azul actions
- `Azul.py` — main Azul API (`move_forward`, `turn_left`, cap methods, etc.)
- `AzulBoard.py`, `AzulWindow.py` — board and rendering logic
- `Images/` — image assets used by the app

## Notes

- Keep the `Images/` folder in the repository; the app needs those assets.
- Do not commit local folders like `.venv/` or `__pycache__/`.
