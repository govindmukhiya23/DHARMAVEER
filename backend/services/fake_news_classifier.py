"""
Fake News / Misinformation Classifier
Uses FREE pre-trained models and rule-based analysis for detection.
No paid API required!
"""

import re
import math
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from collections import Counter
import hashlib

@dataclass
class ClassificationResult:
    is_likely_fake: bool
    confidence: float
    fake_score: float
    credibility_score: float
    risk_level: str
    indicators: List[str]
    linguistic_analysis: Dict
    source_analysis: Dict
    recommendations: List[str]


class FakeNewsClassifier:
    """
    Multi-signal fake news and misinformation classifier.
    Uses rule-based heuristics and linguistic analysis.
    
    Features analyzed:
    1. Linguistic patterns (sensationalism, emotional manipulation)
    2. Source credibility signals
    3. Content structure analysis
    4. Claim type detection
    5. Engagement pattern anomalies
    """
    
    # Sensational/clickbait words
    SENSATIONAL_WORDS = {
        "shocking", "breaking", "urgent", "explosive", "bombshell",
        "unbelievable", "incredible", "devastating", "horrifying", "terrifying",
        "secret", "hidden", "exposed", "revealed", "leaked",
        "banned", "censored", "suppressed", "silenced", "forbidden",
        "they don't want you to know", "what they're hiding",
        "mainstream media won't tell you", "wake up", "sheeple",
        "you won't believe", "mind-blowing", "jaw-dropping"
    }
    
    # Conspiracy theory indicators
    CONSPIRACY_INDICATORS = {
        "deep state", "new world order", "illuminati", "cabal",
        "plandemic", "scamdemic", "hoax", "false flag", "staged",
        "crisis actors", "controlled opposition", "psyop", "propaganda",
        "cover-up", "they", "them", "the elites", "globalists",
        "big pharma", "big tech", "the establishment"
    }
    
    # Health misinformation patterns
    HEALTH_MISINFO = {
        "miracle cure", "doctors don't want", "natural cure they hide",
        "proven to cure", "heals everything", "100% effective",
        "pharmaceutical conspiracy", "toxic vaccine", "microchip",
        "5g causes", "radiation danger", "detox your body"
    }
    
    # Credibility boosters (legitimate sources often include)
    CREDIBILITY_SIGNALS = {
        "according to", "researchers found", "study published",
        "peer-reviewed", "experts say", "data shows", "evidence suggests",
        "university of", "journal of", "official statement",
        "fact-check", "verified", "confirmed by"
    }
    
    # Known unreliable domains (sample - would be larger in production)
    UNRELIABLE_DOMAINS = {
        "naturalnews.com", "infowars.com", "beforeitsnews.com",
        "worldnewsdailyreport.com", "yournewswire.com", "newspunch.com",
        "thegatewaypundit.com", "realfarmacy.com", "collective-evolution.com"
    }
    
    # Known reliable fact-checkers
    FACT_CHECK_DOMAINS = {
        "snopes.com", "politifact.com", "factcheck.org", "fullfact.org",
        "reuters.com/fact-check", "apnews.com/apf-factcheck"
    }
    
    def __init__(self):
        self.classification_history = []
    
    def classify(
        self,
        text: str,
        title: Optional[str] = None,
        source_url: Optional[str] = None,
        author: Optional[str] = None,
        engagement_metrics: Optional[Dict] = None
    ) -> ClassificationResult:
        """
        Classify content for potential misinformation.
        
        Args:
            text: Main content text
            title: Article/post title
            source_url: URL of the source
            author: Author name if available
            engagement_metrics: Dict with likes, shares, comments, etc.
        
        Returns:
            ClassificationResult with detailed analysis
        """
        full_text = f"{title or ''} {text}".lower()
        
        # Run all analyses
        linguistic = self._analyze_linguistics(full_text, title or "")
        source = self._analyze_source(source_url, author)
        content = self._analyze_content_structure(text, title or "")
        engagement = self._analyze_engagement(engagement_metrics)
        
        # Calculate aggregate scores
        fake_indicators = []
        credibility_indicators = []
        
        # Weight different signals
        fake_score = 0
        credibility_score = 50  # Start neutral
        
        # Linguistic analysis (weight: 30%)
        if linguistic["sensationalism_score"] > 0.3:
            fake_score += linguistic["sensationalism_score"] * 30
            fake_indicators.append(f"High sensationalism ({linguistic['sensational_count']} indicators)")
        
        if linguistic["conspiracy_score"] > 0.2:
            fake_score += linguistic["conspiracy_score"] * 40
            fake_indicators.append(f"Conspiracy language detected ({linguistic['conspiracy_count']} indicators)")
        
        if linguistic["health_misinfo_score"] > 0.2:
            fake_score += linguistic["health_misinfo_score"] * 35
            fake_indicators.append("Health misinformation patterns")
        
        if linguistic["credibility_signals"] > 3:
            credibility_score += min(linguistic["credibility_signals"] * 5, 20)
            credibility_indicators.append("Contains credibility signals")
        
        # Source analysis (weight: 30%)
        if source["is_unreliable"]:
            fake_score += 40
            fake_indicators.append(f"Known unreliable source: {source['domain']}")
        
        if source["is_fact_checker"]:
            credibility_score += 30
            credibility_indicators.append("Fact-checking organization")
        
        if source["domain_risk"] > 0:
            fake_score += source["domain_risk"]
            fake_indicators.append(source.get("domain_risk_reason", "Suspicious domain"))
        
        # Content structure (weight: 20%)
        if content["all_caps_ratio"] > 0.2:
            fake_score += 15
            fake_indicators.append("Excessive use of capital letters")
        
        if content["exclamation_ratio"] > 0.05:
            fake_score += 10
            fake_indicators.append("Excessive exclamation marks")
        
        if content["question_hooks"] > 2:
            fake_score += 10
            fake_indicators.append("Multiple rhetorical question hooks")
        
        # Engagement patterns (weight: 20%)
        if engagement.get("anomaly_detected"):
            fake_score += 20
            fake_indicators.append(engagement.get("anomaly_reason", "Suspicious engagement pattern"))
        
        # Normalize scores
        fake_score = min(fake_score, 100)
        credibility_score = max(0, min(credibility_score - (fake_score * 0.5), 100))
        
        # Determine if likely fake
        is_likely_fake = fake_score >= 40
        
        # Confidence based on number of signals
        total_signals = len(fake_indicators) + len(credibility_indicators)
        confidence = min(0.5 + (total_signals * 0.1), 0.95)
        
        # Risk level
        if fake_score >= 70:
            risk_level = "critical"
        elif fake_score >= 50:
            risk_level = "high"
        elif fake_score >= 30:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            fake_score, fake_indicators, source
        )
        
        result = ClassificationResult(
            is_likely_fake=is_likely_fake,
            confidence=confidence,
            fake_score=fake_score,
            credibility_score=credibility_score,
            risk_level=risk_level,
            indicators=fake_indicators + [f"✓ {i}" for i in credibility_indicators],
            linguistic_analysis=linguistic,
            source_analysis=source,
            recommendations=recommendations
        )
        
        # Log for analysis
        self.classification_history.append({
            "timestamp": datetime.utcnow().isoformat(),
            "hash": hashlib.md5(full_text[:500].encode()).hexdigest(),
            "fake_score": fake_score,
            "is_likely_fake": is_likely_fake
        })
        
        return result
    
    def _analyze_linguistics(self, text: str, title: str) -> Dict:
        """Analyze linguistic patterns."""
        words = text.split()
        word_count = len(words)
        
        if word_count == 0:
            return {
                "sensationalism_score": 0,
                "conspiracy_score": 0,
                "health_misinfo_score": 0,
                "credibility_signals": 0,
                "sensational_count": 0,
                "conspiracy_count": 0
            }
        
        # Count sensational words
        sensational_count = sum(1 for word in self.SENSATIONAL_WORDS if word in text)
        sensationalism_score = min(sensational_count / 5, 1.0)
        
        # Count conspiracy indicators
        conspiracy_count = sum(1 for phrase in self.CONSPIRACY_INDICATORS if phrase in text)
        conspiracy_score = min(conspiracy_count / 3, 1.0)
        
        # Count health misinformation
        health_count = sum(1 for phrase in self.HEALTH_MISINFO if phrase in text)
        health_misinfo_score = min(health_count / 2, 1.0)
        
        # Count credibility signals
        credibility_count = sum(1 for phrase in self.CREDIBILITY_SIGNALS if phrase in text)
        
        # Emotional intensity (exclamation marks, caps)
        exclamation_count = text.count('!')
        caps_words = sum(1 for w in words if w.isupper() and len(w) > 2)
        
        return {
            "sensationalism_score": sensationalism_score,
            "conspiracy_score": conspiracy_score,
            "health_misinfo_score": health_misinfo_score,
            "credibility_signals": credibility_count,
            "sensational_count": sensational_count,
            "conspiracy_count": conspiracy_count,
            "emotional_intensity": (exclamation_count + caps_words) / max(word_count, 1),
            "word_count": word_count
        }
    
    def _analyze_source(self, url: Optional[str], author: Optional[str]) -> Dict:
        """Analyze source credibility."""
        result = {
            "domain": None,
            "is_unreliable": False,
            "is_fact_checker": False,
            "domain_risk": 0,
            "domain_risk_reason": None,
            "author_analysis": None
        }
        
        if url:
            # Extract domain
            try:
                from urllib.parse import urlparse
                parsed = urlparse(url)
                domain = parsed.netloc.lower().replace("www.", "")
                result["domain"] = domain
                
                # Check against known lists
                if domain in self.UNRELIABLE_DOMAINS:
                    result["is_unreliable"] = True
                
                if any(fc in domain for fc in self.FACT_CHECK_DOMAINS):
                    result["is_fact_checker"] = True
                
                # Check for suspicious patterns
                if re.match(r'^\d+\.\d+\.\d+\.\d+', domain):
                    result["domain_risk"] = 20
                    result["domain_risk_reason"] = "IP address used instead of domain"
                
                # Check for typosquatting
                major_sites = ["google", "facebook", "twitter", "youtube", "instagram"]
                for site in major_sites:
                    if site in domain and f"{site}.com" != domain:
                        result["domain_risk"] = 25
                        result["domain_risk_reason"] = f"Possible {site} impersonation"
                
            except:
                pass
        
        if author:
            # Basic author analysis
            if author.lower() in ["anonymous", "admin", "staff", "editor"]:
                result["author_analysis"] = "Generic/anonymous author"
        
        return result
    
    def _analyze_content_structure(self, text: str, title: str) -> Dict:
        """Analyze content structure patterns."""
        # Caps ratio
        alpha_chars = [c for c in text if c.isalpha()]
        caps_ratio = sum(1 for c in alpha_chars if c.isupper()) / max(len(alpha_chars), 1)
        
        # Exclamation ratio
        exclamation_ratio = text.count('!') / max(len(text), 1)
        
        # Question hooks (clickbait pattern)
        question_hooks = len(re.findall(r'\?(?:\s|$)', title))
        
        # Numbered lists claiming authority ("10 reasons why...")
        numbered_claims = len(re.findall(r'\b\d+\s+(reasons?|ways?|things?|facts?|secrets?|tips?)\b', text.lower()))
        
        # Quote usage
        quote_count = text.count('"') // 2
        
        return {
            "all_caps_ratio": caps_ratio,
            "exclamation_ratio": exclamation_ratio,
            "question_hooks": question_hooks,
            "numbered_claims": numbered_claims,
            "quote_usage": quote_count,
            "text_length": len(text)
        }
    
    def _analyze_engagement(self, metrics: Optional[Dict]) -> Dict:
        """Analyze engagement patterns for anomalies."""
        if not metrics:
            return {"anomaly_detected": False}
        
        shares = metrics.get("shares", 0)
        likes = metrics.get("likes", 0)
        comments = metrics.get("comments", 0)
        views = metrics.get("views", 0)
        
        anomalies = []
        
        # Check for bot-like patterns
        if shares > 0 and likes > 0:
            share_like_ratio = shares / likes
            if share_like_ratio > 2:
                anomalies.append("Unusually high share-to-like ratio")
        
        # Check for engagement spikes
        if views > 0 and (likes + comments) / views > 0.5:
            anomalies.append("Unusually high engagement rate")
        
        # Check for comment-heavy posts (often controversial/fake)
        if likes > 0 and comments > likes:
            anomalies.append("More comments than likes (controversial content)")
        
        return {
            "anomaly_detected": len(anomalies) > 0,
            "anomaly_reason": "; ".join(anomalies) if anomalies else None,
            "metrics": metrics
        }
    
    def _generate_recommendations(
        self,
        fake_score: float,
        indicators: List[str],
        source: Dict
    ) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []
        
        if fake_score >= 50:
            recommendations.append("⚠️ Exercise caution - multiple misinformation indicators detected")
            recommendations.append("🔍 Cross-reference with established news sources")
            recommendations.append("✅ Check fact-checking websites (Snopes, PolitiFact, FactCheck.org)")
        
        if source.get("is_unreliable"):
            recommendations.append("🚫 This source has a history of publishing unreliable content")
        
        if any("conspiracy" in i.lower() for i in indicators):
            recommendations.append("📚 Research the claim using academic or scientific sources")
        
        if any("health" in i.lower() for i in indicators):
            recommendations.append("🏥 Consult official health organizations (WHO, CDC) for medical claims")
        
        if fake_score < 30:
            recommendations.append("✓ No major red flags detected, but always verify important claims")
        
        recommendations.append("💡 Consider the motivation behind the content")
        recommendations.append("🤔 Check if other reputable sources are reporting the same story")
        
        return recommendations[:5]  # Limit to top 5
    
    def batch_classify(self, items: List[Dict]) -> List[Dict]:
        """Classify multiple items."""
        results = []
        for item in items:
            result = self.classify(
                text=item.get("content", ""),
                title=item.get("title"),
                source_url=item.get("url"),
                author=item.get("author"),
                engagement_metrics=item.get("engagement")
            )
            results.append({
                "item": item,
                "classification": {
                    "is_likely_fake": result.is_likely_fake,
                    "confidence": result.confidence,
                    "fake_score": result.fake_score,
                    "credibility_score": result.credibility_score,
                    "risk_level": result.risk_level,
                    "indicators": result.indicators,
                    "recommendations": result.recommendations
                }
            })
        return results


# Singleton instance
_classifier = None

def get_classifier() -> FakeNewsClassifier:
    global _classifier
    if _classifier is None:
        _classifier = FakeNewsClassifier()
    return _classifier
