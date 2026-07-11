def calculate_appliance_costs(appliance_type: str, wear_pct: float) -> dict:
    """
    Returns cost analysis for a given appliance based on its wear level:
    - service_cost_now: Cost of routine maintenance service.
    - failure_repair_cost: Cost of replacing the major component if it fails.
    - money_saved: Financial savings achieved by servicing now rather than waiting for failure.
    """
    # Pricing configs from specifications
    pricing_map = {
        "RO": {
            "service_cost": 800.0,
            "failure_cost": 8000.0
        },
        "Geyser": {
            "service_cost": 600.0,
            "failure_cost": 4500.0
        },
        "AC": {
            "service_cost": 400.0,
            "failure_cost": 6000.0
        }
    }
    
    config = pricing_map.get(appliance_type, {"service_cost": 500.0, "failure_cost": 5000.0})
    service_cost = config["service_cost"]
    failure_cost = config["failure_cost"]
    
    # Savings are realized if there is a warning/critical level of wear (wear >= 40%)
    if wear_pct >= 40.0:
        money_saved = max(0.0, failure_cost - service_cost)
    else:
        money_saved = 0.0
        
    return {
        "service_cost_now": service_cost,
        "failure_repair_cost": failure_cost,
        "money_saved_by_acting_now": money_saved
    }
