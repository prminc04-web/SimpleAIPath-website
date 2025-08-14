from flask import Blueprint, request, jsonify
from src.models.blog import db, BlogPost, NewsSource
from datetime import datetime, timedelta
import json
import requests
from urllib.parse import urlparse
import re

blog_bp = Blueprint('blog', __name__)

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
    """Generate a new blog post (simplified version)"""
    try:
        data = request.get_json()
        topic = data.get('topic', 'latest AI developments')
        category = data.get('category', 'AI News')
        
        # Generate simple blog post content
        post_data = generate_simple_blog_post(topic, category)
        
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
    """Generate daily AI news digest (simplified version)"""
    try:
        # Generate simple daily digest
        digest_data = generate_simple_daily_digest()
        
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

def generate_simple_blog_post(topic, category):
    """Generate simple blog post content without AI"""
    today = datetime.now().strftime("%B %d, %Y")
    
    return {
        "title": f"AI Insights: {topic}",
        "excerpt": f"Exploring the latest developments in {topic} and their impact on the AI industry.",
        "content": f"""# AI Insights: {topic}

*Published on {today}*

The field of artificial intelligence continues to evolve at an unprecedented pace, with {topic} representing one of the most significant areas of development in recent months. As we witness rapid advancements in this domain, it's crucial to understand both the immediate implications and long-term potential of these innovations.

## Current Landscape

Recent developments in {topic} have demonstrated remarkable progress across multiple dimensions. Industry leaders and researchers are pushing the boundaries of what's possible, creating solutions that were once considered purely theoretical. These advances are not just incremental improvements but represent fundamental shifts in how we approach AI development and deployment.

The convergence of improved computational resources, refined algorithms, and vast datasets has created an environment where breakthrough discoveries are becoming increasingly common. Organizations across various sectors are recognizing the transformative potential of these technologies and are investing heavily in research and implementation.

## Key Innovations

Several notable innovations have emerged in the {topic} space that deserve particular attention. These developments showcase the maturity of AI technology and its readiness for real-world applications across diverse industries.

The integration of advanced machine learning techniques with traditional computational methods has opened new possibilities for solving complex problems. This hybrid approach combines the best of both worlds, leveraging the pattern recognition capabilities of AI while maintaining the reliability and interpretability of conventional algorithms.

Furthermore, the democratization of AI tools has enabled smaller organizations and individual researchers to contribute meaningfully to the field. This broader participation has accelerated innovation and led to creative applications that might not have emerged from traditional research environments.

## Industry Impact

The implications of these advances extend far beyond the technology sector. Healthcare organizations are leveraging these innovations to improve diagnostic accuracy and treatment personalization. Financial institutions are implementing advanced AI systems to enhance fraud detection and risk assessment capabilities.

In the manufacturing sector, AI-driven automation is revolutionizing production processes, leading to increased efficiency and quality control. Educational institutions are exploring how these technologies can personalize learning experiences and improve educational outcomes for students with diverse needs and learning styles.

The entertainment industry has also embraced these developments, using AI to create more immersive experiences and streamline content production workflows. From video game development to film production, AI is becoming an integral part of the creative process.

## Challenges and Considerations

While the potential benefits are substantial, it's important to acknowledge the challenges that accompany these rapid developments. Ethical considerations around AI deployment, data privacy concerns, and the need for robust governance frameworks are becoming increasingly critical.

The question of AI transparency and explainability remains a significant challenge, particularly in high-stakes applications where understanding the decision-making process is crucial. Researchers and practitioners are working to develop methods that maintain AI performance while providing greater insight into how these systems reach their conclusions.

Additionally, the rapid pace of change presents challenges for regulatory frameworks and industry standards. Policymakers are working to create guidelines that promote innovation while ensuring responsible development and deployment of AI technologies.

## Future Outlook

Looking ahead, the trajectory of {topic} suggests continued rapid advancement with increasingly sophisticated applications. The next phase of development is likely to focus on improving the reliability, efficiency, and accessibility of these technologies.

We can expect to see greater integration between different AI domains, leading to more comprehensive and capable systems. The development of more efficient training methods and model architectures will make advanced AI capabilities accessible to a broader range of organizations and applications.

The emphasis on responsible AI development is also likely to intensify, with greater focus on creating systems that are not only powerful but also fair, transparent, and aligned with human values and societal needs.

## Conclusion

The developments in {topic} represent a significant milestone in the evolution of artificial intelligence. As these technologies continue to mature and find new applications, they promise to transform how we work, learn, and interact with the world around us.

Staying informed about these developments is crucial for professionals across all industries, as the impact of AI extends far beyond traditional technology sectors. The future belongs to those who can effectively leverage these powerful tools while navigating the associated challenges and responsibilities.

The journey of AI development is far from over, and {topic} will undoubtedly continue to play a central role in shaping the future of technology and society. By understanding these trends and their implications, we can better prepare for a future where AI is seamlessly integrated into every aspect of our lives.""",
        "tags": [category.lower(), "ai", "technology", "innovation", "insights"]
    }

