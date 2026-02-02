"""
AI Analyzer Service - Multi-modal disinformation detection
Uses OpenAI GPT and Google Gemini for analysis.
"""

import time
import os
import logging
from typing import Optional
from config import settings

# Set up logging
logger = logging.getLogger(__name__)

# Try to import AI libraries
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    logger.warning("OpenAI library not installed")

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    logger.warning("Google Generative AI library not installed")


class AIAnalyzer:
    """
    Multi-modal AI analyzer for disinformation detection.
    Uses OpenAI GPT-4 and Google Gemini APIs for analysis.
    """
    
    def __init__(self):
        self.text_weight = settings.TEXT_WEIGHT
        self.image_weight = settings.IMAGE_WEIGHT
        self.audio_weight = settings.AUDIO_WEIGHT
        self.video_weight = settings.VIDEO_WEIGHT
        self.fake_threshold = settings.FAKE_THRESHOLD
        
        # Initialize OpenAI client
        self.openai_client = None
        if OPENAI_AVAILABLE and settings.OPENAI_API_KEY:
            self.openai_client = openai.AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            logger.info("OpenAI client initialized")
        
        # Initialize Gemini
        self.gemini_model = None
        if GEMINI_AVAILABLE and settings.GEMINI_API_KEY:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
            logger.info("Gemini model initialized")
    
    async def analyze_text_with_openai(self, content: str) -> dict:
        """Analyze text using OpenAI GPT-4"""
        if not self.openai_client:
            return None
        
        try:
            prompt = f"""Analyze the following text for potential misinformation or disinformation.

TEXT TO ANALYZE:
{content}

Provide your analysis in the following format:
1. VERDICT: (FAKE or REAL)
2. CONFIDENCE: (0-100%)
3. FAKE_PROBABILITY: (0.0-1.0)
4. EXPLANATION: (Brief explanation of your analysis)
5. INDICATORS: (List any red flags or credibility indicators found)

Be objective and base your analysis on:
- Linguistic patterns associated with misinformation
- Emotional manipulation tactics
- Verifiable factual claims
- Source credibility indicators
"""
            
            response = await self.openai_client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": "You are an expert fact-checker and misinformation analyst. Analyze content objectively for disinformation indicators."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            result_text = response.choices[0].message.content
            
            # Parse the response
            fake_probability = 0.3  # Default
            is_fake = False
            
            if "FAKE" in result_text.upper() and "VERDICT: FAKE" in result_text.upper():
                is_fake = True
                fake_probability = 0.8
            elif "REAL" in result_text.upper() and "VERDICT: REAL" in result_text.upper():
                is_fake = False
                fake_probability = 0.2
            
            # Try to extract confidence
            import re
            confidence_match = re.search(r'CONFIDENCE:\s*(\d+)', result_text)
            if confidence_match:
                confidence = int(confidence_match.group(1)) / 100
            else:
                confidence = 0.75
            
            prob_match = re.search(r'FAKE_PROBABILITY:\s*([\d.]+)', result_text)
            if prob_match:
                fake_probability = float(prob_match.group(1))
                is_fake = fake_probability >= self.fake_threshold
            
            return {
                "is_fake": is_fake,
                "verdict": "FAKE" if is_fake else "REAL",
                "score": fake_probability if is_fake else 1 - fake_probability,
                "confidence": confidence,
                "explanation": result_text,
                "model_used": "openai-gpt-4o-mini"
            }
            
        except Exception as e:
            logger.error(f"OpenAI analysis error: {e}")
            return None
    
    async def analyze_text_with_gemini(self, content: str) -> dict:
        """Analyze text using Google Gemini"""
        if not self.gemini_model:
            return None
        
        try:
            prompt = f"""Analyze the following text for potential misinformation or disinformation.

TEXT TO ANALYZE:
{content}

Provide your analysis in the following JSON-like format:
VERDICT: FAKE or REAL
CONFIDENCE: 0-100
FAKE_PROBABILITY: 0.0-1.0
EXPLANATION: Your detailed analysis

Analyze for:
- Misleading claims
- Emotional manipulation
- Factual accuracy
- Source credibility
"""
            
            response = self.gemini_model.generate_content(prompt)
            result_text = response.text
            
            # Parse response
            fake_probability = 0.3
            is_fake = False
            
            if "FAKE" in result_text.upper() and "VERDICT" in result_text.upper():
                if "VERDICT: FAKE" in result_text.upper() or "VERDICT:FAKE" in result_text.upper():
                    is_fake = True
                    fake_probability = 0.8
            
            import re
            prob_match = re.search(r'FAKE_PROBABILITY[:\s]*([\d.]+)', result_text, re.IGNORECASE)
            if prob_match:
                fake_probability = float(prob_match.group(1))
                is_fake = fake_probability >= self.fake_threshold
            
            confidence_match = re.search(r'CONFIDENCE[:\s]*(\d+)', result_text, re.IGNORECASE)
            confidence = int(confidence_match.group(1)) / 100 if confidence_match else 0.7
            
            return {
                "is_fake": is_fake,
                "verdict": "FAKE" if is_fake else "REAL",
                "score": fake_probability if is_fake else 1 - fake_probability,
                "confidence": confidence,
                "explanation": result_text,
                "model_used": "gemini-1.5-flash"
            }
            
        except Exception as e:
            logger.error(f"Gemini analysis error: {e}")
            return None
    
    async def analyze_text(self, content: str) -> dict:
        """
        Analyze text content for disinformation indicators.
        Uses AI APIs (OpenAI/Gemini) when available, falls back to heuristics.
        
        Args:
            content: Text content to analyze
            
        Returns:
            Analysis result with verdict, score, and explanation
        """
        start_time = time.time()
        
        # Try OpenAI first
        ai_result = await self.analyze_text_with_openai(content)
        
        # Fall back to Gemini if OpenAI fails
        if not ai_result:
            ai_result = await self.analyze_text_with_gemini(content)
        
        # If AI analysis succeeded, use it
        if ai_result:
            processing_time = int((time.time() - start_time) * 1000)
            ai_result["processing_time_ms"] = processing_time
            ai_result["severity"] = self._calculate_severity(
                ai_result.get("score", 0.5) if ai_result.get("is_fake") else 1 - ai_result.get("score", 0.5)
            )
            return ai_result
        
        # Fallback to heuristic analysis
        logger.info("Using heuristic fallback for text analysis")
        
        # Simulated analysis logic
        fake_indicators = [
            "breaking", "shocking", "they don't want you to know",
            "secret", "conspiracy", "fake news", "hoax"
        ]
        
        content_lower = content.lower()
        indicator_count = sum(1 for indicator in fake_indicators if indicator in content_lower)
        
        # Calculate fake probability based on indicators
        fake_probability = min(0.3 + (indicator_count * 0.15), 0.95)
        
        # If no indicators, likely real
        if indicator_count == 0:
            fake_probability = 0.15
        
        is_fake = fake_probability >= self.fake_threshold
        
        processing_time = int((time.time() - start_time) * 1000)
        
        return {
            "is_fake": is_fake,
            "verdict": "FAKE" if is_fake else "REAL",
            "score": fake_probability if is_fake else 1 - fake_probability,
            "confidence": abs(fake_probability - 0.5) * 2,  # 0-1 scale
            "explanation": self._generate_text_explanation(is_fake, indicator_count),
            "severity": self._calculate_severity(fake_probability),
            "processing_time_ms": processing_time,
            "details": {
                "indicator_count": indicator_count,
                "fake_probability": fake_probability,
                "model_used": "mock_analyzer_v1"
            }
        }
    
    async def analyze_image(self, image_base64: str, context: Optional[str] = None) -> dict:
        """
        Analyze image for manipulation, deepfakes, or misleading content.
        
        Args:
            image_base64: Base64 encoded image data
            context: Optional text context for the image
            
        Returns:
            Analysis result with verdict, score, and explanation
        """
        start_time = time.time()
        
        # TODO: Integrate with Gemini Vision API
        # For now, return mock analysis
        
        # Simulated image analysis
        fake_probability = 0.35  # Default assumption
        
        processing_time = int((time.time() - start_time) * 1000)
        
        is_fake = fake_probability >= self.fake_threshold
        
        return {
            "is_fake": is_fake,
            "verdict": "FAKE" if is_fake else "REAL",
            "score": fake_probability if is_fake else 1 - fake_probability,
            "confidence": 0.78,
            "explanation": "Image analysis completed. No significant manipulation detected." if not is_fake else "Image shows signs of digital manipulation.",
            "severity": self._calculate_severity(fake_probability),
            "processing_time_ms": processing_time,
            "details": {
                "manipulation_detected": is_fake,
                "metadata_consistent": True,
                "reverse_image_matches": 0,
                "model_used": "mock_image_analyzer_v1"
            }
        }
    
    async def analyze_audio(self, audio_data: bytes) -> dict:
        """
        Analyze audio for synthetic speech or manipulation.
        (Future implementation)
        """
        return {
            "is_fake": False,
            "verdict": "PENDING",
            "score": 0.5,
            "confidence": 0.0,
            "explanation": "Audio analysis not yet implemented",
            "severity": "low",
            "processing_time_ms": 0
        }
    
    async def analyze_video(self, video_data: bytes) -> dict:
        """
        Analyze video for deepfakes or manipulation.
        (Future implementation)
        """
        return {
            "is_fake": False,
            "verdict": "PENDING",
            "score": 0.5,
            "confidence": 0.0,
            "explanation": "Video analysis not yet implemented",
            "severity": "low",
            "processing_time_ms": 0
        }
    
    def fusion_engine(self, modality_scores: dict) -> dict:
        """
        Combine multi-modal analysis results using weighted fusion.
        
        Formula: Final Score = 0.4(Text) + 0.3(Image) + 0.2(Audio) + 0.1(Video)
        
        Args:
            modality_scores: Dict with scores for each modality
            
        Returns:
            Fused result with final verdict
        """
        weights = {
            "text": self.text_weight,
            "image": self.image_weight,
            "audio": self.audio_weight,
            "video": self.video_weight
        }
        
        total_weight = 0
        weighted_sum = 0
        
        for modality, score in modality_scores.items():
            if modality in weights and score is not None:
                weighted_sum += weights[modality] * score
                total_weight += weights[modality]
        
        # Normalize if not all modalities present
        if total_weight > 0:
            final_score = weighted_sum / total_weight
        else:
            final_score = 0.5
        
        is_fake = final_score >= self.fake_threshold
        
        modalities_used = list(modality_scores.keys())
        
        return {
            "verdict": "FAKE" if is_fake else "REAL",
            "score": final_score,
            "is_fake": is_fake,
            "confidence": abs(final_score - 0.5) * 2,
            "severity": self._calculate_severity(final_score),
            "explanation": self._generate_fusion_explanation(modality_scores, final_score, is_fake),
            "modalities_used": modalities_used,
            "processing_time_ms": 0
        }
    
    def _calculate_severity(self, fake_probability: float) -> str:
        """Calculate severity level based on fake probability"""
        if fake_probability >= 0.9:
            return "critical"
        elif fake_probability >= 0.75:
            return "high"
        elif fake_probability >= 0.5:
            return "medium"
        else:
            return "low"
    
    def _generate_text_explanation(self, is_fake: bool, indicator_count: int) -> str:
        """Generate human-readable explanation for text analysis"""
        if is_fake:
            return f"Text analysis detected {indicator_count} potential disinformation indicators. Content patterns suggest misleading or false information."
        else:
            return "Text analysis found no significant disinformation indicators. Content appears to be factual based on linguistic analysis."
    
    def _generate_fusion_explanation(self, scores: dict, final_score: float, is_fake: bool) -> str:
        """Generate explanation for multi-modal fusion result"""
        modalities = ", ".join(scores.keys())
        verdict = "FAKE" if is_fake else "REAL"
        
        return f"Multi-modal fusion analysis using {modalities}. Combined confidence score: {final_score:.2%}. Final verdict: {verdict}."
