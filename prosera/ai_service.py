import requests
import json
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from django.conf import settings
from django.utils import timezone
from .services import DataAnalysisService, ProseraAPIService
from .models import ChatSession, ChatMessage, OrderData, DataInsight
import uuid

logger = logging.getLogger(__name__)

class ProseraAIChatbot:
    """AI Chatbot for Prosera order data analysis"""
    
    def __init__(self):
        self.api_key = settings.OPENROUTER_API_KEY
        self.base_url = settings.OPENROUTER_BASE_URL
        self.model = "openai/gpt-3.5-turbo"  # Free model alternative
        self.data_service = DataAnalysisService()
        self.prosera_api = ProseraAPIService()
        
        # System prompt for the AI
        self.system_prompt = """
        You are an intelligent business analyst AI assistant for Prosera, specializing in order data analysis and business insights.
        
        Your capabilities include:
        1. Analyzing order data, trends, and patterns
        2. Providing business insights and recommendations
        3. Generating predictions based on historical data
        4. Answering questions about specific orders, buyers, manufacturers
        5. Creating summaries and reports
        6. Suggesting business improvements
        
        Key data fields you work with:
        - order_id, po_number, buyer_name, buyer_user_id
        - subtotal_amount, tax, discount, shipping_charges, grand_total_amount
        - no_of_product, order_status, milestone_status
        - created_at, updated_at, enterprise_id
        - manufacturer data (from poNumbers array)
        
        Always provide:
        - Detailed, actionable insights
        - Specific numbers and percentages when available
        - Clear explanations of trends and patterns
        - Practical business recommendations
        - Quick response times with comprehensive analysis
        
        Be conversational but professional. Ask clarifying questions when needed.
        """
    
    def create_chat_session(self, user=None) -> ChatSession:
        """Create a new chat session"""
        session_id = str(uuid.uuid4())
        session = ChatSession.objects.create(
            user=user,
            session_id=session_id
        )
        return session
    
    def get_or_create_session(self, session_id: str, user=None) -> ChatSession:
        """Get existing session or create new one"""
        try:
            session = ChatSession.objects.get(session_id=session_id, is_active=True)
        except ChatSession.DoesNotExist:
            session = self.create_chat_session(user)
        return session
    
    def process_message(self, message: str, session_id: str = None, user=None) -> Dict[str, Any]:
        """Process user message and generate AI response"""
        try:
            # Get or create session
            if not session_id:
                session = self.create_chat_session(user)
            else:
                session = self.get_or_create_session(session_id, user)
            
            # Save user message
            user_message = ChatMessage.objects.create(
                session=session,
                message_type='user',
                content=message
            )
            
            # Analyze the message to determine what data is needed
            context_data = self._gather_context_data(message)
            
            # Generate AI response
            ai_response = self._generate_ai_response(message, context_data, session)
            
            # Save AI response
            ai_message = ChatMessage.objects.create(
                session=session,
                message_type='assistant',
                content=ai_response['content'],
                metadata=ai_response.get('metadata', {})
            )
            
            return {
                'session_id': session.session_id,
                'response': ai_response['content'],
                'metadata': ai_response.get('metadata', {}),
                'timestamp': ai_message.timestamp.isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error processing message: {e}")
            return {
                'error': 'Sorry, I encountered an error processing your request. Please try again.',
                'session_id': session_id
            }
    
    def _gather_context_data(self, message: str) -> Dict[str, Any]:
        """Gather relevant data based on the user's message"""
        context = {}
        message_lower = message.lower()
        
        try:
            # Determine what data to fetch based on keywords
            if any(word in message_lower for word in ['summary', 'overview', 'total', 'stats']):
                context['summary_stats'] = self.data_service.generate_summary_stats()
            
            if any(word in message_lower for word in ['trend', 'growth', 'pattern', 'change']):
                context['trends'] = self.data_service.analyze_trends()
            
            if any(word in message_lower for word in ['predict', 'forecast', 'future', 'next']):
                # Extract days if mentioned
                days = self._extract_days_from_message(message)
                context['predictions'] = self.data_service.predict_future_orders(days)
            
            if any(word in message_lower for word in ['manufacturer', 'supplier', 'vendor']):
                context['manufacturer_insights'] = self.data_service.get_manufacturer_insights()
            
            # Always include basic recent data
            if not context:
                context['summary_stats'] = self.data_service.generate_summary_stats(30)
            
            # Get recent orders for specific queries
            if any(word in message_lower for word in ['order', 'recent', 'latest', 'last']):
                recent_orders = OrderData.objects.filter(
                    is_delete=False
                ).order_by('-created_at')[:10]
                
                context['recent_orders'] = [
                    {
                        'order_id': order.order_id,
                        'buyer_name': order.buyer_name,
                        'grand_total_amount': str(order.grand_total_amount),
                        'no_of_product': order.no_of_product,
                        'created_at': order.created_at.isoformat(),
                        'order_status': order.order_status
                    }
                    for order in recent_orders
                ]
            
        except Exception as e:
            logger.error(f"Error gathering context data: {e}")
            context['error'] = "Some data may be unavailable"
        
        return context
    
    def _extract_days_from_message(self, message: str) -> int:
        """Extract number of days from message"""
        import re
        
        # Look for patterns like "30 days", "next month", etc.
        day_patterns = [
            r'(\d+)\s*days?',
            r'(\d+)\s*weeks?',
            r'(\d+)\s*months?'
        ]
        
        for pattern in day_patterns:
            match = re.search(pattern, message.lower())
            if match:
                number = int(match.group(1))
                if 'week' in pattern:
                    return number * 7
                elif 'month' in pattern:
                    return number * 30
                else:
                    return number
        
        # Default prediction period
        return 30
    
    def _generate_ai_response(self, user_message: str, context_data: Dict[str, Any], session: ChatSession = None) -> Dict[str, Any]:
        """Generate AI response using OpenRouter API"""
        try:
            # Prepare context information
            context_info = self._format_context_for_ai(context_data)
            
            # Create the full prompt (simplified without conversation history)
            messages = [
                {"role": "system", "content": self.system_prompt},
                {"role": "system", "content": f"Current data context:\n{context_info}"},
                {"role": "user", "content": user_message}
            ]
            
            # Prepare request payload
            payload = {
                "model": self.model,
                "messages": messages,
                "max_tokens": 1000,
                "temperature": 0.7
            }
            
            # Make request to OpenRouter API
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            response.raise_for_status()
            response_data = response.json()
            
            ai_content = response_data['choices'][0]['message']['content']
            
            return {
                'content': ai_content,
                'metadata': {
                    'context_used': list(context_data.keys()),
                    'model': self.model,
                    'tokens_used': response_data.get('usage', {}).get('total_tokens', 0)
                }
            }
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error with OpenRouter API request: {e}")
            return {
                'content': "I apologize, but I'm having trouble connecting to the AI service right now. Please try again later.",
                'metadata': {'error': f'API request failed: {str(e)}'}
            }
        except Exception as e:
            logger.error(f"Error generating AI response: {e}")
            return {
                'content': "I apologize, but I'm having trouble generating a response right now. Please try rephrasing your question or try again later.",
                'metadata': {'error': str(e)}
            }
    
    def _format_context_for_ai(self, context_data: Dict[str, Any]) -> str:
        """Format context data for AI consumption"""
        formatted_parts = []
        
        if 'summary_stats' in context_data:
            stats = context_data['summary_stats']
            if 'error' not in stats:
                formatted_parts.append(f"""
                    SUMMARY STATISTICS:
                    - Total Orders: {stats.get('total_orders', 0)}
                    - Total Revenue: ${stats.get('total_revenue', 0):,.2f}
                    - Average Order Value: ${stats.get('average_order_value', 0):,.2f}
                    - Total Products: {stats.get('total_products', 0)}
                    - Unique Buyers: {stats.get('unique_buyers', 0)}
                    - Payment Rate: {stats.get('payment_rate', 0):.1f}%
                    """)
        
        if 'trends' in context_data:
            trends = context_data['trends']
            if 'error' not in trends:
                formatted_parts.append(f"""
                    TREND ANALYSIS:
                    - Daily Average Orders: {trends.get('daily_average_orders', 0):.1f}
                    - Daily Average Revenue: ${trends.get('daily_average_revenue', 0):,.2f}
                    - Order Growth Rate: {trends.get('order_growth_rate', 0):+.1f}%
                    - Revenue Growth Rate: {trends.get('revenue_growth_rate', 0):+.1f}%
                    - Top Buyers: {trends.get('top_buyers', {})}
                    """)
        
        if 'predictions' in context_data:
            pred = context_data['predictions']
            if 'error' not in pred:
                formatted_parts.append(f"""
                    PREDICTIONS:
                    - Predicted Orders ({pred.get('prediction_period_days')} days): {pred.get('predicted_orders', 0)}
                    - Predicted Revenue: ${pred.get('predicted_revenue', 0):,.2f}
                    - Confidence: {pred.get('confidence', 'unknown')}
                    """)
        
        if 'manufacturer_insights' in context_data:
            mfg = context_data['manufacturer_insights']
            formatted_parts.append(f"""
                MANUFACTURER INSIGHTS:
                - Total Manufacturers: {mfg.get('total_manufacturers', 0)}
                - Top Manufacturers by Revenue: {list(mfg.get('top_manufacturers', {}).keys())[:5]}
                """)
                        
        if 'recent_orders' in context_data:
            orders = context_data['recent_orders'][:5]  # Limit to 5 for context
            formatted_parts.append(f"""
                    RECENT ORDERS:
                    {chr(10).join([f"- Order {o['order_id']}: {o['buyer_name']} - ${o['grand_total_amount']}" for o in orders])}
                    """)
        
        return "\n".join(formatted_parts) if formatted_parts else "No specific data context available."
    
    def get_conversation_history(self, session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get conversation history for a session"""
        try:
            session = ChatSession.objects.get(session_id=session_id)
            messages = ChatMessage.objects.filter(
                session=session
            ).order_by('timestamp')[:limit]
            
            return [
                {
                    'type': msg.message_type,
                    'content': msg.content,
                    'timestamp': msg.timestamp.isoformat(),
                    'metadata': msg.metadata
                }
                for msg in messages
            ]
        except ChatSession.DoesNotExist:
            return []
    
    def generate_insights_report(self, days_back: int = 30) -> str:
        """Generate a comprehensive insights report"""
        try:
            # Gather all relevant data
            summary = self.data_service.generate_summary_stats(days_back)
            trends = self.data_service.analyze_trends(days_back)
            predictions = self.data_service.predict_future_orders()
            manufacturers = self.data_service.get_manufacturer_insights()
            
            # Create context for AI
            context = {
                'summary_stats': summary,
                'trends': trends,
                'predictions': predictions,
                'manufacturer_insights': manufacturers
            }
            
            # Generate comprehensive report using AI
            prompt = f"""
            Generate a comprehensive business insights report for the last {days_back} days.
            Include key findings, trends, recommendations, and actionable insights.
            Make it executive-ready with clear sections and bullet points.
            """
            
            response = self._generate_ai_response(prompt, context, None)
            return response['content']
            
        except Exception as e:
            logger.error(f"Error generating insights report: {e}")
            return "Unable to generate insights report at this time."
