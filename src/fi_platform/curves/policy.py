"""Declared research acceptance gates, never a live-pricing approval."""
from math import isfinite

POLICY = {"version": "research-v1", "max_in_sample_error_bps": 15.0,
          "max_held_out_error_bps": 25.0, "max_adjacent_forward_change_bps": 25.0,
          "max_zero_change_for_1bp_quote_bump_bps": 10.0,
          "max_zero_change_solver_settings_bps": 1.0,
          "preference_order": ["ns", "nss", "linear", "cubic"]}


def assess(details, held_out_error_bps, sensitivity=None):
    reasons = []
    if not isfinite(held_out_error_bps):
        reasons.append("invalid_held_out_result")
    if not details.get("all_sampled_discounts_positive"):
        reasons.append("invalid_discount_factors")
    if details["max_abs_error_bps"] > POLICY["max_in_sample_error_bps"]:
        reasons.append("in_sample_error_above_limit")
    if abs(held_out_error_bps) > POLICY["max_held_out_error_bps"]:
        reasons.append("held_out_error_above_limit")
    if details.get("parameter_at_bound"):
        reasons.append("parameter_bound")
    if details.get("weak_identification_warning"):
        reasons.append("weak_parameter_identification")
    if details["minimum_sampled_forward_cc"] < -1e-10:
        reasons.append("negative_forward_needs_contextual_review")
    if details["maximum_adjacent_forward_change_bps"] > POLICY["max_adjacent_forward_change_bps"]:
        reasons.append("forward_roughness")
    if sensitivity is not None:
        if sensitivity["quote_zero_change_bps"] > POLICY["max_zero_change_for_1bp_quote_bump_bps"]:
            reasons.append("quote_sensitivity_above_limit")
        if sensitivity["settings_zero_change_bps"] > POLICY["max_zero_change_solver_settings_bps"]:
            reasons.append("solver_settings_sensitivity")
    return {"status": "review_required" if reasons else "research_eligible",
            "reasons": reasons, "stability_tested_on_this_date": sensitivity is not None,
            "live_pricing_approved": False}


def select_method(decisions):
    return next((m for m in POLICY["preference_order"] if decisions[m]["status"] == "research_eligible"), None)
