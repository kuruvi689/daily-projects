import json
import sys
import argparse
from pathlib import Path
from typing import List, Dict, Any

# Simple rule‑based second‑order effect engine
# Each rule maps an action keyword to potential effects with an estimated impact score.
RULES = {
    "price_drop": [
        {"effect": "increase_market_share", "impact": 3},
        {"effect": "reduce_margin", "impact": -2},
        {"effect": "trigger_price_war", "impact": -1},
    ],
    "new_feature": [
        {"effect": "boost_customer_retention", "impact": 2},
        {"effect": "increase_support_costs", "impact": -1},
    ],
    "marketing_campaign": [
        {"effect": "spike_leads", "impact": 4},
        {"effect": "short_term_revenue_drop", "impact": -1},
    ],
    "staff_hire": [
        {"effect": "increase_capacity", "impact": 3},
        {"effect": "raise_fixed_costs", "impact": -2},
    ],
    "automation": [
        {"effect": "reduce_operational_cost", "impact": 4},
        {"effect": "initial_implementation_cost", "impact": -2},
    ],
}

def load_actions(file_path: Path) -> List[Dict[str, Any]]:
    """Load a JSON file containing a list of actions.

    Expected format:
    [
        {"action": "price_drop", "description": "10% discount on SKU123"},
        {"action": "new_feature", "description": "Add chat widget"}
    ]
    """
    try:
        data = json.loads(file_path.read_text())
        if not isinstance(data, list):
            raise ValueError("Root JSON element must be a list")
        return data
    except Exception as e:
        sys.exit(f"Error loading actions from {file_path}: {e}")

def evaluate_action(action: str) -> List[Dict[str, Any]]:
    """Return the list of effects for a given action keyword.
    If the action is unknown, return an empty list.
    """
    return RULES.get(action.lower(), [])

def aggregate_effects(effects: List[Dict[str, Any]]) -> Dict[str, int]:
    """Combine multiple effect dictionaries, summing their impact scores."""
    agg: Dict[str, int] = {}
    for eff in effects:
        name = eff["effect"]
        impact = eff["impact"]
        agg[name] = agg.get(name, 0) + impact
    return agg

def format_report(action_results: List[Dict[str, Any]]) -> str:
    lines = []
    total_impact = 0
    lines.append("# Leverage Mapping Report")
    lines.append("")
    for ar in action_results:
        act = ar["action"]
        desc = ar.get("description", "")
        lines.append(f"## Action: {act}")
        if desc:
            lines.append(f"*Description*: {desc}")
        if not ar["effects"]:
            lines.append("*No known secondary effects.*")
        else:
            lines.append("*Potential effects*")
            for e in ar["effects"]:
                sign = "+" if e["impact"] > 0 else ""
                lines.append(f"- {e['effect']}: {sign}{e['impact']}")
                total_impact += e["impact"]
        lines.append("")
    # Summary
    lines.append("## Summary")
    lines.append(f"Overall net impact score: {total_impact}")
    if total_impact > 0:
        lines.append("*Positive strategic leverage* 🚀")
    elif total_impact < 0:
        lines.append("*Negative strategic risk* ⚠️")
    else:
        lines.append("*Neutral impact* ⚖️")
    return "\n".join(lines)

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Map business actions to second‑order strategic effects"
    )
    parser.add_argument(
        "actions_file",
        type=Path,
        help="Path to JSON file containing actions list",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("leverage_report.md"),
        help="File to write the markdown report",
    )
    args = parser.parse_args()

    actions = load_actions(args.actions_file)
    action_results = []
    for act in actions:
        action_name = act.get("action")
        if not action_name:
            continue
        effects = evaluate_action(action_name)
        action_results.append({
            "action": action_name,
            "description": act.get("description", ""),
            "effects": effects,
        })

    report_md = format_report(action_results)
    args.output.write_text(report_md, encoding="utf-8")
    print(f"Report written to {args.output}")

if __name__ == "__main__":
    main()
