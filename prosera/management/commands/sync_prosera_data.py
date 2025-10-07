from django.core.management.base import BaseCommand, CommandError
from prosera.services import ProseraAPIService
import logging

logger = logging.getLogger(__name__)

class Command(BaseCommand):
    help = 'Sync order data from Prosera API to local database'

    def add_arguments(self, parser):
        parser.add_argument(
            '--enterprise-id',
            type=int,
            default=1,
            help='Enterprise ID to sync data for (default: 1)'
        )
        parser.add_argument(
            '--force',
            action='store_true',
            help='Force sync even if recent data exists'
        )

    def handle(self, *args, **options):
        enterprise_id = options['enterprise_id']
        force = options['force']
        
        self.stdout.write(
            self.style.SUCCESS(f'Starting data sync for enterprise {enterprise_id}...')
        )
        
        try:
            api_service = ProseraAPIService()
            synced_count = api_service.sync_orders_to_db(enterprise_id)
            
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully synced {synced_count} orders from Prosera API'
                )
            )
            
        except Exception as e:
            logger.error(f'Error syncing data: {e}')
            raise CommandError(f'Failed to sync data: {e}')
