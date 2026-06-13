"""
api/main.py — Production REST API Gateway
=====================================================================
Exposes recommendation routines via Pydantic schema validation structures.
"""

import os
import sys
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CARDS_CSV = os.path.join(BASE_DIR, "..", "data", "cards.csv")
USERS_CSV = os.path.join(BASE_DIR, "..", "data", "users.csv")

sys.path.append(os.path.join(BASE_DIR, "..", "src"))
import recommender

app = FastAPI(title="CardWise Recommendation Service", version="2.0.0")

class SpendBreakdown(BaseModel):
    groceries: float = Field(default=0.0, ge=0.0)
    fuel: float = Field(default=0.0, ge=0.0)
    dining: float = Field(default=0.0, ge=0.0)
    travel: float = Field(default=0.0, ge=0.0)
    online: float = Field(default=0.0, ge=0.0)
    utilities: float = Field(default=0.0, ge=0.0)
    others: float = Field(default=0.0, ge=0.0)

class CustomerProfile(BaseModel):
    monthly_income: float = Field(..., ge=0.0)
    credit_score: int = Field(..., ge=300, le=900)
    employment_type: str = Field(...)
    age: int = Field(..., ge=18, le=100)
    city_tier: str = Field(default="1")
    archetype: str = Field(default="generic")
    include_invite_only: bool = Field(default=False)

class RecommendationPayloadRequest(BaseModel):
    spend_dict: SpendBreakdown
    user_profile: CustomerProfile
    alpha: float = Field(default=0.7, ge=0.0, le=1.0)
    top_n: int = Field(default=3)

@app.get("/")
async def root():
    return {
        "service": "CardWise Recommendation API",
        "status": "online"
    }

@app.post("/recommend")
async def extract_recommendations(request: RecommendationPayloadRequest):
    try:
        cards_df = pd.read_csv(CARDS_CSV)
        users_df = pd.read_csv(USERS_CSV)
        
        spend_input = request.spend_dict.dict()
        profile_input = request.user_profile.dict()
        profile_input["annual_income"] = profile_input["monthly_income"] * 12
        
        payload = recommender.recommend(
            cards_df=cards_df,
            users_df=users_df,
            spend_dict=spend_input,
            user_profile=profile_input,
            alpha=request.alpha,
            top_n=request.top_n
        )
        return {
            "success": True,
            "eligible_count": payload["eligible_count"],
            "recommendations_returned": len(
                payload["recommendations"]
            ),
            "data": payload["recommendations"]
        }
        
    except Exception as err:
        raise HTTPException(status_code=500, detail=str(err))