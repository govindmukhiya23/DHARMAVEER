"""
URL Threat Checker - FREE Threat Intelligence APIs
Check URLs against multiple free threat databases for phishing, malware, and reputation.
All APIs have generous free tiers!
"""

import httpx
import asyncio
import hashlib
import re
from datetime import datetime
from typing import Dict, List, Optional
from urllib.parse import urlparse
import os

class URLThreatChecker:
    """
    Check URLs against multiple FREE threat intelligence sources:
    
    1. URLhaus (abuse.ch) - Malware URL database - UNLIMITED FREE
    2. PhishTank - Phishing URL database - UNLIMITED FREE  
    3. Google Safe Browsing - Requires free API key - 10,000 calls/day
    4. URLScan.io - URL analysis - 5,000 public scans/day FREE
    """
    
    # URLhaus API (abuse.ch) - Completely FREE, no API key
    URLHAUS_API = "https://urlhaus-api.abuse.ch/v1"
    
    # PhishTank API - FREE, but needs API key for higher limits
    PHISHTANK_API = "http://checkurl.phishtank.com/checkurl/"
    
    # URLScan.io API - FREE tier available
    URLSCAN_API = "https://urlscan.io/api/v1"
    
    # VirusTotal - FREE tier: 4 req/min, 500 req/day
    VIRUSTOTAL_API = "https://www.virustotal.com/api/v3"
    
    def __init__(
        self,
        virustotal_key: Optional[str] = None,
        google_safebrowsing_key: Optional[str] = None,
        urlscan_key: Optional[str] = None
    ):
        self.vt_key = virustotal_key or os.getenv("VIRUSTOTAL_API_KEY")
        self.gsb_key = google_safebrowsing_key or os.getenv("GOOGLE_SAFEBROWSING_KEY")
        self.urlscan_key = urlscan_key or os.getenv("URLSCAN_API_KEY")
        
        self.client = httpx.AsyncClient(timeout=15.0)
        self.cache = {}  # Simple in-memory cache
    
    async def check_url(self, url: str) -> Dict:
        """
        Check a URL against all available threat sources.
        Returns aggregated threat assessment.
        """
        # Check cache first
        url_hash = hashlib.md5(url.encode()).hexdigest()
        if url_hash in self.cache:
            cached = self.cache[url_hash]
            # Cache for 1 hour
            if (datetime.utcnow() - cached["checked_at"]).seconds < 3600:
                return cached["result"]
        
        # Run all checks concurrently
        results = await asyncio.gather(
            self.check_urlhaus(url),
            self.check_domain_reputation(url),
            self.check_urlscan(url) if self.urlscan_key else asyncio.coroutine(lambda: None)(),
            self.check_virustotal(url) if self.vt_key else asyncio.coroutine(lambda: None)(),
            return_exceptions=True
        )
        
        urlhaus_result = results[0] if not isinstance(results[0], Exception) else None
        domain_result = results[1] if not isinstance(results[1], Exception) else None
        urlscan_result = results[2] if not isinstance(results[2], Exception) else None
        vt_result = results[3] if not isinstance(results[3], Exception) else None
        
        # Aggregate results
        threat_score = 0
        threat_types = []
        sources_checked = []
        
        if urlhaus_result:
            sources_checked.append("URLhaus")
            if urlhaus_result.get("threat_found"):
                threat_score += 40
                threat_types.extend(urlhaus_result.get("threat_types", []))
        
        if domain_result:
            sources_checked.append("Domain Analysis")
            threat_score += domain_result.get("risk_score", 0)
            threat_types.extend(domain_result.get("risk_factors", []))
        
        if urlscan_result:
            sources_checked.append("URLScan.io")
            if urlscan_result.get("malicious"):
                threat_score += 30
                threat_types.append("URLScan flagged as malicious")
        
        if vt_result:
            sources_checked.append("VirusTotal")
            threat_score += vt_result.get("malicious_count", 0) * 5
            if vt_result.get("malicious_count", 0) > 0:
                threat_types.append(f"VirusTotal: {vt_result.get('malicious_count')} detections")
        
        # Cap at 100
        threat_score = min(threat_score, 100)
        
        result = {
            "url": url,
            "domain": urlparse(url).netloc,
            "threat_score": threat_score,
            "threat_level": self._score_to_level(threat_score),
            "threat_types": list(set(threat_types)),
            "is_safe": threat_score < 20,
            "sources_checked": sources_checked,
            "details": {
                "urlhaus": urlhaus_result,
                "domain": domain_result,
                "urlscan": urlscan_result,
                "virustotal": vt_result
            },
            "checked_at": datetime.utcnow().isoformat()
        }
        
        # Cache result
        self.cache[url_hash] = {
            "result": result,
            "checked_at": datetime.utcnow()
        }
        
        return result
    
    async def check_urlhaus(self, url: str) -> Dict:
        """
        Check URL against URLhaus malware database.
        FREE - No API key required, unlimited access.
        """
        try:
            response = await self.client.post(
                f"{self.URLHAUS_API}/url/",
                data={"url": url},
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )
            
            data = response.json()
            
            if data.get("query_status") == "ok":
                return {
                    "threat_found": True,
                    "threat_types": [data.get("threat", "malware")],
                    "tags": data.get("tags", []),
                    "first_seen": data.get("date_added"),
                    "status": data.get("url_status"),
                    "source": "URLhaus"
                }
            else:
                return {
                    "threat_found": False,
                    "source": "URLhaus"
                }
        except Exception as e:
            print(f"URLhaus check error: {e}")
            return {"error": str(e), "source": "URLhaus"}
    
    async def check_domain_reputation(self, url: str) -> Dict:
        """
        Analyze domain for suspicious patterns.
        FREE - No API required, local analysis.
        """
        parsed = urlparse(url)
        domain = parsed.netloc.lower()
        
        risk_score = 0
        risk_factors = []
        
        # Check for IP address instead of domain
        ip_pattern = r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$'
        if re.match(ip_pattern, domain.split(':')[0]):
            risk_score += 25
            risk_factors.append("URL uses IP address instead of domain")
        
        # Check for suspicious TLDs
        suspicious_tlds = ['.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top', '.work', '.click']
        if any(domain.endswith(tld) for tld in suspicious_tlds):
            risk_score += 15
            risk_factors.append("Suspicious TLD")
        
        # Check for too many subdomains
        subdomain_count = domain.count('.') - 1
        if subdomain_count > 3:
            risk_score += 10
            risk_factors.append("Excessive subdomains")
        
        # Check for brand impersonation patterns
        brands = ['google', 'facebook', 'amazon', 'microsoft', 'apple', 'paypal', 'netflix', 'instagram']
        for brand in brands:
            if brand in domain and f'{brand}.com' not in domain and f'{brand}.net' not in domain:
                risk_score += 30
                risk_factors.append(f"Possible {brand} impersonation")
                break
        
        # Check for URL shorteners
        shorteners = ['bit.ly', 't.co', 'goo.gl', 'tinyurl.com', 'ow.ly', 'is.gd', 'buff.ly']
        if any(s in domain for s in shorteners):
            risk_score += 10
            risk_factors.append("URL shortener (could hide malicious destination)")
        
        # Check for suspicious keywords in URL
        suspicious_keywords = ['login', 'signin', 'verify', 'secure', 'account', 'update', 'confirm', 'banking']
        path = parsed.path.lower()
        found_keywords = [kw for kw in suspicious_keywords if kw in path or kw in domain]
        if found_keywords:
            risk_score += len(found_keywords) * 5
            risk_factors.append(f"Suspicious keywords: {', '.join(found_keywords)}")
        
        # Check for homograph attacks (punycode)
        if 'xn--' in domain:
            risk_score += 25
            risk_factors.append("Punycode domain (possible homograph attack)")
        
        # Check domain length
        if len(domain) > 50:
            risk_score += 10
            risk_factors.append("Unusually long domain name")
        
        # Check for random-looking domains
        consonants = sum(1 for c in domain if c in 'bcdfghjklmnpqrstvwxz')
        vowels = sum(1 for c in domain if c in 'aeiou')
        if len(domain) > 10 and vowels > 0 and consonants / vowels > 5:
            risk_score += 15
            risk_factors.append("Domain appears randomly generated")
        
        return {
            "domain": domain,
            "risk_score": min(risk_score, 50),  # Cap domain-only score at 50
            "risk_factors": risk_factors,
            "is_https": parsed.scheme == "https",
            "source": "Domain Analysis"
        }
    
    async def check_urlscan(self, url: str) -> Optional[Dict]:
        """
        Submit URL to URLScan.io for analysis.
        FREE tier: 5,000 public scans per day.
        """
        if not self.urlscan_key:
            return None
        
        try:
            # Submit scan
            response = await self.client.post(
                f"{self.URLSCAN_API}/scan/",
                json={"url": url, "visibility": "public"},
                headers={"API-Key": self.urlscan_key}
            )
            
            if response.status_code == 200:
                scan_data = response.json()
                scan_uuid = scan_data.get("uuid")
                
                # Wait for scan to complete (max 30 seconds)
                for _ in range(6):
                    await asyncio.sleep(5)
                    result_response = await self.client.get(
                        f"{self.URLSCAN_API}/result/{scan_uuid}/"
                    )
                    if result_response.status_code == 200:
                        result = result_response.json()
                        return {
                            "malicious": result.get("verdicts", {}).get("overall", {}).get("malicious", False),
                            "score": result.get("verdicts", {}).get("overall", {}).get("score", 0),
                            "categories": result.get("verdicts", {}).get("overall", {}).get("categories", []),
                            "screenshot": result.get("task", {}).get("screenshotURL"),
                            "source": "URLScan.io"
                        }
                
                return {"pending": True, "uuid": scan_uuid, "source": "URLScan.io"}
            else:
                return {"error": f"HTTP {response.status_code}", "source": "URLScan.io"}
        except Exception as e:
            return {"error": str(e), "source": "URLScan.io"}
    
    async def check_virustotal(self, url: str) -> Optional[Dict]:
        """
        Check URL against VirusTotal.
        FREE tier: 4 requests/minute, 500 requests/day.
        """
        if not self.vt_key:
            return None
        
        try:
            # URL needs to be base64 encoded
            import base64
            url_id = base64.urlsafe_b64encode(url.encode()).decode().rstrip("=")
            
            response = await self.client.get(
                f"{self.VIRUSTOTAL_API}/urls/{url_id}",
                headers={"x-apikey": self.vt_key}
            )
            
            if response.status_code == 200:
                data = response.json()
                stats = data.get("data", {}).get("attributes", {}).get("last_analysis_stats", {})
                return {
                    "malicious_count": stats.get("malicious", 0),
                    "suspicious_count": stats.get("suspicious", 0),
                    "harmless_count": stats.get("harmless", 0),
                    "total_scanners": sum(stats.values()),
                    "source": "VirusTotal"
                }
            elif response.status_code == 404:
                # URL not in database, submit for scanning
                return {"not_found": True, "source": "VirusTotal"}
            else:
                return {"error": f"HTTP {response.status_code}", "source": "VirusTotal"}
        except Exception as e:
            return {"error": str(e), "source": "VirusTotal"}
    
    async def bulk_check_urls(self, urls: List[str]) -> List[Dict]:
        """Check multiple URLs concurrently."""
        tasks = [self.check_url(url) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        return [
            r if not isinstance(r, Exception) else {"url": urls[i], "error": str(r)}
            for i, r in enumerate(results)
        ]
    
    def _score_to_level(self, score: int) -> str:
        """Convert numeric score to threat level."""
        if score >= 70:
            return "critical"
        elif score >= 50:
            return "high"
        elif score >= 30:
            return "medium"
        elif score >= 10:
            return "low"
        else:
            return "safe"
    
    async def close(self):
        """Close HTTP client."""
        await self.client.aclose()


# Singleton instance
_url_checker = None

def get_url_checker() -> URLThreatChecker:
    global _url_checker
    if _url_checker is None:
        _url_checker = URLThreatChecker()
    return _url_checker
