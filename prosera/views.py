from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from django.utils import timezone
import json
import logging

from .order_bot import OrderManagementBot, ask_order_question
from .services import DataAnalysisService, ProseraAPIService
from .models import OrderData

logger = logging.getLogger(__name__)

# Initialize services
order_bot = OrderManagementBot()
data_service = DataAnalysisService()
prosera_api = ProseraAPIService()

@api_view(['POST'])
@permission_classes([AllowAny])
def ask_question(request):
    """Direct question-answer API for order management queries"""
    try:
        data = request.data
        question = data.get('question', '').strip()
        enterprise_id = data.get('enterprise_id', 1)
        
        if not question:
            return Response({
                'error': 'Question is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Use the new order bot
        result = order_bot.ask_question(question, enterprise_id)
        
        if 'error' in result:
            return Response({
                'error': result['error'],
                'question': question
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        return Response({
            'question': question,
            'answer': result['answer'],
            'data_summary': result.get('data_summary', {}),
            'timestamp': timezone.now().isoformat()
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in ask_question view: {e}")
        return Response({
            'error': 'Failed to process question',
            'details': str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([AllowAny])
def data_summary(request):
    """Get data summary statistics"""
    try:
        days = int(request.GET.get('days', 100))
        summary = data_service.generate_summary_stats(days)
        
        return Response(summary, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in data_summary view: {e}")
        return Response({
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([AllowAny])
def data_trends(request):
    """Get trend analysis"""
    try:
        days = int(request.GET.get('days', 90))
        trends = data_service.analyze_trends(days)
        
        return Response(trends, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in data_trends view: {e}")
        return Response({
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([AllowAny])
def predictions(request):
    """Get predictions"""
    try:
        days_ahead = int(request.GET.get('days_ahead', 30))
        predictions = data_service.predict_future_orders(days_ahead)
        
        return Response(predictions, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in predictions view: {e}")
        return Response({
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([AllowAny])
def manufacturer_insights(request):
    """Get manufacturer insights"""
    try:
        insights = data_service.get_manufacturer_insights()
        
        return Response(insights, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in manufacturer_insights view: {e}")
        return Response({
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([AllowAny])
def sync_orders(request):
    """Sync orders from Prosera API"""
    try:
        enterprise_id = request.data.get('enterprise_id', 1)
        synced_count = prosera_api.sync_orders_to_db(enterprise_id)
        
        return Response({
            'message': f'Successfully synced {synced_count} orders',
            'synced_count': synced_count
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in sync_orders view: {e}")
        return Response({
            'error': 'Failed to sync orders'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([AllowAny])
def insights_report(request):
    """Generate comprehensive insights report"""
    try:
        enterprise_id = int(request.GET.get('enterprise_id', 1))
        
        # Use the bot to generate a comprehensive report
        report_question = "Generate a comprehensive business report with key insights, trends, and recommendations for our order management data."
        result = order_bot.ask_question(report_question, enterprise_id)
        
        return Response({
            'report': result.get('answer', 'Unable to generate report'),
            'generated_at': timezone.now().isoformat(),
            'data_summary': result.get('data_summary', {})
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in insights_report view: {e}")
        return Response({
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([AllowAny])
def orders_list(request):
    """Get paginated orders list"""
    try:
        page = int(request.GET.get('page', 1))
        per_page = int(request.GET.get('per_page', 20))
        
        orders = OrderData.objects.filter(is_delete=False).order_by('-created_at')
        
        # Simple pagination
        start = (page - 1) * per_page
        end = start + per_page
        paginated_orders = orders[start:end]
        
        orders_data = []
        for order in paginated_orders:
            orders_data.append({
                'order_id': order.order_id,
                'buyer_name': order.buyer_name,
                'grand_total_amount': str(order.grand_total_amount),
                'no_of_product': order.no_of_product,
                'order_status': order.order_status,
                'created_at': order.created_at.isoformat(),
                'po_numbers': order.po_numbers_data
            })
        
        return Response({
            'orders': orders_data,
            'page': page,
            'per_page': per_page,
            'total_count': orders.count()
        }, status=status.HTTP_200_OK)
        
    except Exception as e:
        logger.error(f"Error in orders_list view: {e}")
        return Response({
            'error': 'Internal server error'
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# Home view for testing
def home(request):
    """Home page with basic info"""
    return render(request, 'prosera/home.html', {
        'title': 'Prosera AI Chatbot',
        'description': 'Intelligent order data analysis and insights'
    })

def bot_interface(request):
    """Bot interface page"""
    return render(request, 'prosera/bot_interface.html')
