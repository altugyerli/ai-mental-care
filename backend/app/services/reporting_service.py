from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import desc
from app.models.mood_history import MoodHistory
from app.models.weekly_report import WeeklyReport
from app.agents.mental_health_agent import MentalHealthAgent
import logging
import asyncio

logger = logging.getLogger(__name__)


class ReportingService:
    """Service for generating mental health reports using AI analysis"""

    def __init__(self, db: Session, agent: MentalHealthAgent):
        self.db = db
        self.agent = agent

    async def generate_weekly_report(self, user_id: int) -> Optional[WeeklyReport]:
        """Generate a weekly report for the user based on mood history"""
        try:
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=7)
            
            # Get mood history for last 7 days
            records = self.db.query(MoodHistory).filter(
                MoodHistory.user_id == user_id,
                MoodHistory.created_at >= start_date
            ).order_by(MoodHistory.created_at).all()
            
            if not records:
                logger.info(f"No mood records found for user {user_id} in last 7 days. Skipping report.")
                return None
            
            # Prepare data for AI analysis
            history_summary = []
            for r in records:
                history_summary.append({
                    "date": r.created_at.strftime("%Y-%m-%d"),
                    "mood": r.overall_mood,
                    "emotions": r.key_emotions,
                    "summary": r.emotional_summary
                })
            
            # Use CrewAI to generate report
            from crewai import Task, Crew
            
            report_task = Task(
                description=f"""Kullanıcının son 7 günlük ruh hali verilerini analiz et ve kapsamlı bir HAFTALIK RAPOR oluştur.
                
                Veriler:
                {history_summary}
                
                Lütfen şu formatta bir rapor döndür (JSON Türkçe):
                {{
                  "summary": "Genel gidişatın 2-3 cümlelik özeti",
                  "key_achievements": ["Başarı 1", "Başarı 2"],
                  "risk_factors": ["Risk 1", "Risk 2"],
                  "advice_points": ["Tavsiye 1", "Tavsiye 2"],
                  "overall_sentiment_score": 0.0 (0-1 arası),
                  "dominant_mood": "en belirgin duygu"
                }}
                
                Kullanıcıya destekleyici ve profesyonel bir dil kullan.""",
                agent=self.agent.mental_health_agent,
                expected_output="Haftalık ruh sağlığı raporu JSON formatında (Türkçe)"
            )
            
            crew = Crew(
                agents=[self.agent.mental_health_agent],
                tasks=[report_task],
                verbose=False
            )
            
            import json
            result = await asyncio.to_thread(crew.kickoff)
            
            if hasattr(result, 'raw'):
                report_text = result.raw
            else:
                report_text = str(result)
                
            if "{" in report_text and "}" in report_text:
                start = report_text.find("{")
                end = report_text.rfind("}") + 1
                json_str = report_text[start:end]
                data = json.loads(json_str)
                
                report = WeeklyReport(
                    user_id=user_id,
                    start_date=start_date,
                    end_date=end_date,
                    summary=data.get("summary", "Rapor oluşturuldu."),
                    key_achievements=data.get("key_achievements", []),
                    risk_factors=data.get("risk_factors", []),
                    advice_points=data.get("advice_points", []),
                    overall_sentiment_score=data.get("overall_sentiment_score", 0.5),
                    dominant_mood=data.get("dominant_mood", "nötr")
                )
                
                self.db.add(report)
                self.db.commit()
                self.db.refresh(report)
                
                logger.info(f"Generated weekly report for user {user_id}")
                return report
            
            return None
            
        except Exception as e:
            logger.error(f"Error generating weekly report: {str(e)}")
            self.db.rollback()
            return None

    async def get_latest_report(self, user_id: int) -> Optional[WeeklyReport]:
        """Get the most recent weekly report for user"""
        return self.db.query(WeeklyReport).filter(
            WeeklyReport.user_id == user_id
        ).order_by(desc(WeeklyReport.created_at)).first()

    async def get_all_reports(self, user_id: int) -> List[WeeklyReport]:
        """Get all weekly reports for user"""
        return self.db.query(WeeklyReport).filter(
            WeeklyReport.user_id == user_id
        ).order_by(desc(WeeklyReport.created_at)).all()