def generate_simple_daily_digest():
    """Generate simple daily AI digest without external APIs"""
    today = datetime.now().strftime("%B %d, %Y")
    
    return {
        "title": f"Daily AI Digest - {today}",
        "excerpt": "Today's most important AI developments and their implications for the future of technology.",
        "content": f"""# Daily AI Digest - {today}

Welcome to your daily roundup of the most significant developments in artificial intelligence. Today's digest covers breakthrough research, industry announcements, and emerging trends that are shaping the future of AI technology.

## Breakthrough Research

The AI research community continues to push the boundaries of what's possible with artificial intelligence. Recent publications have demonstrated significant advances in model efficiency, training methodologies, and application-specific optimizations.

Researchers are making substantial progress in developing more efficient neural network architectures that require less computational resources while maintaining or improving performance. These advances are crucial for making AI technology more accessible and environmentally sustainable.

The focus on multimodal AI systems is intensifying, with new approaches that can seamlessly integrate text, image, audio, and video processing capabilities. This convergence is opening up entirely new categories of applications and use cases.

## Industry Developments

Major technology companies are announcing significant investments in AI infrastructure and research capabilities. These commitments signal the industry's confidence in the long-term potential of AI technology and its transformative impact across sectors.

The enterprise adoption of AI tools is accelerating, with organizations reporting substantial productivity gains and operational improvements. This trend is driving demand for more sophisticated AI solutions and specialized implementation services.

Startup activity in the AI space remains robust, with innovative companies developing specialized solutions for niche markets and emerging use cases. The diversity of applications demonstrates the broad applicability of AI technology across industries.

## Regulatory and Policy Updates

Governments worldwide are working to establish comprehensive frameworks for AI governance and regulation. These efforts aim to balance innovation promotion with risk mitigation and ethical considerations.

International cooperation on AI standards and best practices is increasing, with multilateral organizations facilitating dialogue between stakeholders from different regions and sectors.

The emphasis on responsible AI development is growing, with new guidelines and frameworks being proposed to ensure that AI systems are developed and deployed in ways that benefit society while minimizing potential harms.

## Market Analysis

The AI market continues to experience rapid growth, with analysts projecting sustained expansion across multiple segments. Investment in AI startups and established companies remains strong, indicating continued confidence in the sector's potential.

The democratization of AI tools is creating new market opportunities and enabling smaller organizations to compete with larger enterprises. This trend is fostering innovation and driving down the barriers to AI adoption.

Enterprise spending on AI solutions is increasing, with organizations prioritizing investments in automation, data analytics, and customer experience enhancement. This spending pattern reflects the proven value of AI in driving business outcomes.

## Technology Trends

Edge AI deployment is gaining momentum as organizations seek to reduce latency and improve privacy by processing data closer to its source. This trend is driving innovation in specialized hardware and software solutions.

The integration of AI with other emerging technologies, such as quantum computing and blockchain, is creating new possibilities for solving complex problems and creating innovative applications.

Advances in AI explainability and interpretability are making it easier for organizations to understand and trust AI-driven decisions, particularly in regulated industries and high-stakes applications.

## Looking Ahead

The pace of AI development shows no signs of slowing, with continued breakthroughs expected across multiple domains. The focus is shifting toward creating more reliable, efficient, and beneficial AI systems that can be safely deployed at scale.

The next phase of AI development will likely emphasize the integration of AI capabilities into existing workflows and systems, making AI a seamless part of how we work and live.

As AI technology becomes more sophisticated and accessible, we can expect to see new applications and use cases that we haven't yet imagined. The key to success will be staying informed about these developments and understanding their implications for our industries and society.

---

*Stay tuned for tomorrow's digest, where we'll continue to track the latest developments in artificial intelligence and their impact on our rapidly evolving technological landscape.*""",
        "sources": [
            "https://example.com/ai-research-1",
            "https://example.com/industry-news-1", 
            "https://example.com/policy-update-1"
        ]
    }

