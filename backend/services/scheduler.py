"""
Background Scheduler for SentinelGuard
Uses APScheduler for periodic monitoring tasks - FREE, no API required
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, List, Callable, Optional
from dataclasses import dataclass, field
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SentinelGuard.Scheduler")

@dataclass
class MonitoringTask:
    """Represents a scheduled monitoring task."""
    name: str
    func: Callable
    interval_seconds: int
    last_run: Optional[datetime] = None
    next_run: Optional[datetime] = None
    run_count: int = 0
    error_count: int = 0
    is_running: bool = False
    enabled: bool = True


class MonitoringScheduler:
    """
    Lightweight background scheduler for monitoring tasks.
    Uses asyncio for non-blocking execution.
    
    Features:
    - Periodic task execution
    - Error handling and retry logic
    - Task status tracking
    - Graceful shutdown
    """
    
    def __init__(self):
        self.tasks: Dict[str, MonitoringTask] = {}
        self.is_running = False
        self._stop_event = asyncio.Event()
        self.collected_data: Dict[str, List] = {
            "gdelt_articles": [],
            "rss_articles": [],
            "reddit_posts": [],
            "alerts": [],
            "analyzed_content": []
        }
        self.max_stored_items = 1000  # Per category
    
    def add_task(
        self,
        name: str,
        func: Callable,
        interval_seconds: int = 300,
        enabled: bool = True
    ):
        """Add a monitoring task."""
        self.tasks[name] = MonitoringTask(
            name=name,
            func=func,
            interval_seconds=interval_seconds,
            next_run=datetime.utcnow(),
            enabled=enabled
        )
        logger.info(f"Task added: {name} (interval: {interval_seconds}s)")
    
    def remove_task(self, name: str):
        """Remove a task."""
        if name in self.tasks:
            del self.tasks[name]
            logger.info(f"Task removed: {name}")
    
    def enable_task(self, name: str):
        """Enable a task."""
        if name in self.tasks:
            self.tasks[name].enabled = True
    
    def disable_task(self, name: str):
        """Disable a task."""
        if name in self.tasks:
            self.tasks[name].enabled = False
    
    async def run_task(self, task: MonitoringTask):
        """Execute a single task."""
        if task.is_running or not task.enabled:
            return
        
        task.is_running = True
        task.last_run = datetime.utcnow()
        
        try:
            logger.info(f"Running task: {task.name}")
            
            # Execute the task function
            if asyncio.iscoroutinefunction(task.func):
                result = await task.func()
            else:
                result = task.func()
            
            task.run_count += 1
            
            # Store results if any
            if result:
                await self._store_results(task.name, result)
            
            logger.info(f"Task completed: {task.name} (run #{task.run_count})")
            
        except Exception as e:
            task.error_count += 1
            logger.error(f"Task error: {task.name} - {e}")
        
        finally:
            task.is_running = False
            task.next_run = datetime.utcnow() + timedelta(seconds=task.interval_seconds)
    
    async def _store_results(self, task_name: str, results):
        """Store task results in memory."""
        if isinstance(results, list):
            category = self._get_category(task_name)
            if category in self.collected_data:
                self.collected_data[category].extend(results)
                # Trim to max size
                if len(self.collected_data[category]) > self.max_stored_items:
                    self.collected_data[category] = self.collected_data[category][-self.max_stored_items:]
    
    def _get_category(self, task_name: str) -> str:
        """Map task name to data category."""
        mapping = {
            "gdelt_monitor": "gdelt_articles",
            "rss_monitor": "rss_articles",
            "reddit_monitor": "reddit_posts",
            "alert_checker": "alerts",
            "content_analyzer": "analyzed_content"
        }
        return mapping.get(task_name, "alerts")
    
    async def start(self):
        """Start the scheduler."""
        self.is_running = True
        self._stop_event.clear()
        logger.info("Scheduler started")
        
        while not self._stop_event.is_set():
            now = datetime.utcnow()
            
            # Find tasks that need to run
            tasks_to_run = [
                task for task in self.tasks.values()
                if task.enabled and not task.is_running and task.next_run <= now
            ]
            
            # Run tasks concurrently
            if tasks_to_run:
                await asyncio.gather(
                    *[self.run_task(task) for task in tasks_to_run],
                    return_exceptions=True
                )
            
            # Sleep briefly before checking again
            await asyncio.sleep(1)
        
        self.is_running = False
        logger.info("Scheduler stopped")
    
    async def stop(self):
        """Stop the scheduler gracefully."""
        logger.info("Stopping scheduler...")
        self._stop_event.set()
        
        # Wait for running tasks to complete
        running_tasks = [t for t in self.tasks.values() if t.is_running]
        if running_tasks:
            logger.info(f"Waiting for {len(running_tasks)} running tasks...")
            await asyncio.sleep(5)  # Give tasks time to complete
    
    def get_status(self) -> Dict:
        """Get scheduler and task status."""
        return {
            "is_running": self.is_running,
            "task_count": len(self.tasks),
            "tasks": {
                name: {
                    "enabled": task.enabled,
                    "is_running": task.is_running,
                    "interval_seconds": task.interval_seconds,
                    "last_run": task.last_run.isoformat() if task.last_run else None,
                    "next_run": task.next_run.isoformat() if task.next_run else None,
                    "run_count": task.run_count,
                    "error_count": task.error_count
                }
                for name, task in self.tasks.items()
            },
            "collected_data_counts": {
                k: len(v) for k, v in self.collected_data.items()
            }
        }
    
    def get_collected_data(self, category: str, limit: int = 50) -> List:
        """Get collected data from a category."""
        data = self.collected_data.get(category, [])
        return data[-limit:]  # Return most recent


# Singleton instance
_scheduler = None

def get_scheduler() -> MonitoringScheduler:
    global _scheduler
    if _scheduler is None:
        _scheduler = MonitoringScheduler()
    return _scheduler


async def setup_default_tasks(scheduler: MonitoringScheduler):
    """Setup default monitoring tasks."""
    from .gdelt_monitor import get_gdelt_monitor
    from .rss_aggregator import get_rss_aggregator
    from .reddit_monitor import get_reddit_monitor
    from .fake_news_classifier import get_classifier
    
    gdelt = get_gdelt_monitor()
    rss = get_rss_aggregator()
    reddit = get_reddit_monitor()
    classifier = get_classifier()
    
    # GDELT monitoring (every 10 minutes)
    async def gdelt_task():
        articles = await gdelt.get_misinfo_news(timespan="1h", max_records=20)
        # Classify each article
        for article in articles:
            result = classifier.classify(
                text=article.get("content", ""),
                title=article.get("title", ""),
                source_url=article.get("url", "")
            )
            article["classification"] = {
                "fake_score": result.fake_score,
                "risk_level": result.risk_level,
                "is_likely_fake": result.is_likely_fake
            }
        return articles
    
    scheduler.add_task("gdelt_monitor", gdelt_task, interval_seconds=600)
    
    # RSS monitoring (every 5 minutes)
    async def rss_task():
        articles = await rss.get_fact_checks(hours=1)
        return articles[:20]
    
    scheduler.add_task("rss_monitor", rss_task, interval_seconds=300)
    
    # Reddit monitoring (every 15 minutes)
    def reddit_task():
        posts = reddit.get_misinfo_content(limit=20)
        # Analyze each post
        for post in posts:
            analysis = reddit.analyze_post_risk(post)
            post["risk_analysis"] = analysis
        return posts
    
    scheduler.add_task("reddit_monitor", reddit_task, interval_seconds=900)
    
    logger.info("Default monitoring tasks configured")


# Background task runner for FastAPI
async def start_background_scheduler():
    """Start the scheduler as a background task."""
    scheduler = get_scheduler()
    await setup_default_tasks(scheduler)
    await scheduler.start()
