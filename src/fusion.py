"""
fusion.py — Hybrid Value Score Fusion
"""
from __future__ import annotations
import pandas as pd

def fuse_scores(content_df: pd.DataFrame, collab_scores: pd.DataFrame, alpha: float = 0.7) -> pd.DataFrame:
    if content_df.empty:
        return pd.DataFrame()

    fused_df = content_df.merge(collab_scores, on="card_name", how="left")
    fused_df["collaborative_score"] = fused_df["collaborative_score"].fillna(0.0)

    min_benefit = fused_df["realized_net_benefit_inr"].min()
    max_benefit = fused_df["realized_net_benefit_inr"].max()
    benefit_range = max_benefit - min_benefit

    if benefit_range > 0:
        fused_df["norm_benefit"] = (fused_df["realized_net_benefit_inr"] - min_benefit) / benefit_range
    else:
        fused_df["norm_benefit"] = 1.0

    fused_df["final_score"] = (alpha * fused_df["norm_benefit"]) + ((1.0 - alpha) * fused_df["collaborative_score"])
    return fused_df.sort_values(by=["final_score", "realized_net_benefit_inr"], ascending=[False, False]).reset_index(drop=True)