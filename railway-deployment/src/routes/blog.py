from flask import Blueprint, request, jsonify
from src.models.blog import db, BlogPost, NewsSource
from datetime import datetime, timedelta
import json
import requests
import openai
import os
from urllib.parse import urlparse
import re

blog_bp = Blueprint('blog', __name__)

# Configure OpenAI
openai.api_key = os.getenv('OPENAI_API_KEY')
openai.api_base = os.getenv('OPENAI_API_BASE')

@blog_bp.route('/posts', methods=['GET'])
def get_posts():
    """Get all blog posts with pagination and filtering"""
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        category = request.args.get('category')
        featured = request.args.get('featured', type=bool)
        
        query = BlogPost.query.filter_by(is_published=True)
        
        if category:
            query = query.filter_by(category=category)
        
        if featured is not None:
            query = query.filter_by(is_featured=featured)
        
        posts = query.order_by(BlogPost.published_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
        
        return jsonify({
            'posts': [post.to_dict() for post in posts.items],
            'total': posts.total,
            'pages': posts.pages,
            'current_page': page,
            'has_next': posts.has_next,
            'has_prev': posts.has_prev
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@blog_bp.route('/posts/<slug>', methods=['GET'])
def get_post(slug):
    """Get a single blog post by slug"""
    try:
        post = BlogPost.query.filter_by(slug=slug, is_published=True).first()
        if not post:
            return jsonify({'error': 'Post not found'}), 404
        
        return jsonify(post.to_dict())
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@blog_bp.route('/generate-post', methods=['POST'])
def generate_post():
    """Generate a new blog post using AI"""
    try:
        data = request.get_json()
        topic = data.get('topic', 'latest AI developments')
        category = data.get('category', 'AI News')
        
        # Generate blog post content using OpenAI
        post_data = generate_ai_blog_post(topic, category)
        
        # Create new blog post
        post = BlogPost(
            title=post_data['title'],
            slug=BlogPost.create_slug(post_data['title']),
            content=post_data['content'],
            excerpt=post_data['excerpt'],
            category=category,
            tags=json.dumps(post_data.get('tags', [])),
            source_urls=json.dumps(post_data.get('sources', []))
        )
        
        db.session.add(post)
        db.session.commit()
        
        return jsonify({
            'message': 'Blog post generated successfully',
            'post': post.to_dict()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@blog_bp.route('/daily-digest', methods=['POST'])
def generate_daily_digest():
    """Generate daily AI news digest"""
    try:
        # Fetch latest AI news from multiple sources
        news_data = fetch_ai_news()
        
        # Generate comprehensive blog post
        digest_data = generate_daily_ai_digest(news_data)
        
        # Create blog post
        post = BlogPost(
            title=digest_data['title'],
            slug=BlogPost.create_slug(digest_data['title']),
            content=digest_data['content'],
            excerpt=digest_data['excerpt'],
            category='Daily Digest',
            is_featured=True,
            tags=json.dumps(['daily digest', 'ai news', 'summary']),
            source_urls=json.dumps(digest_data.get('sources', []))
        )
        
        db.session.add(post)
        db.session.commit()
        
        return jsonify({
            'message': 'Daily digest generated successfully',
            'post': post.to_dict()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@blog_bp.route('/categories', methods=['GET'])
def get_categories():
    """Get all available categories"""
    try:
        categories = db.session.query(BlogPost.category).distinct().all()
        return jsonify([cat[0] for cat in categories])
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def fetch_ai_news():
    """Fetch latest AI news from various sources"""
    news_items = []
    
    # AI news sources
    sources = [
        {
            'name': 'AI News',
            'url': 'https://www.artificialintelligence-news.com/',
            'rss': 'https://www.artificialintelligence-news.com/feed/'
        },
        {
            'name': 'TechCrunch AI',
            'url': 'https://techcrunch.com/category/artificial-intelligence/',
        },
        {
            'name': 'MIT Technology Review AI',
            'url': 'https://www.technologyreview.com/topic/artificial-intelligence/',
        }
    ]
    
    # For demo purposes, return sample news data
    # In production, this would fetch real news from APIs or RSS feeds
    sample_news = [
        {
            'title': 'OpenAI Releases GPT-5 with Revolutionary Capabilities',
            'summary': 'The latest language model shows unprecedented reasoning abilities and multimodal understanding.',
            'source': 'AI News',
            'url': 'https://example.com/gpt5-release',
            'published': datetime.now().isoformat()
        },
        {
            'title': 'Google Announces Quantum AI Breakthrough',
            'summary': 'New quantum computing advances could accelerate AI research significantly.',
            'source': 'TechCrunch',
            'url': 'https://example.com/quantum-ai',
            'published': datetime.now().isoformat()
        },
        {
            'title': 'AI Ethics Framework Released by Global Consortium',
            'summary': 'International standards for responsible AI development and deployment.',
            'source': 'MIT Technology Review',
            'url': 'https://example.com/ai-ethics',
            'published': datetime.now().isoformat()
        }
    ]
    
    return sample_news

def generate_ai_blog_post(topic, category):
    """Generate blog post content using OpenAI"""
    try:
        prompt = f"""
        Write a comprehensive, engaging blog post about {topic} in the {category} category.
        
        Requirements:
        - 500-1000 words
        - Professional, informative tone
        - Include practical insights and implications
        - Structure with clear headings and sections
        - Write in markdown format
        - Include an engaging title and excerpt
        
        Format your response as JSON with the following structure:
        {{
            "title": "Engaging title here",
            "excerpt": "Brief 2-3 sentence summary",
            "content": "Full markdown content here",
            "tags": ["tag1", "tag2", "tag3"]
        }}
        """
        
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are an expert AI journalist writing for SimpleAIPath, a leading AI news website."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=2000,
            temperature=0.7
        )
        
        content = response.choices[0].message.content
        
        # Parse JSON response
        try:
            post_data = json.loads(content)
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            post_data = {
                "title": f"Latest Developments in {topic}",
                "excerpt": f"Exploring the latest trends and breakthroughs in {topic} and their impact on the AI industry.",
                "content": content,
                "tags": [category.lower(), "ai", "technology"]
            }
        
        return post_data
    
    except Exception as e:
        # Fallback content if OpenAI fails
        return {
            "title": f"AI Update: {topic}",
            "excerpt": f"Stay informed about the latest developments in {topic} and their implications for the future of artificial intelligence.",
            "content": f"# AI Update: {topic}\n\nThe field of artificial intelligence continues to evolve rapidly, with new developments in {topic} shaping the future of technology. This article explores the latest trends, breakthroughs, and their potential impact on various industries.\n\n## Key Developments\n\nRecent advances in {topic} have demonstrated significant progress in AI capabilities. These developments are particularly noteworthy for their potential to transform how we approach complex problems and create innovative solutions.\n\n## Industry Impact\n\nThe implications of these advances extend across multiple sectors, from healthcare and finance to education and entertainment. Organizations are increasingly recognizing the importance of staying current with AI developments to maintain competitive advantages.\n\n## Looking Forward\n\nAs we continue to witness rapid progress in AI technology, it's essential to stay informed about these developments and their potential applications. The future of AI promises even more exciting breakthroughs that will continue to reshape our world.",
            "tags": [category.lower(), "ai", "technology", "innovation"]
        }

def generate_daily_ai_digest(news_data):
    """Generate daily AI news digest from collected news"""
    try:
        # Prepare news summary for AI processing
        news_summary = "\n".join([
            f"- {item['title']}: {item['summary']}"
            for item in news_data[:5]  # Use top 5 news items
        ])
        
        prompt = f"""
        Create a comprehensive daily AI news digest based on these news items:
        
        {news_summary}
        
        Requirements:
        - 800-1000 words
        - Professional, engaging tone
        - Synthesize the news into coherent themes
        - Provide analysis and context
        - Include implications for the AI industry
        - Structure with clear sections
        - Write in markdown format
        
        Format as JSON:
        {{
            "title": "Daily AI Digest - [Date]",
            "excerpt": "Today's top AI developments and their implications",
            "content": "Full markdown content"
        }}
        """
        
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are an expert AI journalist creating daily news digests for SimpleAIPath."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=2500,
            temperature=0.7
        )
        
        content = response.choices[0].message.content
        
        try:
            digest_data = json.loads(content)
        except json.JSONDecodeError:
            # Fallback
            today = datetime.now().strftime("%B %d, %Y")
            digest_data = {
                "title": f"Daily AI Digest - {today}",
                "excerpt": "Today's most important AI developments and their implications for the future of technology.",
                "content": content
            }
        
        # Add source URLs
        digest_data['sources'] = [item['url'] for item in news_data]
        
        return digest_data
    
    except Exception as e:
        # Fallback content
        today = datetime.now().strftime("%B %d, %Y")
        return {
            "title": f"Daily AI Digest - {today}",
            "excerpt": "Today's most important AI developments and their implications for the future of technology.",
            "content": f"# Daily AI Digest - {today}\n\nToday's AI landscape continues to evolve with significant developments across multiple domains. From breakthrough research to practical applications, the field of artificial intelligence is advancing at an unprecedented pace.\n\n## Key Highlights\n\nThe AI industry has seen remarkable progress in recent developments, with new technologies and applications emerging that promise to transform various sectors. These advances demonstrate the growing maturity and practical value of AI systems.\n\n## Industry Analysis\n\nAs AI technology becomes more sophisticated and accessible, organizations across industries are finding new ways to leverage these capabilities. The implications extend far beyond technology companies, affecting healthcare, finance, education, and many other sectors.\n\n## Looking Ahead\n\nThe rapid pace of AI development suggests that we can expect continued innovation and breakthrough discoveries. Staying informed about these developments is crucial for understanding the future direction of technology and its impact on society.",
            "sources": [item['url'] for item in news_data]
        }

