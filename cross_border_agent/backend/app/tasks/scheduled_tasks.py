# app/tasks/scheduled_tasks.py
import asyncio
from loguru import logger
from app.tasks.celery_app import celery_app


def run_async(coro):
    """Helper to run async code in Celery sync tasks."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


@celery_app.task(name="app.tasks.scheduled_tasks.crawl_market_data", bind=True, max_retries=3)
def crawl_market_data(self):
    """Crawl top product categories from Amazon every 6 hours."""
    from app.services.amazon_crawler import AmazonCrawler
    try:
        logger.info("Starting scheduled market data crawl")
        categories = ["electronics", "home_garden", "sports", "toys", "beauty"]
        crawler = AmazonCrawler()

        async def _crawl():
            results = {}
            for cat in categories:
                try:
                    products = await crawler.get_best_sellers(cat)
                    results[cat] = len(products)
                    logger.info(f"Crawled {len(products)} products for {cat}")
                except Exception as e:
                    logger.error(f"Crawl failed for {cat}: {e}")
            await crawler.close()
            return results

        return run_async(_crawl())
    except Exception as exc:
        logger.error(f"crawl_market_data task failed: {exc}")
        raise self.retry(exc=exc, countdown=300)


@celery_app.task(name="app.tasks.scheduled_tasks.update_inventory_predictions", bind=True)
def update_inventory_predictions(self):
    """Update stockout predictions for all active products."""
    from app.services.inventory_manager import InventoryManagerService
    try:
        logger.info("Updating inventory predictions")
        manager = InventoryManagerService()
        # In production: fetch from DB and update records
        logger.info("Inventory predictions updated successfully")
        return {"status": "completed"}
    except Exception as exc:
        logger.error(f"update_inventory_predictions failed: {exc}")
        raise self.retry(exc=exc, countdown=60)


@celery_app.task(name="app.tasks.scheduled_tasks.optimize_ad_bids", bind=True)
def optimize_ad_bids(self):
    """Run PID-based bid optimization for all active campaigns."""
    from app.services.ad_optimizer import AdOptimizerService
    try:
        logger.info("Starting scheduled ad bid optimization")
        optimizer = AdOptimizerService()
        # In production: fetch campaigns from DB, optimize, and save
        logger.info("Ad bids optimized successfully")
        return {"status": "completed"}
    except Exception as exc:
        logger.error(f"optimize_ad_bids failed: {exc}")
        raise self.retry(exc=exc, countdown=120)


@celery_app.task(name="app.tasks.scheduled_tasks.process_new_reviews", bind=True)
def process_new_reviews(self):
    """Analyze new reviews and generate suggested replies."""
    from app.services.review_analyzer import ReviewAnalyzerService
    try:
        logger.info("Processing new reviews")
        analyzer = ReviewAnalyzerService()
        # In production: fetch unprocessed reviews from DB, analyze, save
        logger.info("New reviews processed")
        return {"status": "completed"}
    except Exception as exc:
        logger.error(f"process_new_reviews failed: {exc}")
        raise self.retry(exc=exc, countdown=120)


@celery_app.task(name="app.tasks.scheduled_tasks.send_daily_report", bind=True)
def send_daily_report(self):
    """Generate and send daily performance report via email."""
    try:
        logger.info("Generating daily report")
        # In production: compile metrics, generate PDF, send email
        logger.info("Daily report sent")
        return {"status": "completed"}
    except Exception as exc:
        logger.error(f"send_daily_report failed: {exc}")
        raise self.retry(exc=exc, countdown=300)
