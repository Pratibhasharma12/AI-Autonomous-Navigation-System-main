"""Entry point for the AI-based autonomous navigation system."""

from __future__ import annotations

import argparse

from config import FPS, MAX_STEPS
from src.navigation.pipeline import AutonomousNavigationPipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run the virtual autonomous navigation simulation."
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run without opening the pygame window.",
    )
    parser.add_argument(
        "--save-video",
        action="store_true",
        help="Save an AVI recording of the run in outputs/videos.",
    )
    parser.add_argument(
        "--steps",
        type=int,
        default=MAX_STEPS,
        help="Maximum number of simulation steps.",
    )
    parser.add_argument(
        "--fps",
        type=int,
        default=FPS,
        help="Display frame rate for the simulation window.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    pipeline = AutonomousNavigationPipeline(
        enable_display=not args.headless,
        save_video=args.save_video,
        fps=args.fps,
    )
    summary = pipeline.run(max_steps=args.steps)

    print("\n=== Run Summary ===")
    for key, value in summary.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()

