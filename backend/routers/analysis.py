"""
Analysis Router - AI-powered content analysis
"""

from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import base64
import httpx

from .auth import verify_token
from services.ai_analyzer import AIAnalyzer

router = APIRouter()
analyzer = AIAnalyzer()


# ============ Schemas ============

class TextAnalysisRequest(BaseModel):
    content: str
    source_url: Optional[str] = None
    title: Optional[str] = None


class URLAnalysisRequest(BaseModel):
    url: str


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


@router.post("/url")
async def analyze_url_content(
    request: URLAnalysisRequest,
    token_data: dict = Depends(verify_token)
):
    """Fetch content from URL and analyze it for disinformation"""
    
    try:
        # Fetch the URL content
        async with httpx.AsyncClient(timeout=15.0, follow_redirects=True) as client:
            response = await client.get(
                request.url,
                headers={"User-Agent": "SentinelGuard Content Analyzer/1.0"}
            )
            response.raise_for_status()
            
        # Extract text content (basic HTML stripping)
        content = response.text
        
        # Simple HTML tag removal
        import re
        # Remove script and style elements
        content = re.sub(r'<script[^>]*>.*?</script>', '', content, flags=re.DOTALL | re.IGNORECASE)
        content = re.sub(r'<style[^>]*>.*?</style>', '', content, flags=re.DOTALL | re.IGNORECASE)
        # Remove HTML tags
        content = re.sub(r'<[^>]+>', ' ', content)
        # Clean up whitespace
        content = re.sub(r'\s+', ' ', content).strip()
        
        # Limit content length
        content = content[:5000]
        
        if len(content) < 50:
            raise HTTPException(status_code=400, detail="Could not extract enough content from URL")
        
        # Analyze the extracted content
        result = await analyzer.analyze_text(content)
        
        return {
            "id": f"url_analysis_{datetime.utcnow().timestamp()}",
            "url": request.url,
            "content_preview": content[:300] + "..." if len(content) > 300 else content,
            "content_length": len(content),
            "final_verdict": result["verdict"],
            "final_score": result["score"],
            "is_fake": result["is_fake"],
            "confidence": result["confidence"],
            "explanation": result["explanation"],
            "severity": result["severity"],
            "analyzed_at": datetime.utcnow().isoformat(),
            "processing_time_ms": result.get("processing_time_ms", 0)
        }
        
    except httpx.HTTPError as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch URL: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")


@router.post("/image", response_model=AnalysisResult)
async def analyze_image(
    image: UploadFile = File(...),
    context: Optional[str] = Form(None),
    token_data: dict = Depends(verify_token)
):
    """Analyze image for manipulation/deepfake"""
    
    # Validate file type
    if not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    # Read image data
    image_data = await image.read()
    
    # Check file size (max 10MB)
    if len(image_data) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Image size must be under 10MB")
    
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


@router.post("/video")
async def analyze_video(
    video: UploadFile = File(...),
    context: Optional[str] = Form(None),
    token_data: dict = Depends(verify_token)
):
    """Analyze video for deepfakes or manipulation"""
    
    # Validate file type
    allowed_types = ["video/mp4", "video/mpeg", "video/avi", "video/webm", "video/quicktime"]
    if video.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail=f"File must be a video. Allowed types: {', '.join(allowed_types)}")
    
    # Read video data
    video_data = await video.read()
    
    # Check file size (max 50MB)
    if len(video_data) > 50 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Video size must be under 50MB")
    
    result = await analyzer.analyze_video(video_data)
    
    return {
        "id": f"video_analysis_{datetime.utcnow().timestamp()}",
        "filename": video.filename,
        "file_size_mb": round(len(video_data) / (1024 * 1024), 2),
        "content_type": video.content_type,
        "final_verdict": result["verdict"],
        "final_score": result["score"],
        "is_fake": result["is_fake"],
        "confidence": result["confidence"],
        "explanation": result["explanation"],
        "severity": result["severity"],
        "deepfake_probability": result.get("details", {}).get("deepfake_probability", 0.15),
        "manipulation_detected": result.get("details", {}).get("manipulation_detected", False),
        "analyzed_at": datetime.utcnow().isoformat(),
        "processing_time_ms": result.get("processing_time_ms", 0)
    }


@router.post("/audio")
async def analyze_audio(
    audio: UploadFile = File(...),
    context: Optional[str] = Form(None),
    token_data: dict = Depends(verify_token)
):
    """Analyze audio for synthetic speech or manipulation"""
    
    # Validate file type
    allowed_types = ["audio/mpeg", "audio/mp3", "audio/wav", "audio/ogg", "audio/webm", "audio/x-wav"]
    if audio.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail=f"File must be an audio file. Allowed types: MP3, WAV, OGG")
    
    # Read audio data
    audio_data = await audio.read()
    
    # Check file size (max 25MB)
    if len(audio_data) > 25 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Audio size must be under 25MB")
    
    result = await analyzer.analyze_audio(audio_data)
    
    return {
        "id": f"audio_analysis_{datetime.utcnow().timestamp()}",
        "filename": audio.filename,
        "file_size_mb": round(len(audio_data) / (1024 * 1024), 2),
        "content_type": audio.content_type,
        "final_verdict": result["verdict"],
        "final_score": result["score"],
        "is_fake": result["is_fake"],
        "confidence": result["confidence"],
        "explanation": result["explanation"],
        "severity": result["severity"],
        "synthetic_speech_probability": result.get("details", {}).get("synthetic_probability", 0.1),
        "voice_cloning_detected": result.get("details", {}).get("voice_cloning", False),
        "analyzed_at": datetime.utcnow().isoformat(),
        "processing_time_ms": result.get("processing_time_ms", 0)
    }
