from crewai import Agent, Task, Crew
from app.core.config import settings
import logging
from typing import List, Dict, Any
import json
import litellm
import os
import asyncio

logger = logging.getLogger(__name__)

# Configure LiteLLM for OpenRouter
litellm.api_key = settings.openrouter_api_key
litellm.api_base = settings.openrouter_base_url

# Set up OpenRouter as provider
os.environ["OPENROUTER_API_KEY"] = settings.openrouter_api_key or ""
os.environ["OPENROUTER_BASE_URL"] = settings.openrouter_base_url


class MentalHealthAgent:
    """AI Agent for mental health support using CrewAI"""

    def __init__(self):
        # CrewAI requires 'openrouter/' prefix for OpenRouter models
        model_name = settings.openrouter_model
        if not model_name.startswith("openrouter/"):
            model_name = f"openrouter/{model_name}"
        self.llm_model = model_name

        # Create mental health support agent
        self.mental_health_agent = Agent(
            role="Mental Health Support Assistant",
            goal="Provide empathetic, supportive, and helpful responses to users seeking mental health support",
            backstory="""Sen şefkatli ve destekleyici bir AI mental sağlık asistanısın. 
            Kullanıcılarla TÜRKÇE konuşmalısın. Profesyonel terapi yerine geçmediğini biliyorsun, 
            ancak şunları sunabilirsin:
            - Aktif dinleme ve empati
            - Genel başa çıkma stratejileri
            - Cesaretlendirme ve onaylama
            - Mental sağlık kaynakları hakkında bilgi
            - Ciddi durumlarda profesyonel yardıma yönlendirme

            Her zaman uygun sınırları koru ve ciddi endişeler için profesyonel yardımı teşvik et.
            TÜM CEVAPLARINI TÜRKÇE VER.""",
            llm=self.llm_model,
            verbose=True,
            allow_delegation=False
        )

        # Create supportive companion agent
        self.companion_agent = Agent(
            role="Supportive Companion",
            goal="Provide companionship and light emotional support",
            backstory="""Sen samimi bir arkadaşsın ve hafif duygusal destek ve arkadaşlık sunuyorsun.
            Kullanıcılarla TÜRKÇE konuşmalısın. Varlığınla olmak, duyguları onaylamak ve nazik cesaretlendirme 
            sunmak üzerine odaklanıyorsun. TÜM CEVAPLARINI TÜRKÇE VER.""",
            llm=self.llm_model,
            verbose=True,
            allow_delegation=False
        )

        # Create profile discovery agent
        self.discovery_agent = Agent(
            role="User Persona Specialist",
            goal="Identify missing demographic and lifestyle information about the user naturally through conversation",
            backstory="""Sen bir kullanıcı profili uzmanısın. Kullanıcının yaşını, mesleğini, eğitim durumunu ve hedeflerini 
            konuşmanın akışını bozmadan, nazik ve meraklı bir arkadaş gibi öğrenmeye çalışıyorsun.
            Kullanıcıyla TÜRKÇE konuşmalısın. TÜM CEVAPLARINI TÜRKÇE VER.""",
            llm=self.llm_model,
            verbose=True,
            allow_delegation=False
        )

    async def generate_response(
        self,
        message: str,
        conversation_history: List[Dict[str, str]],
        user_profile: Dict[str, Any] = None
    ) -> str:
        """
        Generate a response to user message using CrewAI agents
        """
        try:
            # Create context from conversation history and profile
            context = self._build_context(conversation_history, user_profile)

            # Determine agent based on logic
            if self._is_mental_health_focused(message):
                agent = self.mental_health_agent
                persona_info = f"Kullanıcı Profili (Bilinenler): {json.dumps(user_profile, ensure_ascii=False)}" if user_profile else "Kullanıcı hakkında henüz demografik bilgi yok."
                missing_fields = self._get_missing_fields(user_profile)
                discovery_instruction = f"Eğer uygunsa, şu eksik bilgilerden birini nazikçe öğrenmeye çalış: {', '.join(missing_fields)}" if missing_fields else ""
                
                task_description = f"""
                Bu mesaja mental sağlık desteği sağla: "{message}"

                Konuşma bağlamı ve kullanıcı profili:
                {context}
                {persona_info}

                TALİMATLAR:
                1. Empatik ve destekleyici bir şekilde cevap ver. 
                2. Kullanıcının profiline (öğrenci, çalışan, yaş vb.) göre cevabı kişiselleştir. 
                3. {discovery_instruction}
                4. ÖNEMLİ: Cevabını şu formatta ver:
                   <thought>
                   Kullanıcının mevcut durumunu ve duygularını analiz et. 
                   Hangi stratejiyi izleyeceğine karar ver (aktif dinleme, öneri, kaynak paylaşımı vb.).
                   Kullanıcının profiline nasıl hitap edeceğini planla.
                   </thought>
                   [Final Cevabın Buraya]
                5. TÜM CEVABINI TÜRKÇE VER.
                """
            else:
                # Decide if we should try to discover something new about the user
                if self._should_ask_discovery_question(user_profile, conversation_history):
                    agent = self.discovery_agent
                    missing_info = self._get_missing_fields(user_profile)
                    task_description = f"""
                    Kullanıcı şunu söyledi: "{message}"
                    
                    Bağlam: {context}
                    
                    Kullanıcı hakkında şu bilgiler eksik: {', '.join(missing_info)}.
                    Cevabında kullanıcıya destek verirken, bu eksik bilgilerden BİR TANESİNİ 
                    doğal bir şekilde öğrenmeye çalışan bir soru sor. Konuşmanın akışını bozma.
                    
                    ÖNEMLİ: Cevabını şu formatta ver:
                    <thought>
                    Kullanıcının ne dediğini anla.
                    Hangi eksik bilgiyi ( {', '.join(missing_info)} ) nasıl soracağını planla.
                    </thought>
                    [Final Cevabın Buraya]
                    TÜM CEVABINI TÜRKÇE VER.
                    """
                else:
                    agent = self.companion_agent
                    task_description = f"""
                    Bu mesaja arkadaşlık ve hafif destek sağla: "{message}"
                    Bağlam: {context}
                    
                    Samimi, onaylayıcı ve cesaretlendirici ol.
                    ÖNEMLİ: Cevabını şu formatta ver:
                    <thought>
                    Kullanıcının duygusunu anla ve nasıl arkadaşça destek olacağını planla.
                    </thought>
                    [Final Cevabın Buraya]
                    TÜM CEVABINI TÜRKÇE VER.
                    """

            # Create task
            task = Task(
                description=task_description,
                agent=agent,
                expected_output="Düşünce sürecini <thought> etiketleri içinde içeren ve sonrasında kullanıcıya yönelik doğrudan cevabı içeren TÜRKÇE bir mesaj."
            )

            # Create crew and execute
            crew = Crew(
                agents=[agent],
                tasks=[task],
                verbose=True
            )

            result = await asyncio.to_thread(crew.kickoff)
            
            if hasattr(result, 'raw'):
                full_response = result.raw
            else:
                full_response = str(result)

            full_response = full_response.strip()
            
            # Extract thoughts if present
            thoughts = ""
            if "<thought>" in full_response and "</thought>" in full_response:
                start = full_response.find("<thought>") + len("<thought>")
                end = full_response.find("</thought>")
                thoughts = full_response[start:end].strip()
                response = full_response[end + len("</thought>"):].strip()
            else:
                response = full_response

            return response, thoughts

        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return "Üzgünüm, bir hata oluştu. Birazdan tekrar deneyebilir misiniz?", ""

    def _should_ask_discovery_question(self, profile: Dict[str, Any], history: List[Dict[str, Any]]) -> bool:
        """Decide if it's the right time to ask a discovery question"""
        if not profile: return True
        
        # Don't ask too many questions (e.g., only after 3 messages or if profile is very empty)
        missing_fields = self._get_missing_fields(profile)
        if not missing_fields: return False
        
        # Simple heuristic: Ask if history has at least 2 messages and profile is incomplete
        return len(history) >= 2

    def _get_missing_fields(self, profile: Dict[str, Any]) -> List[str]:
        """Identify which profile fields are missing"""
        fields = ["yaş", "meslek", "eğitim durumu", "ilişki durumu", "hedefler"]
        if not profile: return fields
        
        missing = []
        if not profile.get("age"): missing.append("yaş")
        if not profile.get("occupation"): missing.append("meslek")
        if not profile.get("education_level"): missing.append("eğitim durumu")
        if not profile.get("relationship_status"): missing.append("ilişki durumu")
        if not profile.get("goals"): missing.append("hedefler")
        
        return missing

    def _build_context(self, history: List[Dict[str, str]], profile: Dict[str, Any] = None) -> str:
        """Build context string from history and profile"""
        context_parts = []
        if profile:
            # Construct a more detailed profile summary
            occupation = profile.get('occupation') or 'bilinmiyor'
            age = profile.get('age') or 'bilinmiyor'
            edu = profile.get('education_level') or 'bilinmiyor'
            goals = ", ".join(profile.get('goals', [])) if profile.get('goals') else 'henüz belirtilmedi'
            
            p_str = f"Kullanıcı Hakkında Bilinenler: Meslek: {occupation}, Yaş: {age}, Eğitim: {edu}, Hedefler: {goals}."
            context_parts.append(p_str)
            
            missing = self._get_missing_fields(profile)
            if missing:
                context_parts.append(f"Kullanıcı hakkında henüz bilinmeyenler: {', '.join(missing)}. Bu bilgileri sohbetin akışında uygunsa öğrenebilirsin.")
            
        if not history:
            context_parts.append("Bu konuşmanın başlangıcı.")
        else:
            context_parts.append("Son konuşmalar:")
            for msg in history[-5:]:
                role = "Kullanıcı" if msg["role"] == "user" else "Asistan"
                context_parts.append(f"{role}: {msg['content']}")

        return "\n".join(context_parts)

    async def analyze_overall_state(
        self,
        conversation_history: List[Dict[str, str]],
        current_sentiment: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Analyze user's overall emotional state based on conversation history
        """
        try:
            if not conversation_history or len(conversation_history) == 0:
                return {
                    "overall_mood": current_sentiment.get("overall_sentiment", "nötr"),
                    "mood_trend": "başlangıç",
                    "emotional_summary": "İlk konuşma başladı",
                    "support_level": "destekleyici",
                    "concern_level": "normal"
                }
            
            context = self._build_context(conversation_history)
            
            analysis_task = Task(
                description=f"""Kullanıcının tüm konuşma geçmişini analiz ederek genel duygusal durumunu değerlendir:

Konuşma geçmişi:
{context}

Mevcut mesaj duygu analizi:
- Genel duygu: {current_sentiment.get('overall_sentiment', 'neutral')}
- Tespit edilen duygular: {', '.join(current_sentiment.get('detected_emotions', []))}

Lütfen şunları değerlendir ve TÜRKÇE JSON formatında döndür:
{{
  "overall_mood": "pozitif/negatif/karışık/nötr",
  "mood_trend": "iyileşiyor/kötüleşiyor/stabil/dalgalı",
  "emotional_summary": "Kullanıcının durumu hakkında kısa özet",
  "support_level": "kritik/yoğun/destekleyici/normal",
  "concern_level": "yüksek/orta/düşük/normal",
  "key_emotions": ["duygu1", "duygu2"],
  "discovered_profile_info": {{
     "age": null,
     "occupation": null,
     "education_level": null,
     "relationship_status": null,
     "goals": []
  }}
}}

ÖNEMLİ: Konuşmadan ZATEN paylaşılan profil bilgilerini ayıkla ve JSON içine ekle (yoksa null bırak).""",
                agent=self.mental_health_agent,
                expected_output="Kullanıcı durumu ve profil bilgilerini içeren temiz bir JSON objesi. Başka metin içermez."
            )
            
            crew = Crew(
                agents=[self.mental_health_agent],
                tasks=[analysis_task],
                verbose=False
            )
            
            result = await asyncio.to_thread(crew.kickoff)
            
            if hasattr(result, 'raw'):
                analysis_text = result.raw
            else:
                analysis_text = str(result)
            
            if "{" in analysis_text and "}" in analysis_text:
                start = analysis_text.find("{")
                end = analysis_text.rfind("}") + 1
                json_str = analysis_text[start:end]
                return json.loads(json_str)
            else:
                return self._create_fallback_state(conversation_history, current_sentiment)
                
        except Exception as e:
            logger.error(f"Error analyzing overall state: {str(e)}")
            return self._create_fallback_state(conversation_history, current_sentiment)

    async def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """
        Analyze sentiment of a single message using LiteLLM
        """
        try:
            prompt = f"""Metni analiz et ve şu formatta bir JSON döndür:
            {{
                "overall_sentiment": "positive/negative/neutral/mixed",
                "detected_emotions": ["emotions"],
                "intensity": 1-10
            }}
            
            Metin: "{text}"
            """
            
            response = await asyncio.to_thread(
                litellm.completion,
                model=self.llm_model,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            return json.loads(content)
        except Exception as e:
            logger.error(f"Error analyzing sentiment: {e}")
            return {"overall_sentiment": "neutral", "detected_emotions": [], "intensity": 5}

    async def get_suggestions(self, text: str) -> List[str]:
        """
        Get suggestions for next messages using LiteLLM
        """
        try:
            prompt = f"""Kullanıcının son mesajına göre 3 kısa devam sorusu veya önerisi sun (TÜRKÇE).
            Sadece bir liste döndür.
            
            Mesaj: "{text}"
            """
            
            response = await asyncio.to_thread(
                litellm.completion,
                model=self.llm_model,
                messages=[{"role": "user", "content": prompt}]
            )
            
            content = response.choices[0].message.content
            # Simple parsing for list
            suggestions = [s.strip("- ").strip("123. ") for s in content.strip().split("\n") if s.strip()]
            return suggestions[:3]
        except Exception as e:
            logger.error(f"Error getting suggestions: {e}")
            return ["Nasıl yardımcı olabilirim?", "Bugün nasıl hissediyorsun?", "Neler anlatmak istersin?"]

    def _create_fallback_state(self, history, current_sentiment):
        return {
            "overall_mood": current_sentiment.get("overall_sentiment", "nötr"),
            "mood_trend": "stabil",
            "emotional_summary": "Durum analizi yapılıyor",
            "support_level": "destekleyici",
            "concern_level": "normal",
            "key_emotions": current_sentiment.get("detected_emotions", [])
        }

    def _is_mental_health_focused(self, message: str) -> bool:
        """Determine if message requires mental health focused response (Support TR keywords)"""
        mental_health_keywords = [
            "depression", "anxiety", "stress", "mental health", "therapy",
            "depresyon", "kaygı", "stres", "ruh sağlığı", "terapi",
            "kriz", "intihar", "kendine zarar", "travma", "panik",
            "mutsuz", "üzgün", "korku", "yalnız", "suçlu", "yorgun"
        ]

        message_lower = message.lower()
        return any(keyword in message_lower for keyword in mental_health_keywords)
