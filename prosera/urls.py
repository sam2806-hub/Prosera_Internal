from django.urls import path
from . import views

app_name = 'prosera'

urlpatterns = [
    # Home page
    # path('', views.home, name='home'),
    
    # Bot interface
    path('bot/', views.bot_interface, name='bot_interface'),
    
    # Main Q&A endpoint
    path('ai/insights/ask', views.ask_question, name='ask_question'),
    
    # Data endpoints
    path('api/data/summary/', views.data_summary, name='data_summary'),
    path('api/data/trends/', views.data_trends, name='data_trends'),
    path('api/data/predictions/', views.predictions, name='predictions'),
    path('api/data/manufacturers/', views.manufacturer_insights, name='manufacturer_insights'),
    path('api/data/orders/', views.orders_list, name='orders_list'),
    
    # # Admin endpoints
    # path('api/admin/sync/', views.sync_orders, name='sync_orders'),
    # path('api/admin/report/', views.insights_report, name='insights_report'),
]
