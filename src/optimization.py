import math


def recommend_fleet(
    predicted_demand,
    safety_buffer=0.08,
    available_fleet=None,
):
    """
    Convert predicted demand into an operational fleet recommendation.

    Parameters
    ----------
    predicted_demand : float
        Forecasted bike demand.

    safety_buffer : float
        Extra fleet capacity maintained above predicted demand.

    available_fleet : int or None
        Number of bikes currently available.

    Returns
    -------
    dict
        Operational recommendation.
    """

    if predicted_demand < 0:
        raise ValueError(
            "predicted_demand must be non-negative"
        )

    if safety_buffer < 0:
        raise ValueError(
            "safety_buffer must be non-negative"
        )

    recommended_fleet = math.ceil(
        predicted_demand * (1 + safety_buffer)
    )

    buffer_bikes = (
        recommended_fleet - math.ceil(predicted_demand)
    )

    # Demand risk based on forecast magnitude
    if predicted_demand >= 400:
        demand_risk = "HIGH"
    elif predicted_demand >= 150:
        demand_risk = "MEDIUM"
    else:
        demand_risk = "LOW"

    result = {
        "predicted_demand": round(
            predicted_demand
        ),
        "recommended_fleet": recommended_fleet,
        "buffer_bikes": buffer_bikes,
        "safety_buffer_percent": round(
            safety_buffer * 100,
            1,
        ),
        "demand_risk": demand_risk,
    }

    # Compare recommendation against available fleet
    if available_fleet is not None:

        if available_fleet < 0:
            raise ValueError(
                "available_fleet must be non-negative"
            )

        difference = (
            available_fleet
            - recommended_fleet
        )

        result["available_fleet"] = available_fleet

        if difference < 0:
            result["fleet_gap"] = abs(difference)
            result["fleet_status"] = "SHORTAGE"
        elif difference > 0:
            result["fleet_gap"] = difference
            result["fleet_status"] = "SURPLUS"
        else:
            result["fleet_gap"] = 0
            result["fleet_status"] = "BALANCED"

    return result


if __name__ == "__main__":

    examples = [58, 59, 53, 50, 21, 5]

    print("\nBikeFlow AI — Fleet Recommendations")
    print("------------------------------------")

    for demand in examples:

        result = recommend_fleet(
            predicted_demand=demand,
            safety_buffer=0.08,
            available_fleet=70,
        )

        print(
            f"Demand: {result['predicted_demand']:>3} | "
            f"Recommended: {result['recommended_fleet']:>3} | "
            f"Buffer: {result['buffer_bikes']:>2} | "
            f"Risk: {result['demand_risk']:<6} | "
            f"Status: {result['fleet_status']}"
        )