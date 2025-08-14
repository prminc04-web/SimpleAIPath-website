#!/usr/bin/env python3
"""
Automated Blog Posting Scheduler for SimpleAIPath
This script generates and publishes daily AI news content
"""

import os
import sys
import requests
import schedule
import time
from datetime import datetime, timedelta
import logging

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/home/ubuntu/simpleaipath-backend/logs/scheduler.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

# Configuration
API_BASE_URL = "http://localhost:5000/api/blog"
TOPICS = [
    "latest AI developments",
    "machine learning breakthroughs", 
    "AI applications in healthcare",
    "AI ethics and policy updates",
    "artificial general intelligence research",
    "AI tools and platforms",
    "computer vision advances",
    "natural language processing",
    "robotics and AI integration",
    "AI in business and enterprise"
]

CATEGORIES = [
    "AGI",
    "Applications", 
    "Industry Analysis",
    "AI Tools",
    "Ethics",
    "Research"
]

def generate_daily_digest():
    """Generate and publish daily AI news digest"""
    try:
        logger.info("Starting daily digest generation...")
        
        response = requests.post(f"{API_BASE_URL}/daily-digest")
        
        if response.status_code == 200:
            result = response.json()
            logger.info(f"Daily digest generated successfully: {result['post']['title']}")
            return True
        else:
            logger.error(f"Failed to generate daily digest: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"Error generating daily digest: {str(e)}")
        return False

def generate_topic_post():
    """Generate a post on a specific AI topic"""
    try:
        import random
        
        topic = random.choice(TOPICS)
        category = random.choice(CATEGORIES)
        
        logger.info(f"Generating post on topic: {topic} (Category: {category})")
        
        response = requests.post(f"{API_BASE_URL}/generate-post", json={
            "topic": topic,
            "category": category
        })
        
        if response.status_code == 200:
            result = response.json()
            logger.info(f"Topic post generated successfully: {result['post']['title']}")
            return True
        else:
            logger.error(f"Failed to generate topic post: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"Error generating topic post: {str(e)}")
        return False

def check_server_health():
    """Check if the Flask server is running"""
    try:
        response = requests.get(f"{API_BASE_URL}/posts?per_page=1")
        return response.status_code == 200
    except:
        return False

def daily_content_job():
    """Main job that runs daily to generate content"""
    logger.info("=== Starting daily content generation job ===")
    
    # Check if server is running
    if not check_server_health():
        logger.error("Flask server is not responding. Skipping content generation.")
        return
    
    # Generate daily digest (main content)
    digest_success = generate_daily_digest()
    
    # Generate additional topic-based post
    topic_success = generate_topic_post()
    
    if digest_success and topic_success:
        logger.info("Daily content generation completed successfully")
    elif digest_success:
        logger.warning("Daily digest generated, but topic post failed")
    elif topic_success:
        logger.warning("Topic post generated, but daily digest failed")
    else:
        logger.error("Both daily digest and topic post generation failed")
    
    logger.info("=== Daily content generation job completed ===")

def setup_scheduler():
    """Set up the scheduling for automated content generation"""
    # Schedule daily digest at 6:00 AM
    schedule.every().day.at("06:00").do(daily_content_job)
    
    # Schedule additional posts throughout the day
    schedule.every().day.at("12:00").do(generate_topic_post)
    schedule.every().day.at("18:00").do(generate_topic_post)
    
    logger.info("Scheduler configured:")
    logger.info("- Daily digest: 6:00 AM")
    logger.info("- Additional posts: 12:00 PM, 6:00 PM")

def run_scheduler():
    """Run the scheduler continuously"""
    setup_scheduler()
    
    logger.info("Starting automated blog posting scheduler...")
    logger.info("Press Ctrl+C to stop")
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    except KeyboardInterrupt:
        logger.info("Scheduler stopped by user")
    except Exception as e:
        logger.error(f"Scheduler error: {str(e)}")

def run_once():
    """Run content generation once (for testing)"""
    logger.info("Running content generation once...")
    daily_content_job()

if __name__ == "__main__":
    # Create logs directory if it doesn't exist
    os.makedirs('/home/ubuntu/simpleaipath-backend/logs', exist_ok=True)
    
    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        run_once()
    else:
        run_scheduler()

