from django.core.management.base import BaseCommand
from prosera.ai_service import ProseraAIChatbot
from prosera.services import DataAnalysisService
from prosera.models import DataInsight
from datetime import datetime, timedelta
from django.utils import timezone

class Command(BaseCommand):
    help = 'Generate and cache data insights using AI'

    def add_arguments(self, parser):
        parser.add_argument(
            '--days',
            type=int,
            default=30,
            help='Number of days to analyze (default: 30)'
        )
        parser.add_argument(
            '--type',
            choices=['summary', 'trends', 'predictions', 'all'],
            default='all',
            help='Type of insights to generate'
        )

    def handle(self, *args, **options):
        days = options['days']
        insight_type = options['type']
        
        self.stdout.write(
            self.style.SUCCESS(f'Generating insights for last {days} days...')
        )
        
        try:
            chatbot = ProseraAIChatbot()
            data_service = DataAnalysisService()
            
            insights_generated = 0
            
            if insight_type in ['summary', 'all']:
                summary = data_service.generate_summary_stats(days)
                if 'error' not in summary:
                    DataInsight.objects.update_or_create(
                        insight_type='summary',
                        data_source=f'orders_last_{days}_days',
                        defaults={
                            'title': f'Order Summary - Last {days} Days',
                            'description': f'Total Orders: {summary.get("total_orders", 0)}, Revenue: ${summary.get("total_revenue", 0):,.2f}',
                            'metadata': summary,
                            'expires_at': timezone.now() + timedelta(hours=6)
                        }
                    )
                    insights_generated += 1
            
            if insight_type in ['trends', 'all']:
                trends = data_service.analyze_trends(days)
                if 'error' not in trends:
                    DataInsight.objects.update_or_create(
                        insight_type='trend',
                        data_source=f'trends_last_{days}_days',
                        defaults={
                            'title': f'Trend Analysis - Last {days} Days',
                            'description': f'Order Growth: {trends.get("order_growth_rate", 0):+.1f}%, Revenue Growth: {trends.get("revenue_growth_rate", 0):+.1f}%',
                            'metadata': trends,
                            'expires_at': timezone.now() + timedelta(hours=12)
                        }
                    )
                    insights_generated += 1
            
            if insight_type in ['predictions', 'all']:
                predictions = data_service.predict_future_orders(30)
                if 'error' not in predictions:
                    DataInsight.objects.update_or_create(
                        insight_type='prediction',
                        data_source='future_30_days',
                        defaults={
                            'title': 'Order Predictions - Next 30 Days',
                            'description': f'Predicted Orders: {predictions.get("predicted_orders", 0)}, Revenue: ${predictions.get("predicted_revenue", 0):,.2f}',
                            'metadata': predictions,
                            'confidence_score': 0.75,  # Medium confidence
                            'expires_at': timezone.now() + timedelta(days=1)
                        }
                    )
                    insights_generated += 1
            
            # Generate AI report
            if insight_type == 'all':
                report = chatbot.generate_insights_report(days)
                DataInsight.objects.update_or_create(
                    insight_type='recommendation',
                    data_source=f'ai_report_{days}_days',
                    defaults={
                        'title': f'AI Business Report - Last {days} Days',
                        'description': report[:200] + '...' if len(report) > 200 else report,
                        'metadata': {'full_report': report},
                        'expires_at': timezone.now() + timedelta(days=1)
                    }
                )
                insights_generated += 1
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully generated {insights_generated} insights'
                )
            )
            
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'Error generating insights: {e}')
            )
