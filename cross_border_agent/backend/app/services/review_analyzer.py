# app/services/review_analyzer.py
"""
Review Analysis & Response Generation Service
Sentiment analysis using GPT-4 + automated reply generation.
"""
import json
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime

from openai import AsyncOpenAI
from loguru import logger

from app.config import settings


class ReviewAnalyzerService:

    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

    async def analyze_review(self, review: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze a single review: sentiment, key issues, key positives.
        """
        rating = review.get("rating", 3)
        text = review.get("body", review.get("text", ""))
        title = review.get("title", "")

        if not text and not title:
            return {"sentiment": "neutral", "sentiment_score": 0.0, "key_issues": [], "key_positives": []}

        # Use rating as prior for efficiency
        if rating >= 4 and len(text) < 50:
            return {
                "sentiment": "positive",
                "sentiment_score": 0.7,
                "key_issues": [],
                "key_positives": ["satisfied with product"],
                "summary": "Short positive review.",
            }

        prompt = f"""Analyze this product review and extract structured information.

Rating: {rating}/5 stars
Title: {title}
Review: {text}

Return ONLY valid JSON:
{{
  "sentiment": "positive|neutral|negative",
  "sentiment_score": float between -1.0 and 1.0,
  "key_issues": ["issue1", "issue2"],
  "key_positives": ["positive1", "positive2"],
  "product_aspects": {{
    "quality": "good|neutral|poor|not_mentioned",
    "shipping": "good|neutral|poor|not_mentioned",
    "packaging": "good|neutral|poor|not_mentioned",
    "customer_service": "good|neutral|poor|not_mentioned",
    "value": "good|neutral|poor|not_mentioned"
  }},
  "is_fake_review": false,
  "summary": "one sentence summary"
}}"""

        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=500,
                temperature=0.3,
                response_format={"type": "json_object"},
            )
            result = json.loads(response.choices[0].message.content)
            return result
        except Exception as e:
            logger.error(f"Review analysis failed: {e}")
            return self._simple_sentiment(rating, text)

    def _simple_sentiment(self, rating: float, text: str) -> Dict:
        """Rule-based fallback sentiment analysis."""
        neg_words = ["broken", "terrible", "awful", "worst", "hate", "damaged", "defective", "waste"]
        pos_words = ["great", "excellent", "perfect", "love", "amazing", "best", "fantastic", "wonderful"]

        text_lower = text.lower()
        neg_count = sum(1 for w in neg_words if w in text_lower)
        pos_count = sum(1 for w in pos_words if w in text_lower)

        if rating >= 4.0 or (pos_count > neg_count):
            sentiment = "positive"
            score = 0.5 + min(0.5, pos_count * 0.1)
        elif rating <= 2.0 or (neg_count > pos_count):
            sentiment = "negative"
            score = -(0.5 + min(0.5, neg_count * 0.1))
        else:
            sentiment = "neutral"
            score = 0.0

        return {
            "sentiment": sentiment,
            "sentiment_score": round(score, 2),
            "key_issues": [],
            "key_positives": [],
            "summary": f"{'Positive' if sentiment == 'positive' else 'Negative' if sentiment == 'negative' else 'Neutral'} review.",
        }

    async def generate_reply(
        self,
        review: Dict[str, Any],
        brand_name: str = "Our Brand",
        tone: str = "professional",
    ) -> str:
        """
        Generate a seller reply for a review using GPT-4.
        """
        rating = review.get("rating", 3)
        text = review.get("body", review.get("text", ""))
        title = review.get("title", "")
        sentiment = review.get("sentiment", "neutral")
        issues = review.get("key_issues", [])

        tone_instructions = {
            "professional": "formal, empathetic, solution-focused",
            "friendly": "warm, conversational, genuinely caring",
            "apologetic": "sincere apology with concrete resolution offer",
        }

        prompt = f"""You are the customer service representative for {brand_name}.
Write a response to this Amazon review. Tone: {tone_instructions.get(tone, tone_instructions['professional'])}.

Review Rating: {rating}/5
Review Title: {title}
Review Text: {text}
Sentiment: {sentiment}
Key Issues: {', '.join(issues) if issues else 'None identified'}

Guidelines:
- For negative reviews (1-2 stars): Start with sincere apology, address specific issues, offer concrete solution
- For neutral reviews (3 stars): Thank them, address concerns, highlight value
- For positive reviews (4-5 stars): Express genuine gratitude, reinforce brand values
- Keep response 50-120 words
- Never be defensive
- End with invitation to contact for further help
- Do NOT include placeholders like [email], use "our support team"

Write ONLY the response text, no labels or JSON:"""

        try:
            response = await self.client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=300,
                temperature=0.7,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.error(f"Reply generation failed: {e}")
            return self._fallback_reply(sentiment, brand_name)

    def _fallback_reply(self, sentiment: str, brand_name: str) -> str:
        if sentiment == "negative":
            return (
                f"Thank you for your feedback. We're sorry to hear about your experience. "
                f"At {brand_name}, customer satisfaction is our top priority. "
                f"Please contact our support team so we can make this right for you."
            )
        elif sentiment == "positive":
            return (
                f"Thank you so much for your wonderful review! "
                f"We're thrilled you're enjoying your {brand_name} product. "
                f"Your support means the world to us!"
            )
        else:
            return (
                f"Thank you for taking the time to share your feedback. "
                f"We appreciate your insights and are always working to improve. "
                f"Please reach out to our support team if there's anything we can help with."
            )

    async def batch_analyze(self, reviews: List[Dict]) -> List[Dict]:
        """Analyze multiple reviews in parallel (max 10 concurrent)."""
        semaphore = asyncio.Semaphore(10)

        async def analyze_with_limit(review):
            async with semaphore:
                result = await self.analyze_review(review)
                return {**review, "analysis": result}

        tasks = [analyze_with_limit(r) for r in reviews]
        return await asyncio.gather(*tasks, return_exceptions=False)

    def aggregate_insights(self, analyzed_reviews: List[Dict]) -> Dict[str, Any]:
        """Aggregate insights from multiple analyzed reviews."""
        sentiments = {"positive": 0, "neutral": 0, "negative": 0}
        all_issues = {}
        all_positives = {}
        scores = []
        aspects = {
            "quality": {"good": 0, "poor": 0},
            "shipping": {"good": 0, "poor": 0},
            "packaging": {"good": 0, "poor": 0},
            "customer_service": {"good": 0, "poor": 0},
            "value": {"good": 0, "poor": 0},
        }

        for r in analyzed_reviews:
            analysis = r.get("analysis", {})
            s = analysis.get("sentiment", "neutral")
            sentiments[s] = sentiments.get(s, 0) + 1
            scores.append(analysis.get("sentiment_score", 0))

            for issue in analysis.get("key_issues", []):
                all_issues[issue] = all_issues.get(issue, 0) + 1
            for pos in analysis.get("key_positives", []):
                all_positives[pos] = all_positives.get(pos, 0) + 1

            for aspect, state in analysis.get("product_aspects", {}).items():
                if aspect in aspects:
                    if state == "good":
                        aspects[aspect]["good"] += 1
                    elif state == "poor":
                        aspects[aspect]["poor"] += 1

        total = len(analyzed_reviews) or 1
        return {
            "total_reviews": total,
            "sentiment_distribution": {k: round(v / total * 100, 1) for k, v in sentiments.items()},
            "avg_sentiment_score": round(sum(scores) / len(scores), 3) if scores else 0,
            "top_issues": sorted(all_issues.items(), key=lambda x: x[1], reverse=True)[:10],
            "top_positives": sorted(all_positives.items(), key=lambda x: x[1], reverse=True)[:10],
            "aspect_scores": aspects,
            "needs_immediate_attention": sentiments["negative"] / total > 0.3,
        }
