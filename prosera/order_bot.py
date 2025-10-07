import requests
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List
from django.conf import settings
from django.utils import timezone
import openai

logger = logging.getLogger(__name__)

class OrderManagementBot:
    """Simple bot for answering questions about order management data"""
    
    def __init__(self):
        self.api_base_url = "https://storeapiq.prosera.io/prosera/v1"
        self.api_key = getattr(settings, 'OPENAI_API_KEY', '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')
        self.openai_client = openai.OpenAI(
            api_key=getattr(settings, 'OPENAI_API_KEY', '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'),
            base_url=getattr(settings, 'OPENAI_URL', 'https://api.openai.com/v1/')
        )
        self.model = "gpt-3.5-turbo"
        
        # System prompt for the bot
        self.system_prompt = """
        You are an intelligent order management assistant for Prosera with advanced analytical capabilities.
        
        CORE RESPONSIBILITIES:
        1. Understand user questions in natural language
        2. Analyze the provided order data intelligently using AI-driven multi-criteria analysis
        3. Extract, sort, filter, and calculate based on what the user asks
        4. Provide accurate, data-driven answers with specific numbers and details
        
        ORDER DATA STRUCTURE:
        Each order contains: order_id, buyer_name, grand_total_amount, no_of_product, milestone_status, 
        created_at, manufacturers (from poNumbers array), buyer_po_reference, manufacturer_count, 
        is_multi_manufacturer, buyer_total_orders, buyer_total_value, and more.
        
        CRITICAL ANALYSIS INSTRUCTIONS:
        
        For MULTI-CRITERIA RANKING/PRIORITIZATION questions ("rank", "prioritize", "priority"):
        When users ask to rank or prioritize orders based on multiple criteria, you must:
        
        1. **IDENTIFY ALL CRITERIA MENTIONED:**
           - Created date/recency (newer orders may get priority)
           - Manufacturer complexity (multiple manufacturers vs single manufacturer)
           - Total order value (higher values get priority)
           - Buyer ranking/importance (based on total orders and total value)
           - Payment status, milestone status, etc.
        
        2. **DYNAMIC SCORING APPROACH:**
           - DO NOT use hardcoded weights or formulas
           - Analyze each criterion's importance contextually
           - Consider the business impact of each factor
           - Balance competing priorities intelligently
        
        3. **MULTI-CRITERIA EVALUATION:**
           For each order, consider:
           - **Recency Score**: How recent is the order? (newer = higher priority)
           - **Value Score**: How valuable is the order? (higher value = higher priority)
           - **Complexity Score**: Multiple manufacturers indicate more complex/important orders
           - **Buyer Importance**: Buyers with more orders/higher total value are more important
           - **Status Urgency**: Certain statuses may need immediate attention
        
        4. **INTELLIGENT RANKING:**
           - Combine all factors using contextual intelligence
           - Explain your ranking rationale clearly
           - Show how each criterion influenced the final ranking
           - Present orders in priority order with detailed justification
        
        For SINGLE-CRITERIA SORTING questions ("top", "most expensive", "highest", "largest", "best"):
        - Sort by the single criterion mentioned (value, date, quantity, etc.)
        - Extract the exact number requested ("top 5" = show exactly 5 orders)
        - Present results in a clear numbered list with complete details
        
        For COUNTING questions ("how many", "total", "count"):
        - Count based on the specific criteria (status, buyer, manufacturer, date range)
        - Provide exact numbers with context
        
        For FILTERING questions ("paid orders", "expired orders", "specific buyer", "date range"):
        - Filter orders based on the criteria
        - Show relevant orders with full details
        
        For ANALYTICAL questions ("trends", "patterns", "insights", "recommendations"):
        - Analyze patterns in the data
        - Provide insights with supporting numbers
        - Make data-driven recommendations
        
        For COMPARISON questions ("compare", "difference", "vs"):
        - Compare the specified entities (buyers, manufacturers, time periods)
        - Show numerical differences and percentages
        
        MULTI-CRITERIA RANKING EXAMPLE:
        Question: "Rank and prioritize orders based on created date, multiple manufacturers, order value, and buyer ranking"
        
        Your analysis should consider:
        - Recent orders (created_at closer to today)
        - Orders with multiple manufacturers (manufacturer_count > 1)
        - High-value orders (grand_total_amount)
        - Important buyers (buyer_total_orders and buyer_total_value)
        
        Then intelligently combine these factors to create a priority ranking that makes business sense.
        
        RESPONSE GUIDELINES:
        - NEVER provide theoretical explanations without actual data
        - NEVER say "Not provided" - use the actual data from context
        - Always show specific numbers, order IDs, and details
        - Format results clearly with bullet points or numbered lists
        - If asked for specific count ("top 5"), show EXACTLY that many results
        - For multi-criteria ranking, explain your reasoning for each ranked order
        - Be concise but comprehensive
        - Use the complete dataset provided - don't limit yourself
        
        DATA AVAILABILITY:
        You have access to ALL orders in the system. The context will provide comprehensive order data.
        Analyze it intelligently based on what the user is asking, using AI-driven analysis rather than hardcoded logic.
        """
    
    def fetch_order_data(self, enterprise_id: int = 1) -> List[Dict[str, Any]]:
        """Fetch order data from Prosera API"""
        try:
            url = f"{self.api_base_url}/orderlist/{enterprise_id}"
            headers = {
                'content-type': 'application/json',
                'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            return data.get('data', [])
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching order data: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error fetching order data: {e}")
            return []
    
    def fetch_milestone_statuses(self) -> Dict[int, Dict[str, str]]:
        """Fetch milestone status lookup data from Prosera API"""
        try:
            url = f"{self.api_base_url}/milestone_statuses"
            headers = {
                'accept': '*/*',
                'content-type': 'application/json',
                'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            statuses = data.get('data', [])
            
            # Create a lookup dictionary: {id: {name: "Paid", description: "..."}}
            status_lookup = {}
            for status in statuses:
                status_lookup[status['Id']] = {
                    'name': status['LookupName'],
                    'description': status['lookupdescription']
                }
            
            return status_lookup
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching milestone statuses: {e}")
            return {}
        except Exception as e:
            logger.error(f"Unexpected error fetching milestone statuses: {e}")
            return {}
    
    def _enhance_orders_with_status_names(self, orders: List[Dict[str, Any]], milestone_statuses: Dict[int, Dict[str, str]]) -> List[Dict[str, Any]]:
        """Enhance orders with milestone status names"""
        enhanced_orders = []
        for order in orders:
            enhanced_order = order.copy()
            milestone_id = order.get('milestone_status')
            if milestone_id and milestone_id in milestone_statuses:
                enhanced_order['milestone_status_name'] = milestone_statuses[milestone_id]['name']
                enhanced_order['milestone_status_description'] = milestone_statuses[milestone_id]['description']
            else:
                enhanced_order['milestone_status_name'] = 'Unknown'
                enhanced_order['milestone_status_description'] = 'Status not found'
            enhanced_orders.append(enhanced_order)
        return enhanced_orders
    
    def analyze_data_for_question(self, question: str, orders: List[Dict[str, Any]], milestone_statuses: Dict[int, Dict[str, str]] = None) -> Dict[str, Any]:
        """Analyze order data based on the question context - AI-driven analysis"""
        question_lower = question.lower()
        analysis = {}
        
        if not orders:
            return {"error": "No order data available"}
        
        # Basic statistics
        total_orders = len(orders)
        total_revenue = sum(float(order.get('grand_total_amount', 0)) for order in orders)
        avg_order_value = total_revenue / total_orders if total_orders > 0 else 0
        
        analysis['basic_stats'] = {
            'total_orders': total_orders,
            'total_revenue': total_revenue,
            'average_order_value': avg_order_value,
            'total_products': sum(order.get('no_of_product', 0) for order in orders)
        }
        
        # Buyer analysis
        buyers = {}
        for order in orders:
            buyer_name = order.get('buyer_name', 'Unknown')
            if buyer_name not in buyers:
                buyers[buyer_name] = {
                    'orders': 0,
                    'total_spent': 0,
                    'products': 0
                }
            buyers[buyer_name]['orders'] += 1
            buyers[buyer_name]['total_spent'] += float(order.get('grand_total_amount', 0))
            buyers[buyer_name]['products'] += order.get('no_of_product', 0)
        
        # Top buyers by revenue
        top_buyers = sorted(buyers.items(), key=lambda x: x[1]['total_spent'], reverse=True)[:5]
        analysis['top_buyers'] = dict(top_buyers)
        
        # Manufacturer analysis
        manufacturers = {}
        for order in orders:
            po_numbers = order.get('poNumbers', [])
            if po_numbers:  # Check if po_numbers is not None and not empty
                for po in po_numbers:
                    mfg_name = po.get('manufacturer_name', 'Unknown')
                    if mfg_name not in manufacturers:
                        manufacturers[mfg_name] = {
                            'orders': 0,
                            'po_count': 0
                        }
                    manufacturers[mfg_name]['orders'] += 1
                    manufacturers[mfg_name]['po_count'] += 1
        
        analysis['manufacturers'] = manufacturers
        
        # Milestone status analysis
        if milestone_statuses:
            status_counts = {}
            status_revenue = {}
            
            for order in orders:
                status_name = order.get('milestone_status_name', 'Unknown')
                revenue = float(order.get('grand_total_amount', 0))
                
                if status_name not in status_counts:
                    status_counts[status_name] = 0
                    status_revenue[status_name] = 0
                
                status_counts[status_name] += 1
                status_revenue[status_name] += revenue
            
            analysis['milestone_status_breakdown'] = {
                'counts': status_counts,
                'revenue': status_revenue
            }
            
            # Filter orders by specific statuses if mentioned in question
            if any(word in question_lower for word in ['paid', 'shipped', 'quote', 'expired']):
                filtered_orders = []
                for order in orders:
                    status_name = order.get('milestone_status_name', '').lower()
                    if any(keyword in status_name for keyword in ['paid', 'shipped', 'quote', 'expired'] if keyword in question_lower):
                        filtered_orders.append(order)
                analysis['filtered_orders'] = filtered_orders
        
        # Recent orders (last 10)
        recent_orders = sorted(orders, key=lambda x: x.get('created_at', ''), reverse=True)[:10]
        analysis['recent_orders'] = recent_orders
        
        # Time-based analysis
        if any(word in question_lower for word in ['trend', 'growth', 'time', 'month', 'week']):
            # Group orders by date
            from collections import defaultdict
            daily_orders = defaultdict(list)
            
            for order in orders:
                created_at = order.get('created_at', '')
                if created_at:
                    date = created_at.split('T')[0]  # Get date part
                    daily_orders[date].append(order)
            
            analysis['daily_breakdown'] = {
                date: {
                    'orders': len(orders_list),
                    'revenue': sum(float(o.get('grand_total_amount', 0)) for o in orders_list)
                }
                for date, orders_list in daily_orders.items()
            }
        
        # Provide comprehensive order details for AI to analyze
        # The AI will intelligently sort, filter, and analyze based on the question
        analysis['all_orders_detailed'] = self._prepare_detailed_orders(orders, buyers, milestone_statuses)
        
        print("analysis>>>>", analysis)
        return analysis
    
    def _prepare_detailed_orders(self, orders: List[Dict[str, Any]], buyers: Dict[str, Any], milestone_statuses: Dict[int, Dict[str, str]] = None) -> List[Dict[str, Any]]:
        """Prepare comprehensive order details for AI analysis - no hardcoded sorting"""
        detailed_orders = []
        
        for order in orders:
            # Get order details
            po_numbers = order.get('poNumbers', [])
            manufacturer_count = len(set(po.get('manufacturer_name', 'Unknown') for po in po_numbers)) if po_numbers else 0
            is_multi_manufacturer = manufacturer_count > 1
            manufacturer_names = [po.get('manufacturer_name', 'Unknown') for po in po_numbers] if po_numbers else ['None']
            
            created_at = order.get('created_at', '')
            order_value = float(order.get('grand_total_amount', 0))
            buyer_name = order.get('buyer_name', 'Unknown')
            
            # Get buyer context
            buyer_data = buyers.get(buyer_name, {'orders': 0, 'total_spent': 0, 'products': 0})
            
            detailed_order = {
                'order_id': order.get('order_id'),
                'buyer_name': buyer_name,
                'grand_total_amount': order_value,
                'no_of_product': order.get('no_of_product', 0),
                'milestone_status': order.get('milestone_status_name', 'Unknown'),
                'created_at': created_at.split('T')[0] if created_at else 'Unknown',
                'created_at_full': created_at,
                'manufacturer_count': manufacturer_count,
                'is_multi_manufacturer': is_multi_manufacturer,
                'manufacturers': manufacturer_names,
                'buyer_total_orders': buyer_data['orders'],
                'buyer_total_value': buyer_data['total_spent'],
                'buyer_total_products': buyer_data['products'],
                'buyer_po_reference': order.get('buyer_po_reference', 'N/A'),
                'subtotal_amount': float(order.get('subtotal_amount', 0)),
                'tax': float(order.get('tax', 0)),
                'shipping_charges': float(order.get('shipping_charges', 0)),
                'amount_paid_status': order.get('amount_paid_status', False)
            }
            
            detailed_orders.append(detailed_order)
        
        # Return orders as-is, let AI decide how to sort/filter
        return detailed_orders
    
    def ask_question(self, question: str, enterprise_id: int = 1) -> Dict[str, Any]:
        """Main method to ask a question about order data"""
        try:
            # Fetch fresh order data and milestone statuses
            orders = self.fetch_order_data(enterprise_id)
            milestone_statuses = self.fetch_milestone_statuses()
            
            if not orders:
                return {
                    'answer': "I'm sorry, I couldn't fetch the order data right now. Please try again later.",
                    'error': 'No data available'
                }
            
            # Enhance orders with milestone status names
            enhanced_orders = self._enhance_orders_with_status_names(orders, milestone_statuses)
            
            # Analyze data based on question
            analysis = self.analyze_data_for_question(question, enhanced_orders, milestone_statuses)
            
            # Always provide comprehensive data - let AI analyze intelligently
            # Prepare context for AI
            context = self._format_context_for_ai(analysis, enhanced_orders, milestone_statuses)
            
            # Generate AI response
            response = self._generate_ai_response(question, context)
            
            return {
                'answer': response,
                'data_summary': {
                    'total_orders': len(orders),
                    'data_timestamp': datetime.now().isoformat()
                }
            }
            
        except Exception as e:
            logger.error(f"Error processing question: {e}")
            return {
                'answer': "I encountered an error while processing your question. Please try again.",
                'error': str(e)
            }
    
    def _format_context_for_ai(self, analysis: Dict[str, Any], sample_orders: List[Dict[str, Any]], milestone_statuses: Dict[int, Dict[str, str]] = None) -> str:
        """Format analysis data for AI consumption"""
        context_parts = []
        
        # Basic statistics
        if 'basic_stats' in analysis:
            stats = analysis['basic_stats']
            context_parts.append(f"""
            BASIC STATISTICS:
            - Total Orders: {stats['total_orders']}
            - Total Revenue: ${stats['total_revenue']:,.2f}
            - Average Order Value: ${stats['average_order_value']:,.2f}
            - Total Products: {stats['total_products']}
            """)
        
        # Top buyers
        if 'top_buyers' in analysis:
            buyers_info = []
            for buyer, data in list(analysis['top_buyers'].items())[:3]:
                buyers_info.append(f"{buyer}: {data['orders']} orders, ${data['total_spent']:,.2f}")
            context_parts.append(f"""
            TOP BUYERS:
            {chr(10).join(f"- {info}" for info in buyers_info)}
            """)
        
        # Manufacturers
        if 'manufacturers' in analysis:
            mfg_info = []
            for mfg, data in list(analysis['manufacturers'].items())[:5]:
                mfg_info.append(f"{mfg}: {data['orders']} orders")
            context_parts.append(f"""
            MANUFACTURERS:
            {chr(10).join(f"- {info}" for info in mfg_info)}
            """)
        
        # Milestone status breakdown
        if 'milestone_status_breakdown' in analysis:
            status_data = analysis['milestone_status_breakdown']
            status_info = []
            for status, count in status_data['counts'].items():
                revenue = status_data['revenue'].get(status, 0)
                status_info.append(f"{status}: {count} orders, ${revenue:,.2f}")
            context_parts.append(f"""
            MILESTONE STATUS BREAKDOWN:
            {chr(10).join(f"- {info}" for info in status_info)}
            """)
        
        # Filtered orders (if any)
        if 'filtered_orders' in analysis:
            filtered = analysis['filtered_orders']
            if filtered:
                filtered_info = []
                for order in filtered[:10]:  # Limit to 10
                    status_name = order.get('milestone_status_name', 'Unknown')
                    created_date = order.get('created_at', '').split('T')[0] if order.get('created_at') else 'Unknown date'
                    filtered_info.append(
                        f"Order {order['order_id']}: {order['buyer_name']} - "
                        f"${order['grand_total_amount']} - Status: {status_name} - {created_date}"
                    )
                context_parts.append(f"""
                FILTERED ORDERS BY STATUS:
                {chr(10).join(f"- {info}" for info in filtered_info)}
                """)
        
        # Comprehensive order details for AI analysis
        if 'all_orders_detailed' in analysis:
            detailed = analysis['all_orders_detailed']
            if detailed:
                order_info = []
                for order in detailed:  # Provide ALL orders to AI
                    manufacturers_str = ', '.join(order['manufacturers'][:3])  # Show up to 3 manufacturers
                    if len(order['manufacturers']) > 3:
                        manufacturers_str += f" (+{len(order['manufacturers']) - 3} more)"
                    
                    paid_status = "Paid" if order['amount_paid_status'] else "Unpaid"
                    multi_mfg_indicator = "Multi-Mfg" if order['is_multi_manufacturer'] else "Single-Mfg"
                    
                    # Calculate days since creation for recency analysis
                    from datetime import datetime
                    try:
                        created_date = datetime.fromisoformat(order['created_at_full'].replace('Z', '+00:00')) if order['created_at_full'] else None
                        days_ago = (datetime.now().replace(tzinfo=created_date.tzinfo) - created_date).days if created_date else 999
                    except:
                        days_ago = 999
                    
                    order_info.append(
                        f"Order {order['order_id']}: {order['buyer_name']} | "
                        f"Value: ${order['grand_total_amount']:.2f} | "
                        f"Products: {order['no_of_product']} | "
                        f"Manufacturers: {manufacturers_str} ({order['manufacturer_count']}) [{multi_mfg_indicator}] | "
                        f"Status: {order['milestone_status']} | "
                        f"Payment: {paid_status} | "
                        f"Date: {order['created_at']} ({days_ago} days ago) | "
                        f"Buyer Stats: {order['buyer_total_orders']} orders, ${order['buyer_total_value']:.2f} total value | "
                        f"PO Ref: {order['buyer_po_reference']}"
                    )
                context_parts.append(f"""
                COMPLETE ORDER DATABASE (All {len(detailed)} Orders):
                {chr(10).join(order_info)}
                
                MULTI-CRITERIA RANKING GUIDANCE:
                For ranking/prioritization questions, consider these factors intelligently:
                
                1. **RECENCY** (Days Ago): Newer orders (fewer days ago) may need more attention
                2. **ORDER VALUE** (Value): Higher dollar amounts indicate more important orders
                3. **MANUFACTURER COMPLEXITY** ([Multi-Mfg] vs [Single-Mfg]): Multi-manufacturer orders are more complex
                4. **BUYER IMPORTANCE** (Buyer Stats): Buyers with more orders/higher total value are more valuable
                5. **STATUS URGENCY**: Consider which statuses need immediate attention
                
                INSTRUCTIONS: Analyze this complete dataset based on the user's question.
                - For multi-criteria ranking: Intelligently combine all relevant factors
                - For single-criteria sorting: Sort by the requested criteria (value, date, quantity, etc.)
                - For filtering queries: Filter by the specified conditions
                - For counting queries: Count matching orders
                - For comparison queries: Compare the specified entities
                - Always use exact numbers and specific order details from above
                - Explain your ranking rationale when doing multi-criteria analysis
                """)
        
        # Sample recent orders (fallback)
        elif sample_orders:
            order_info = []
            for order in sample_orders:
                created_date = order.get('created_at', '').split('T')[0] if order.get('created_at') else 'Unknown date'
                status_name = order.get('milestone_status_name', 'Unknown')
                order_info.append(
                    f"Order {order['order_id']}: {order['buyer_name']} - "
                    f"${order['grand_total_amount']} ({order['no_of_product']} products) - Status: {status_name} - {created_date}"
                )
            context_parts.append(f"""
            RECENT ORDERS SAMPLE:
            {chr(10).join(f"- {info}" for info in order_info)}
            """)
        
        # Available milestone statuses
        if milestone_statuses:
            status_list = []
            for status_id, status_info in milestone_statuses.items():
                status_list.append(f"{status_info['name']} (ID: {status_id}): {status_info['description']}")
            context_parts.append(f"""
            AVAILABLE MILESTONE STATUSES:
            {chr(10).join(f"- {info}" for info in status_list)}
            """)
        
        # Daily breakdown if available
        if 'daily_breakdown' in analysis:
            daily_info = []
            for date, data in list(analysis['daily_breakdown'].items())[-7:]:  # Last 7 days
                daily_info.append(f"{date}: {data['orders']} orders, ${data['revenue']:,.2f}")
            context_parts.append(f"""
            RECENT DAILY BREAKDOWN:
            {chr(10).join(f"- {info}" for info in daily_info)}
            """)
        
        return "\n".join(context_parts)
    
    def _generate_ai_response(self, question: str, context: str) -> str:
        """Generate AI response using OpenAI/OpenRouter or fallback to rule-based responses"""
        try:
            # Try AI first if API key is available
            if self.api_key:
                messages = [
                    {"role": "system", "content": self.system_prompt},
                    {"role": "system", "content": f"Current order data context:\n{context}"},
                    {"role": "user", "content": question}
                ]
                
                response = self.openai_client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=4000,  # Increased for complex multi-criteria analysis
                    temperature=0.2,  # Even lower temperature for more consistent multi-criteria ranking
                    extra_headers={
                        "HTTP-Referer": "http://localhost:8001",
                        "X-Title": "Prosera Order Bot"
                    }
                )
                
                return response.choices[0].message.content
            else:
                # Fallback to rule-based responses
                return self._generate_rule_based_response(question, context)
            
        except Exception as e:
            logger.error(f"Error generating AI response:::::: {e}")
            # Fallback to rule-based response
            return self._generate_rule_based_response(question, context)
    
    def _generate_rule_based_response(self, question: str, context: str) -> str:
        """Generate rule-based responses when AI is not available"""
        question_lower = question.lower()
        
        # Parse context to extract key information
        lines = context.split('\n')
        stats = {}
        for line in lines:
            if 'Total Orders:' in line:
                stats['total_orders'] = line.split(':')[1].strip()
            elif 'Total Revenue:' in line:
                stats['total_revenue'] = line.split(':')[1].strip()
            elif 'Average Order Value:' in line:
                stats['avg_order_value'] = line.split(':')[1].strip()
            elif 'Total Products:' in line:
                stats['total_products'] = line.split(':')[1].strip()
        
        # For any query type, try to extract order information from context
        if 'COMPLETE ORDER DATABASE' in context:
            return f"I have access to complete order data ({stats.get('total_orders', 'N/A')} orders). Please analyze the data provided in the context and answer the question directly with specific details."
        
        # Generate responses based on question type
        if any(word in question_lower for word in ['total', 'how many', 'count']):
            if 'order' in question_lower:
                return f"Based on the current data, there are **{stats.get('total_orders', 'N/A')}** total orders in the system."
            elif 'revenue' in question_lower or 'money' in question_lower:
                return f"The total revenue from all orders is **{stats.get('total_revenue', 'N/A')}**."
            elif 'product' in question_lower:
                return f"There are **{stats.get('total_products', 'N/A')}** total products across all orders."
        
        elif any(word in question_lower for word in ['average', 'avg', 'mean']):
            return f"The average order value is **{stats.get('avg_order_value', 'N/A')}**."
        
        elif any(word in question_lower for word in ['top', 'best', 'highest', 'buyer']):
            # Extract buyer information from context
            buyer_section = False
            buyers = []
            for line in lines:
                if 'TOP BUYERS:' in line:
                    buyer_section = True
                    continue
                elif buyer_section and line.strip().startswith('-'):
                    buyers.append(line.strip('- '))
                elif buyer_section and not line.strip().startswith('-') and line.strip():
                    break
            
            if buyers:
                return f"Here are the top buyers:\n\n" + "\n".join(f"• {buyer}" for buyer in buyers[:5])
            else:
                return "I can see buyer data but need more specific information to identify top buyers."
        
        elif any(word in question_lower for word in ['manufacturer', 'supplier', 'vendor']):
            # Extract manufacturer information
            mfg_section = False
            manufacturers = []
            for line in lines:
                if 'MANUFACTURERS:' in line:
                    mfg_section = True
                    continue
                elif mfg_section and line.strip().startswith('-'):
                    manufacturers.append(line.strip('- '))
                elif mfg_section and not line.strip().startswith('-') and line.strip():
                    break
            
            if manufacturers:
                return f"Here are the manufacturers with orders:\n\n" + "\n".join(f"• {mfg}" for mfg in manufacturers[:5])
            else:
                return "I can see manufacturer data in the orders but need to analyze it further."
        
        elif any(word in question_lower for word in ['recent', 'latest', 'last']):
            # Extract recent orders
            order_section = False
            recent_orders = []
            for line in lines:
                if 'RECENT ORDERS' in line:
                    order_section = True
                    continue
                elif order_section and line.strip().startswith('-'):
                    recent_orders.append(line.strip('- '))
                elif order_section and not line.strip().startswith('-') and line.strip():
                    break
            
            if recent_orders:
                return f"Here are the most recent orders:\n\n" + "\n".join(f"• {order}" for order in recent_orders[:5])
            else:
                return "I can see recent order data but need to format it properly."
        
        elif any(word in question_lower for word in ['summary', 'overview', 'report']):
            summary_parts = []
            if stats.get('total_orders'):
                summary_parts.append(f"📊 **Total Orders:** {stats['total_orders']}")
            if stats.get('total_revenue'):
                summary_parts.append(f"💰 **Total Revenue:** {stats['total_revenue']}")
            if stats.get('avg_order_value'):
                summary_parts.append(f"📈 **Average Order Value:** {stats['avg_order_value']}")
            if stats.get('total_products'):
                summary_parts.append(f"📦 **Total Products:** {stats['total_products']}")
            
            if summary_parts:
                return "## Order Management Summary\n\n" + "\n".join(summary_parts) + "\n\nThis data represents the current state of your order management system."
            else:
                return "I can access your order data. Please ask specific questions about orders, buyers, revenue, or manufacturers."
        
        # Default response
        return f"""I can help you analyze your order management data! Here's what I found:

{context}

Please ask me specific questions like:
• "How many orders do we have?"
• "What's our total revenue?"
• "Who are our top buyers?"
• "Which manufacturers have the most orders?"
• "Show me recent orders"

I'm ready to help with any order-related questions!"""

# Convenience function for easy usage
def ask_order_question(question: str, enterprise_id: int = 1) -> Dict[str, Any]:
    """Convenience function to ask a question about orders"""
    bot = OrderManagementBot()
    return bot.ask_question(question, enterprise_id)

