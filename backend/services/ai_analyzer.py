"""
AI Analyzer Service - Multi-modal disinformation detection
"""

import time
from typing import Optional
from config import settings


class AIAnalyzer:
    """
    Multi-modal AI analyzer for disinformation detection.
    Uses OpenAI and Gemini APIs for analysis.
    """
    
    def __init__(self):
        self.text_weight = settings.TEXT_WEIGHT
        self.image_weight = settings.IMAGE_WEIGHT
        self.audio_weight = settings.AUDIO_WEIGHT
        self.video_weight = settings.VIDEO_WEIGHT
        self.fake_threshold = settings.FAKE_THRESHOLD
    
    async def analyze_text(self, content: str) -> dict:
        """
        Analyze text content for disinformation indicators.
        
        Args:
            content: Text content to analyze
            
        Returns:
            Analysis result with verdict, score, and explanation
        """
        start_time = time.time()
        
        # TODO: Integrate with OpenAI/Gemini API
        # For now, return mock analysis
        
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
