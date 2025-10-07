from django.db import models
from django.contrib.auth.models import User
import json

class OrderData(models.Model):
    """Model to cache order data from Prosera API"""
    order_id = models.IntegerField(unique=True)
    po_number = models.CharField(max_length=100, null=True, blank=True)
    po_date = models.DateTimeField(null=True, blank=True)
    buyer_user_id = models.IntegerField()
    subtotal_amount = models.DecimalField(max_digits=12, decimal_places=2)
    no_of_product = models.IntegerField()
    address_id = models.IntegerField()
    tax = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    discount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    coupon_code = models.CharField(max_length=50, null=True, blank=True)
    shipping_charges = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    grand_total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    amount_paid_status = models.BooleanField(default=False)
    order_status = models.IntegerField()
    milestone_status = models.IntegerField()
    is_delete = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_by = models.IntegerField()
    updated_by = models.IntegerField(null=True, blank=True)
    deleted_by = models.IntegerField(null=True, blank=True)
    deleted_date = models.DateTimeField(null=True, blank=True)
    po_pdf_path = models.CharField(max_length=500, null=True, blank=True)
    boldoc = models.CharField(max_length=100, null=True, blank=True)
    doctype = models.CharField(max_length=50, null=True, blank=True)
    enterprise_id = models.IntegerField()
    buyer_po_reference = models.CharField(max_length=100, null=True, blank=True)
    buyer_po_note = models.TextField(null=True, blank=True)
    buyer_name = models.CharField(max_length=200)
    po_numbers_data = models.JSONField(default=list, blank=True)  # Store poNumbers array
    
    # Timestamps
    created_at = models.DateTimeField()
    updated_at = models.DateTimeField()
    last_synced = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['order_id']),
            models.Index(fields=['buyer_user_id']),
            models.Index(fields=['enterprise_id']),
            models.Index(fields=['created_at']),
            models.Index(fields=['order_status']),
        ]
    
    def __str__(self):
        return f"Order {self.order_id} - {self.buyer_name}"
    
    @property
    def po_numbers(self):
        """Get formatted PO numbers"""
        return self.po_numbers_data

class DataInsight(models.Model):
    """Model to store generated insights and predictions"""
    INSIGHT_TYPES = [
        ('trend', 'Trend Analysis'),
        ('prediction', 'Prediction'),
        ('summary', 'Summary'),
        ('recommendation', 'Recommendation'),
    ]
    
    insight_type = models.CharField(max_length=20, choices=INSIGHT_TYPES)
    title = models.CharField(max_length=200)
    description = models.TextField()
    data_source = models.CharField(max_length=100)  # e.g., 'orders_last_30_days'
    confidence_score = models.FloatField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.insight_type}: {self.title}"
