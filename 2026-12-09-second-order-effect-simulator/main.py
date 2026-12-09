import argparse
import json
import sys
from collections import defaultdict
from datetime import datetime

# Simple taxonomy of effect types and their heuristic weights
EFFECT_WEIGHTS = {
    "revenue": 1.5,
    "cost": -1.2,
    "brand": 1.0,
    "risk": -2.0,
    "speed": 0.8,
    "compliance": -1.0,
}

def load_scenarios(path: str):
    """Load a JSON file describing primary actions and their projected effects.

    Expected format:
    {
        "scenario_name": "Launch discount",
        "actions": [
            {"effect": "revenue", "magnitude": 10, "description": "higher sales"},
            {"effect": "cost", "magnitude": 3, "description": "discount cost"}
        ]
    }
    """
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        sys.exit(f"Failed to load scenarios from {path}: {e}")

def compute_score(effects):
    """Aggregate weighted score for a list of effect dicts."""
    total = 0.0
    details = []
    for e in effects:
        weight = EFFECT_WEIGHTS.get(e["effect"].lower(), 0)
        contribution = weight * e.get("magnitude", 0)
        total += contribution
        details.append({
            "effect": e["effect"],
            "magnitude": e.get("magnitude", 0),
            "weight": weight,
            "contribution": contribution,
            "description": e.get("description", "")
        })
    return total, details

def simulate_primary(primary):
    """Score the primary scenario and return its details."""
    score, details = compute_score(primary.get("actions", []))
    return {
        "name": primary.get("scenario_name", "primary"),
        "score": score,
        "details": details,
    }

def simulate_second_order(primary, secondary_list):
    """For each secondary scenario, adjust its effects based on the primary's dominant effect.

    The heuristic: the dominant effect of the primary (largest absolute contribution) amplifies
    any matching effect in the secondary by 20% and dampens opposite effects by 20%.
    """
    # Find dominant effect type from primary details
    primary_details = compute_score(primary.get("actions", []))[1]
    if not primary_details:
        dominant = None
    else:
        dominant = max(primary_details, key=lambda d: abs(d["contribution"]))["effect"].lower()

    results = []
    for sec in secondary_list:
        adjusted_actions = []
        for act in sec.get("actions", []):
            act_type = act["effect"].lower()
            magnitude = act.get("magnitude", 0)
            if dominant:
                if act_type == dominant:
                    magnitude *= 1.2  # amplify
                elif act_type in opposite_effects(dominant):
                    magnitude *= 0.8  # dampen
            adjusted_actions.append({**act, "magnitude": magnitude})
        score, details = compute_score(adjusted_actions)
        results.append({
            "name": sec.get("scenario_name", "secondary"),
            "score": score,
            "details": details,
        })
    return results

def opposite_effects(effect):
    """Return a set of effect types considered opposite to the given effect.
    Simple mapping for demo purposes.
    """
    opposites = {
        "revenue": {"cost", "risk"},
        "cost": {"revenue", "brand"},
        "brand": {"risk"},
        "risk": {"revenue", "brand"},
        "speed": {"cost"},
        "compliance": {"speed"},
    }
    return opposites.get(effect, set())

def format_report(primary_res, second_res):
    lines = []
    lines.append(f"Primary Scenario: {primary_res['name']}")
    lines.append(f"Overall Score: {primary_res['score']:.2f}\n")
    lines.append("Detailed Effects:")
    for d in primary_res["details"]:
        lines.append(f"  - {d['effect'].title()}: {d['magnitude']} (weight {d['weight']}) => {d['contribution']:.2f}")
    lines.append("\nSecond‑Order Scenarios:")
    for sec in second_res:
        lines.append(f"  • {sec['name']}: Score {sec['score']:.2f}")
        for d in sec["details"]:
            lines.append(f"      - {d['effect'].title()}: {d['magnitude']:.2f} => {d['contribution']:.2f}")
    return "\n".join(lines)

def main():
    parser = argparse.ArgumentParser(description="Second‑Order Effect Simulator – evaluate primary actions and their ripple effects.")
    parser.add_argument("primary", help="Path to JSON file describing the primary scenario.")
    parser.add_argument("secondaries", nargs="+", help="One or more JSON files for secondary scenarios.")
    args = parser.parse_args()

    primary = load_scenarios(args.primary)
    secondaries = [load_scenarios(p) for p in args.secondaries]

    primary_res = simulate_primary(primary)
    second_res = simulate_second_order(primary, secondaries)

    report = format_report(primary_res, second_res)
    print(report)

if __name__ == "__main__":
    main()
