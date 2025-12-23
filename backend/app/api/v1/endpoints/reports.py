from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.services.reporting_service import ReportingService
from app.agents.mental_health_agent import MentalHealthAgent
from typing import List

router = APIRouter()


@router.get("/weekly")
async def get_all_weekly_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all weekly reports for the user"""
    agent = MentalHealthAgent()
    service = ReportingService(db, agent)
    reports = await service.get_all_reports(current_user.id)
    return [report.to_dict() for report in reports]


@router.post("/generate")
async def generate_report(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Manually trigger a weekly report generation"""
    agent = MentalHealthAgent()
    service = ReportingService(db, agent)
    report = await service.generate_weekly_report(current_user.id)
    
    if not report:
        raise HTTPException(status_code=400, detail="Not enough data to generate report in the last 7 days.")
        
    return report.to_dict()


@router.get("/latest")
async def get_latest_report(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get the most recent weekly report"""
    agent = MentalHealthAgent()
    service = ReportingService(db, agent)
    report = await service.get_latest_report(current_user.id)
    
    if not report:
        raise HTTPException(status_code=404, detail="No reports found.")
        
    return report.to_dict()
