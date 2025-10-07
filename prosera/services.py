import requests
import pandas as pd
from datetime import datetime, timedelta
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone
from typing import List, Dict, Any, Optional
import logging
from .models import OrderData, DataInsight

logger = logging.getLogger(__name__)

class ProseraAPIService:
    """Service to interact with Prosera API"""
    
    def __init__(self):
        self.base_url = settings.PROSERA_API_BASE_URL
        self.token = settings.PROSERA_API_TOKEN
        self.headers = {
                "accept": "application/json",   # ensure server knows you want JSON
                "authorization": f"Bearer {self.token}",
                "content-type": "application/json",
            }
    
    def fetch_order_list(self, enterprise_id: int = 1, use_cache: bool = True) -> Dict[str, Any]:
        """Fetch order list from Prosera API"""
        cache_key = f"prosera_orders_{enterprise_id}"
        
        if use_cache:
            cached_data = cache.get(cache_key)
            if cached_data:
                logger.info(f"Using cached order data for enterprise {enterprise_id}")
                return cached_data
        
        try:
            url = f"{self.base_url}/prosera/v1/orderlist/{enterprise_id}"
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            
            data = response.json()
            
            # Cache for 10 minutes
            cache.set(cache_key, data, 600)
            logger.info(f"Fetched {len(data.get('data', []))} orders from API")
            
            return data
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching orders from API: {e}")
            raise
    
    # def sync_orders_to_db(self, enterprise_id: int = 1) -> int:
    #     """Sync orders from API to database"""
    #     try:
    #         api_data = self.fetch_order_list(enterprise_id, use_cache=False)
    #         orders_data = api_data.get('data', [])
            
    #         synced_count = 0
    #         for order_data in orders_data:
    #             try:
    #                 # Parse dates
    #                 created_at = datetime.fromisoformat(order_data['created_at'].replace('Z', '+00:00'))
    #                 updated_at = datetime.fromisoformat(order_data['updated_at'].replace('Z', '+00:00'))
                    
    #                 po_date = None
    #                 if order_data.get('po_date'):
    #                     po_date = datetime.fromisoformat(order_data['po_date'].replace('Z', '+00:00'))
                    
    #                 deleted_date = None
    #                 if order_data.get('deleted_date'):
    #                     deleted_date = datetime.fromisoformat(order_data['deleted_date'].replace('Z', '+00:00'))
                    
    #                 # Update or create order
    #                 order, created = OrderData.objects.update_or_create(
    #                     order_id=order_data['order_id'],
    #                     defaults={
    #                         'po_number': order_data.get('po_number'),
    #                         'po_date': po_date,
    #                         'buyer_user_id': order_data['buyer_user_id'],
    #                         'subtotal_amount': order_data['subtotal_amount'],
    #                         'no_of_product': order_data['no_of_product'],
    #                         'address_id': order_data['address_id'],
    #                         'tax': order_data.get('tax'),
    #                         'discount': order_data.get('discount'),
    #                         'coupon_code': order_data.get('coupon_code'),
    #                         'shipping_charges': order_data.get('shipping_charges'),
    #                         'grand_total_amount': order_data['grand_total_amount'],
    #                         'amount_paid_status': order_data['amount_paid_status'],
    #                         'order_status': order_data['order_status'],
    #                         'milestone_status': order_data['milestone_status'],
    #                         'is_delete': order_data['is_delete'],
    #                         'is_active': order_data['is_active'],
    #                         'created_by': order_data['created_by'],
    #                         'updated_by': order_data.get('updated_by'),
    #                         'deleted_by': order_data.get('deleted_by'),
    #                         'deleted_date': deleted_date,
    #                         'po_pdf_path': order_data.get('po_pdf_path'),
    #                         'boldoc': order_data.get('boldoc'),
    #                         'doctype': order_data.get('doctype'),
    #                         'enterprise_id': order_data['enterprise_id'],
    #                         'buyer_po_reference': order_data.get('buyer_po_reference'),
    #                         'buyer_po_note': order_data.get('buyer_po_note'),
    #                         'buyer_name': order_data['buyer_name'],
    #                         'po_numbers_data': order_data.get('poNumbers', []),
    #                         'created_at': created_at,
    #                         'updated_at': updated_at,
    #                     }
    #                 )
                    
    #                 if created:
    #                     synced_count += 1
                        
    #             except Exception as e:
    #                 logger.error(f"Error syncing order {order_data.get('order_id')}: {e}")
    #                 continue
            
    #         logger.info(f"Synced {synced_count} new orders to database")
    #         return synced_count
            
    #     except Exception as e:
    #         logger.error(f"Error syncing orders: {e}")
    #         raise

