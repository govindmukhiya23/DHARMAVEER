"""
Analysis Router - AI-powered content analysis
"""

from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import base64

from .auth import verify_token
from services.ai_analyzer import AIAnalyzer

router = APIRouter()
analyzer = AIAnalyzer()


# ============ Schemas ============

class TextAnalysisRequest(BaseModel):
    content: str
    source_url: Optional[str] = None
    title: Optional[str] = None


class ModalityResult(BaseModel):
    modality: str  # text, image, audio, video
    is_fake: bool
    confidence: float
    explanation: str
    details: dict


class AnalysisResult(BaseModel):
    id: str
    content_preview: str
    final_verdict: str  # FAKE or REAL
    final_score: float
    modality_results: List[ModalityResult]
    fusion_explanation: str
    severity: str
    analyzed_at: datetime
    processing_time_ms: int


# ============ Routes ============

@router.post("/text", response_model=AnalysisResult)
async def analyze_text(
    request: TextAnalysisRequest,
    token_data: dict = Depends(verify_token)
):
    """Analyze text content for disinformation"""
    
    result = await analyzer.analyze_text(request.content)
    
    return AnalysisResult(
        id=f"analysis_{datetime.utcnow().timestamp()}",
        content_preview=request.content[:200] + "..." if len(request.content) > 200 else request.content,
        final_verdict=result["verdict"],
        final_score=result["score"],
        modality_results=[
            ModalityResult(
                modality="text",
                is_fake=result["is_fake"],
                confidence=result["confidence"],
                explanation=result["explanation"],
                details=result.get("details", {})
            )
        ],
        fusion_explanation=result["explanation"],
        severity=result["severity"],
        analyzed_at=datetime.utcnow(),
        processing_time_ms=result.get("processing_time_ms", 0)
    )


@router.post("/image", response_model=AnalysisResult)
async def analyze_image(
    image: UploadFile = File(...),
    context: Optional[str] = Form(None),
    token_data: dict = Depends(verify_token)
):
    """Analyze image for manipulation/deepfake"""
    
    # Read image data
    image_data = await image.read()
    image_base64 = base64.b64encode(image_data).decode()
    
    result = await analyzer.analyze_image(image_base64, context)
    
    return AnalysisResult(
        id=f"analysis_{datetime.utcnow().timestamp()}",
        content_preview=f"Image: {image.filename}",
        final_verdict=result["verdict"],
        final_score=result["score"],
        modality_results=[
            ModalityResult(
                modality="image",
                is_fake=result["is_fake"],
                confidence=result["confidence"],
                explanation=result["explanation"],
                details=result.get("details", {})
            )
        ],
        fusion_explanation=result["explanation"],
        severity=result["severity"],
        analyzed_at=datetime.utcnow(),
        processing_time_ms=result.get("processing_time_ms", 0)
    )


@router.post("/multimodal", response_model=AnalysisResult)
async def analyze_multimodal(
    text: Optional[str] = Form(None),
    image: Optional[UploadFile] = File(None),
    source_url: Optional[str] = Form(None),
    token_data: dict = Depends(verify_token)
):
    """Analyze content using multiple modalities with fusion"""
    
    modality_results = []
    scores = {}
    
    # Analyze text if provided
    if text:
        text_result = await analyzer.analyze_text(text)
        modality_results.append(ModalityResult(
            modality="text",
            is_fake=text_result["is_fake"],
            confidence=text_result["confidence"],
            explanation=text_result["explanation"],
            details=text_result.get("details", {})
        ))
        scores["text"] = text_result["score"]
    
    # Analyze image if provided
    if image:
        image_data = await image.read()
        image_base64 = base64.b64encode(image_data).decode()
        image_result = await analyzer.analyze_image(image_base64, text)
        modality_results.append(ModalityResult(
            modality="image",
            is_fake=image_result["is_fake"],
            confidence=image_result["confidence"],
            explanation=image_result["explanation"],
            details=image_result.get("details", {})
        ))
        scores["image"] = image_result["score"]
    
    # Apply fusion engine
    fusion_result = analyzer.fusion_engine(scores)
    
    return AnalysisResult(
        id=f"analysis_{datetime.utcnow().timestamp()}",
        content_preview=text[:200] if text else f"Image: {image.filename if image else 'N/A'}",
        final_verdict=fusion_result["verdict"],
        final_score=fusion_result["score"],
        modality_results=modality_results,
        fusion_explanation=fusion_result["explanation"],
        severity=fusion_result["severity"],
        analyzed_at=datetime.utcnow(),
        processing_time_ms=fusion_result.get("processing_time_ms", 0)
    )
