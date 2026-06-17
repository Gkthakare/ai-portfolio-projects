"""Example entrypoint for the planning agent."""

from agent.runner import run

if __name__ == "__main__":
    demo = (
        "Plan a high-level 5-day Vietnam itinerary for a budget traveler. "
        "Use search for current visa or travel notes if needed, calculator for rough daily budget splits, "
        "and read_workspace_file on 'sample_notes.txt' for local hints. "
        "Assume starting currency context: 1 lakh INR ≈ rough USD equivalent—use calculator if you convert."
    )
    print(run(demo))