class DataAnalysisService:
    """Service for data analysis and insights generation"""
    
    def __init__(self):
        self.prosera_api = ProseraAPIService()
    
    def get_orders_dataframe(self, days_back: int = 365) -> pd.DataFrame:
        """Get orders as pandas DataFrame for analysis"""
        cutoff_date = timezone.now() - timedelta(days=days_back)
        
        orders = OrderData.objects.filter(
            created_at__gte=cutoff_date,
            is_delete=False
        ).values()
        
        if not orders:
            return pd.DataFrame()
        
        df = pd.DataFrame(orders)
        df['created_at'] = pd.to_datetime(df['created_at'])
        df['updated_at'] = pd.to_datetime(df['updated_at'])
        
        # Convert numeric columns
        numeric_columns = ['subtotal_amount', 'tax', 'discount', 'shipping_charges', 'grand_total_amount']
        for col in numeric_columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
        
        return df
    
    def generate_summary_stats(self, days_back: int = 30) -> Dict[str, Any]:
        """Generate summary statistics"""
        df = self.get_orders_dataframe(days_back)
        
        if df.empty:
            return {"error": "No data available"}
        
        stats = {
            "total_orders": len(df),
            "total_revenue": float(df['grand_total_amount'].sum()),
            "average_order_value": float(df['grand_total_amount'].mean()),
            "total_products": int(df['no_of_product'].sum()),
            "unique_buyers": df['buyer_user_id'].nunique(),
            "paid_orders": int(df['amount_paid_status'].sum()),
            "payment_rate": float(df['amount_paid_status'].mean() * 100),
            "date_range": {
                "start": df['created_at'].min().isoformat(),
                "end": df['created_at'].max().isoformat()
            }
        }
        
        return stats
    
    def analyze_trends(self, days_back: int = 90) -> Dict[str, Any]:
        """Analyze order trends"""
        df = self.get_orders_dataframe(days_back)
        
        if df.empty:
            return {"error": "No data available"}
        
        # Daily trends
        daily_stats = df.groupby(df['created_at'].dt.date).agg({
            'order_id': 'count',
            'grand_total_amount': 'sum',
            'no_of_product': 'sum'
        }).rename(columns={
            'order_id': 'orders_count',
            'grand_total_amount': 'revenue',
            'no_of_product': 'products_count'
        })
        
        # Calculate growth rates
        recent_period = daily_stats.tail(30)
        previous_period = daily_stats.head(30) if len(daily_stats) >= 60 else daily_stats.head(len(daily_stats)//2)
        
        trends = {
            "daily_average_orders": float(recent_period['orders_count'].mean()),
            "daily_average_revenue": float(recent_period['revenue'].mean()),
            "order_growth_rate": self._calculate_growth_rate(
                previous_period['orders_count'].mean(),
                recent_period['orders_count'].mean()
            ),
            "revenue_growth_rate": self._calculate_growth_rate(
                previous_period['revenue'].mean(),
                recent_period['revenue'].mean()
            ),
            "top_buyers": df.groupby('buyer_name')['grand_total_amount'].sum().nlargest(5).to_dict(),
            "order_status_distribution": df['order_status'].value_counts().to_dict()
        }
        
        return trends
    
    def _calculate_growth_rate(self, old_value: float, new_value: float) -> float:
        """Calculate growth rate percentage"""
        if old_value == 0:
            return 0.0
        return float(((new_value - old_value) / old_value) * 100)
    
    def predict_future_orders(self, days_ahead: int = 30) -> Dict[str, Any]:
        """Simple prediction based on historical trends"""
        df = self.get_orders_dataframe(90)  # Use 90 days of data
        
        if df.empty or len(df) < 7:
            return {"error": "Insufficient data for prediction"}
        
        # Simple moving average prediction
        daily_orders = df.groupby(df['created_at'].dt.date)['order_id'].count()
        recent_average = daily_orders.tail(14).mean()  # Last 2 weeks average
        
        predicted_orders = int(recent_average * days_ahead)
        
        # Revenue prediction
        avg_order_value = df['grand_total_amount'].mean()
        predicted_revenue = float(predicted_orders * avg_order_value)
        
        return {
            "prediction_period_days": days_ahead,
            "predicted_orders": predicted_orders,
            "predicted_revenue": predicted_revenue,
            "confidence": "medium",  # Simple heuristic
            "based_on_days": 14,
            "methodology": "14-day moving average"
        }
    
    def get_manufacturer_insights(self) -> Dict[str, Any]:
        """Analyze manufacturer performance"""
        orders = OrderData.objects.filter(is_delete=False)
        
        manufacturer_stats = {}
        total_orders = 0
        
        for order in orders:
            po_numbers = order.po_numbers_data
            for po_data in po_numbers:
                manufacturer_name = po_data.get('manufacturer_name', 'Unknown')
                if manufacturer_name not in manufacturer_stats:
                    manufacturer_stats[manufacturer_name] = {
                        'order_count': 0,
                        'total_revenue': 0,
                        'po_numbers': []
                    }
                
                manufacturer_stats[manufacturer_name]['order_count'] += 1
                manufacturer_stats[manufacturer_name]['total_revenue'] += float(order.grand_total_amount)
                manufacturer_stats[manufacturer_name]['po_numbers'].append(po_data.get('poNumber'))
                total_orders += 1
        
        # Sort by revenue
        sorted_manufacturers = sorted(
            manufacturer_stats.items(),
            key=lambda x: x[1]['total_revenue'],
            reverse=True
        )
        
        return {
            "total_manufacturers": len(manufacturer_stats),
            "top_manufacturers": dict(sorted_manufacturers[:10]),
            "total_orders_analyzed": total_orders
        }
