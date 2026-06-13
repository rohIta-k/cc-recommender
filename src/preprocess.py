"""
preprocess.py — Production Feature Engineering
=====================================================================
Handles card eligibility filtering, dynamic perk utilization logic, 
and safe feature normalization handling zero-variance conditions.
"""

from __future__ import annotations
import numpy as np
import pandas as pd

SPEND_CATEGORIES: list[str] = [
    "groceries", "fuel", "dining", "travel", "online", "utilities", "others"
]
RATE_COLS: list[str] = [f"reward_rate_{cat}" for cat in SPEND_CATEGORIES]
PERK_COLS: list[str] = [
    "lounge_value_monthly_inr",
    "movie_benefit_monthly_inr",
    "dining_benefit_monthly_inr",
    "golf_benefit_monthly_inr",
]

def filter_eligible_cards(
    cards_df: pd.DataFrame,
    annual_income: int | float,
    credit_score: int,
    employment_type: str,
    age: int,
    include_invite_only: bool = False,
) -> pd.DataFrame:
    df = cards_df.copy()
    df = df[df["status"] != "Discontinued"]
    if not include_invite_only:
        df = df[df["status"] != "Invite Only"]

    df = df[
        (df["min_income_required"] == 0) |
        (df["min_income_required"] <= annual_income)
    ]
    df = df[df["credit_score_min"] <= credit_score]

    if str(employment_type).strip().lower() == "self_employed":
        df = df[df["employment_type"] != "salaried"]

    df = df[df["min_age"] <= age]
    return df.reset_index(drop=True)

def build_card_feature_matrix(
    cards_df: pd.DataFrame,
) -> tuple[np.ndarray, list[str], pd.Index]:
    df = cards_df.copy()
    eff_rates = pd.DataFrame(index=df.index)
    for cat, rate_col in zip(SPEND_CATEGORIES, RATE_COLS):
        eff_rates[f"eff_{cat}"] = (df[rate_col] / 100) * df["reward_redemption_value"]

    annual_perks = df[PERK_COLS].sum(axis=1) * 12
    net_perk = (annual_perks - df["annual_fee"]).clip(lower=0).rename("net_perk_annual")

    forex_inv = df["forex_markup"].max() - df["forex_markup"]         
    annual_fee_inv = df["annual_fee"].max() - df["annual_fee"]           
    fuel_annual = df["fuel_waiver_monthly_cap_inr"] * 12                 

    cost_df = pd.DataFrame({
        "forex_markup_inv": forex_inv.values,
        "fuel_waiver_annual": fuel_annual.values,
        "annual_fee_inv": annual_fee_inv.values,
    }, index=df.index)

    raw = pd.concat([eff_rates, net_perk.to_frame(), cost_df], axis=1)
    feature_names: list[str] = raw.columns.tolist()

    group_a_cols = [c for c in feature_names if c.startswith("eff_")]
    group_b_cols = ["net_perk_annual"]
    group_c_cols = ["forex_markup_inv", "fuel_waiver_annual", "annual_fee_inv"]

    # Mathematical Correction: Robust customized scaling logic bypassing zero-variance columns
    def safe_scale_matrix(df_slice: pd.DataFrame) -> np.ndarray:
        if df_slice.empty:
            return np.zeros((0, df_slice.shape[1]))
        val_min = df_slice.min(axis=0)
        val_max = df_slice.max(axis=0)
        denom = val_max - val_min
        
        # Intercept columns where min == max to prevent zero-division warnings
        denom_safe = np.where(denom == 0, 1.0, denom)
        scaled = (df_slice - val_min) / denom_safe
        
        # Explicitly clear zero variance features to a flat baseline
        scaled.loc[:, denom == 0] = 0.0
        return scaled.values

    scaled_a = safe_scale_matrix(raw[group_a_cols])
    scaled_b = safe_scale_matrix(raw[group_b_cols])
    scaled_c = safe_scale_matrix(raw[group_c_cols])

    matrix = np.clip(np.hstack([scaled_a, scaled_b, scaled_c]), 0.0, 1.0)
    return matrix, feature_names, df["card_name"].values

