/**
 * Monitoring API Service
 * Connects to the backend monitoring endpoints
 */

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * Fetch wrapper with error handling
 */
async function fetchAPI(endpoint, options = {}) {
  try {
    const response = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    });
    
    if (!response.ok) {
      throw new Error(`API Error: ${response.status}`);
    }
    
    return await response.json();
  } catch (error) {
    console.error(`API Error (${endpoint}):`, error);
    throw error;
  }
}

// ============================================
// GDELT - Global News Monitoring (FREE)
// ============================================

export const gdeltAPI = {
  /**
   * Search GDELT for news articles
   */
  async searchNews(query = 'misinformation', timespan = '24h', maxRecords = 25) {
    return fetchAPI(`/monitoring/gdelt/news?query=${encodeURIComponent(query)}&timespan=${timespan}&max_records=${maxRecords}`);
  },
  
  /**
   * Get misinformation-related news with classification
   */
  async getMisinfoNews(timespan = '24h', maxRecords = 50) {
    return fetchAPI(`/monitoring/gdelt/misinfo?timespan=${timespan}&max_records=${maxRecords}`);
  },
  
  /**
   * Get trending themes globally
   */
  async getTrendingThemes(timespan = '24h') {
    return fetchAPI(`/monitoring/gdelt/trending?timespan=${timespan}`);
  },
};

// ============================================
// RSS - Fact-Check & News Feeds (FREE)
// ============================================

export const rssAPI = {
  /**
   * Get all RSS feed articles
   */
  async getAllFeeds() {
    return fetchAPI('/monitoring/rss/all');
  },
  
  /**
   * Get recent fact-checks from major organizations
   */
  async getFactChecks(hours = 24) {
    return fetchAPI(`/monitoring/rss/fact-checks?hours=${hours}`);
  },
  
  /**
   * Get feeds by category
   */
  async getByCategory(category) {
    return fetchAPI(`/monitoring/rss/category/${category}`);
  },
  
  /**
   * Search RSS feeds for keywords
   */
  async search(keywords) {
    return fetchAPI('/monitoring/rss/search', {
      method: 'POST',
      body: JSON.stringify({ keywords }),
    });
  },
};

// ============================================
// Reddit Monitoring (FREE)
// ============================================

export const redditAPI = {
  /**
   * Get posts from misinformation-related subreddits
   */
  async getMisinfoContent(limit = 50) {
    return fetchAPI(`/monitoring/reddit/misinfo?limit=${limit}`);
  },
  
  /**
   * Get viral/trending posts
   */
  async getViralPosts(minScore = 1000, minComments = 100, limit = 25) {
    return fetchAPI(`/monitoring/reddit/viral?min_score=${minScore}&min_comments=${minComments}&limit=${limit}`);
  },
  
  /**
   * Search Reddit
   */
  async search(query, subreddit = null, timeFilter = 'day', limit = 25) {
    let url = `/monitoring/reddit/search?query=${encodeURIComponent(query)}&time_filter=${timeFilter}&limit=${limit}`;
    if (subreddit) url += `&subreddit=${subreddit}`;
    return fetchAPI(url);
  },
  
  /**
   * Get posts from a specific subreddit
   */
  async getSubreddit(subreddit, sort = 'hot', limit = 25) {
    return fetchAPI(`/monitoring/reddit/subreddit/${subreddit}?sort=${sort}&limit=${limit}`);
  },
};

// ============================================
// URL Threat Checking (FREE)
// ============================================

export const urlCheckAPI = {
  /**
   * Check a single URL for threats
   */
  async checkURL(url) {
    return fetchAPI('/monitoring/url/check', {
      method: 'POST',
      body: JSON.stringify({ url }),
    });
  },
  
  /**
   * Check multiple URLs
   */
  async bulkCheck(urls) {
    return fetchAPI('/monitoring/url/bulk-check', {
      method: 'POST',
      body: JSON.stringify({ urls }),
    });
  },
};

// ============================================
// Content Classification (FREE)
// ============================================

export const classifyAPI = {
  /**
   * Classify content for misinformation
   */
  async classify(text, title = null, sourceUrl = null, author = null) {
    return fetchAPI('/monitoring/classify', {
      method: 'POST',
      body: JSON.stringify({
        text,
        title,
        source_url: sourceUrl,
        author,
      }),
    });
  },
};

// ============================================
// Unified Search & Dashboard
// ============================================

export const monitoringAPI = {
  /**
   * Get monitoring service status
   */
  async getStatus() {
    return fetchAPI('/monitoring/status');
  },
  
  /**
   * Get dashboard data (aggregated)
   */
  async getDashboard() {
    return fetchAPI('/monitoring/dashboard');
  },
  
  /**
   * Unified search across all sources
   */
  async search(keywords, sources = ['gdelt', 'rss', 'reddit']) {
    return fetchAPI('/monitoring/search', {
      method: 'POST',
      body: JSON.stringify({ keywords, sources }),
    });
  },
  
  /**
   * Get collected background data
   */
  async getCollectedData(category, limit = 50) {
    return fetchAPI(`/monitoring/collected-data/${category}?limit=${limit}`);
  },
};

// Default export with all APIs
export default {
  gdelt: gdeltAPI,
  rss: rssAPI,
  reddit: redditAPI,
  urlCheck: urlCheckAPI,
  classify: classifyAPI,
  monitoring: monitoringAPI,
};
