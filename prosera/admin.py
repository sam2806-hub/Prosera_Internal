from django.contrib import admin
from .models import OrderData, DataInsight

@admin.register(OrderData)
class OrderDataAdmin(admin.ModelAdmin):
    list_display = ['order_id', 'buyer_name', 'grand_total_amount', 'no_of_product', 'order_status', 'created_at']
    list_filter = ['order_status', 'amount_paid_status', 'is_active', 'created_at']
    search_fields = ['order_id', 'buyer_name', 'po_number']
    readonly_fields = ['last_synced']
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('order_id', 'po_number', 'po_date', 'buyer_name', 'buyer_user_id')
        }),
        ('Financial Details', {
            'fields': ('subtotal_amount', 'tax', 'discount', 'shipping_charges', 'grand_total_amount', 'amount_paid_status')
        }),
        ('Order Details', {
            'fields': ('no_of_product', 'order_status', 'milestone_status', 'address_id')
        }),
        ('Enterprise & References', {
            'fields': ('enterprise_id', 'buyer_po_reference', 'buyer_po_note', 'po_numbers_data')
        }),
        ('Status & Tracking', {
            'fields': ('is_active', 'is_delete', 'created_by', 'updated_by', 'deleted_by', 'deleted_date')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'last_synced')
        })
    )

@admin.register(DataInsight)
class DataInsightAdmin(admin.ModelAdmin):
    list_display = ['title', 'insight_type', 'data_source', 'confidence_score', 'created_at', 'expires_at']
    list_filter = ['insight_type', 'created_at', 'expires_at']
    search_fields = ['title', 'description', 'data_source']
    readonly_fields = ['created_at']

