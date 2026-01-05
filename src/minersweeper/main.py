#!/usr/bin/env python
import sys
import warnings
import os
from datetime import datetime
from dotenv import load_dotenv

from minersweeper.crew import Minersweeper

# Load environment variables
load_dotenv()

warnings.filterwarnings("ignore", category=SyntaxWarning, module="pysbd")

# This main file is intended to be a way for you to run your
# crew locally, so refrain from adding unnecessary logic into this file.
# Replace with inputs you want to test with, it will automatically
# interpolate any tasks and agents information

def run():
    """
    Run the Minesweeper development crew.
    """
    inputs = {
        'game_type': 'Minesweeper',
        'features': 'Classic Minesweeper with modern UI, multiple difficulty levels, timer, and score tracking',
        'target_audience': 'Casual gamers and puzzle enthusiasts',
        'platform': 'Web-based application with potential for mobile adaptation'
    }

    try:
        Minersweeper().crew().kickoff(inputs=inputs)
    except Exception as e:
        raise Exception(f"An error occurred while running the crew: {e}")


def run_iterative():
    """
    Run the Minesweeper development crew with iterative bug fixing.
    This runs the crew multiple times to implement, test, and fix bugs in a loop.
    """
    inputs = {
        'game_type': 'Minesweeper',
        'features': 'Classic Minesweeper with modern UI, multiple difficulty levels, timer, and score tracking',
        'target_audience': 'Casual gamers and puzzle enthusiasts',
        'platform': 'Web-based application with potential for mobile adaptation'
    }

    try:
        # For now, run the crew once which will execute all tasks sequentially
        # In a more advanced setup, we could implement true iteration
        crew = Minersweeper().crew()
        result = crew.kickoff(inputs=inputs)

        print("Crew execution completed. The process included development, testing, and bug fixing tasks.")
        return result
    except Exception as e:
        raise Exception(f"An error occurred while running the iterative crew: {e}")


def train():
    """
    Train the crew for a given number of iterations.
    """
    inputs = {
        "game_type": "Minesweeper",
        "features": "Classic Minesweeper with modern UI, multiple difficulty levels, timer, and score tracking",
        "target_audience": "Casual gamers and puzzle enthusiasts",
        "platform": "Web-based application with potential for mobile adaptation"
    }
    try:
        Minersweeper().crew().train(n_iterations=int(sys.argv[1]), filename=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while training the crew: {e}")

def replay():
    """
    Replay the crew execution from a specific task.
    """
    try:
        Minersweeper().crew().replay(task_id=sys.argv[1])

    except Exception as e:
        raise Exception(f"An error occurred while replaying the crew: {e}")

def test():
    """
    Test the crew execution and returns the results.
    """
    inputs = {
        "game_type": "Minesweeper",
        "features": "Classic Minesweeper with modern UI, multiple difficulty levels, timer, and score tracking",
        "target_audience": "Casual gamers and puzzle enthusiasts",
        "platform": "Web-based application with potential for mobile adaptation"
    }

    try:
        Minersweeper().crew().test(n_iterations=int(sys.argv[1]), eval_llm=sys.argv[2], inputs=inputs)

    except Exception as e:
        raise Exception(f"An error occurred while testing the crew: {e}")

def run_with_trigger():
    """
    Run the crew with trigger payload.
    """
    import json

    if len(sys.argv) < 2:
        raise Exception("No trigger payload provided. Please provide JSON payload as argument.")

    try:
        trigger_payload = json.loads(sys.argv[1])
    except json.JSONDecodeError:
        raise Exception("Invalid JSON payload provided as argument")

    inputs = {
        "crewai_trigger_payload": trigger_payload,
        "game_type": "Minesweeper",
        "features": "Classic Minesweeper with modern UI, multiple difficulty levels, timer, and score tracking",
        "target_audience": "Casual gamers and puzzle enthusiasts",
        "platform": "Web-based application with potential for mobile adaptation"
    }

    try:
        result = Minersweeper().crew().kickoff(inputs=inputs)
        return result
    except Exception as e:
        raise Exception(f"An error occurred while running the crew with trigger: {e}")
