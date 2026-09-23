import sys
import os

# Make sure src/ is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

# Also set working directory to project root so config/ paths resolve
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Now run main
from src.main import run_agent
import asyncio

if __name__ == "__main__":
    asyncio.run(run_agent())