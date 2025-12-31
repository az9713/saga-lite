# saga/cli.py
import argparse
from pathlib import Path
from datetime import datetime
import yaml
from dotenv import load_dotenv

from saga.config import load_config
from saga.orchestrator import SAGAOrchestrator

def main():
    load_dotenv()

    parser = argparse.ArgumentParser(description="SAGA-Lite: Goal-evolving optimization")
    parser.add_argument("command", choices=["run"], help="Command to execute")
    parser.add_argument("config", type=Path, help="Path to config.yaml")
    parser.add_argument("--task", type=Path, help="Path to task.yaml")
    parser.add_argument("--run-dir", type=Path, help="Output directory for this run")

    args = parser.parse_args()

    if args.command == "run":
        run_saga(args)

def run_saga(args):
    # Load config
    config = load_config(args.config)

    # Load task
    task_path = args.task or args.config.parent / "task.yaml"
    with open(task_path) as f:
        task = yaml.safe_load(f)

    # Create run directory
    run_dir = args.run_dir or Path(f"runs/run_{datetime.now().strftime('%Y%m%d_%H%M%S')}")

    # Human callback for interactive modes
    def human_callback(stage: str, data: dict) -> dict:
        if config.mode == "autopilot":
            return data

        print(f"\n{'='*50}")
        print(f"HUMAN REVIEW REQUIRED: {stage.upper()}")
        print(f"{'='*50}")

        import json
        print(json.dumps(data, indent=2))

        response = input("\nApprove? (y/n/edit): ").strip().lower()
        if response == "y":
            return data
        elif response == "edit":
            print("Edit the JSON (paste and press Ctrl+D):")
            import sys
            edited = sys.stdin.read()
            return json.loads(edited)
        else:
            print("Rejected - using original")
            return data

    # Run SAGA
    orchestrator = SAGAOrchestrator(
        config=config,
        goal=task["goal"],
        initial_solution=task["initial_solution"],
        test_cases=task.get("test_cases", []),
        run_dir=run_dir,
        human_callback=human_callback
    )

    result = orchestrator.run()

    print(f"\n{'='*50}")
    print("SAGA COMPLETE")
    print(f"{'='*50}")
    print(f"Best solution:\n{result['best_solution']}")
    print(f"\nScore: {result['best_score']:.3f}")
    print(f"Run directory: {run_dir}")

if __name__ == "__main__":
    main()