def build_user_vector(spend_dict: dict[str, float]) -> np.ndarray:
    raw = np.array([float(spend_dict.get(cat, 0.0)) for cat in SPEND_CATEGORIES])
    total = raw.sum()
    pct_vec = raw / total if total > 0 else np.zeros_like(raw)
    return np.concatenate([pct_vec, np.full(4, 0.5)]) 

def compute_effective_reward(
    spend_dict: dict[str, float],
    card_row: pd.Series,
    amortise_years: int = 3,
    user_profile: dict | None = None,
) -> dict[str, float]:
    if user_profile is None:
        user_profile = {}

    monthly_spend_total = sum(spend_dict.values())
    travel_spend = float(spend_dict.get("travel", 0.0))
    dining_spend = float(spend_dict.get("dining", 0.0))
    pct_dining = (dining_spend / monthly_spend_total) if monthly_spend_total > 0 else 0.0

    user_age = user_profile.get("age", 30)
    city_tier = str(user_profile.get("city_tier", "1")).strip()
    annual_income = float(user_profile.get("annual_income", 500000))
    archetype = str(user_profile.get("archetype", "generic")).strip().lower()

    # Perks utilization algorithms
    if travel_spend >= 3000:
        lounge_util = 1.0
    elif travel_spend <= 500:
        lounge_util = 0.1
    else:
        lounge_util = 0.1 + (travel_spend - 500) * (0.9 / 2500)

    if pct_dining >= 0.30:
        dining_util = 1.0
    elif dining_spend < 1500:
        dining_util = 0.2
    else:
        dining_util = 0.6

    movie_util = 1.0
    if user_age > 45:
        movie_util -= 0.4
    if city_tier in ["2", "3"]:
        movie_util -= 0.3
    movie_util = max(0.1, movie_util)

    is_hni = annual_income >= 1500000
    is_golf_lifestyle = any(x in archetype for x in ["hni", "frequent flyer", "jetsetter", "executive"])
    golf_util = 1.0 if (is_hni and is_golf_lifestyle) else (0.3 if (is_hni or is_golf_lifestyle) else 0.0)

    utilization_map = {
        "lounge_value_monthly_inr": lounge_util,
        "movie_benefit_monthly_inr": movie_util,
        "dining_benefit_monthly_inr": dining_util,
        "golf_benefit_monthly_inr": golf_util
    }

    perk_income = 0.0
    for col in PERK_COLS:
        perk_income += (float(card_row.get(col, 0.0)) * utilization_map.get(col, 1.0)) * 12

    rdv = float(card_row["reward_redemption_value"])
    reward_income = 0.0
    cat_rewards: dict[str, float] = {}

    for cat, rate_col in zip(SPEND_CATEGORIES, RATE_COLS):
        monthly_spend_cat = float(spend_dict.get(cat, 0.0))
        annual_cat_reward = monthly_spend_cat * 12 * (float(card_row[rate_col]) / 100) * rdv
        reward_income += annual_cat_reward
        cat_rewards[cat] = annual_cat_reward

    top_categories = sorted(cat_rewards, key=cat_rewards.get, reverse=True)[:2]
    top_categories = [c for c in top_categories if cat_rewards[c] > 0]

    monthly_fuel = float(spend_dict.get("fuel", 0.0))
    fuel_saving = min(float(card_row["fuel_waiver_monthly_cap_inr"]) * 12, monthly_fuel * 12 * 0.01)
    welcome_credit = float(card_row["welcome_bonus_inr"]) / amortise_years
    annual_fee = float(card_row["annual_fee"])
    
    net_benefit = reward_income + perk_income + fuel_saving + welcome_credit - annual_fee

    return {
        "net_benefit_inr": round(net_benefit, 2),
        "reward_income_inr": round(reward_income, 2),
        "perk_income_inr": round(perk_income, 2),
        "top_categories": top_categories,
    }