from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.overview, name='overview'),

    path('orders/', views.order_list, name='order_list'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),

    path('categories/', views.category_list, name='category_list'),
    path('categories/new/', views.category_form, name='category_create'),
    path('categories/<int:pk>/edit/', views.category_form, name='category_edit'),
    path('categories/<int:pk>/delete/', views.category_delete, name='category_delete'),

    path('packages/', views.package_list, name='package_list'),
    path('packages/new/', views.package_form, name='package_create'),
    path('packages/<int:pk>/edit/', views.package_form, name='package_edit'),
    path('packages/<int:pk>/delete/', views.package_delete, name='package_delete'),

    path('announcements/', views.announcement_list, name='announcement_list'),
    path('announcements/new/', views.announcement_form, name='announcement_create'),
    path('announcements/<int:pk>/edit/', views.announcement_form, name='announcement_edit'),
    path('announcements/<int:pk>/delete/', views.announcement_delete, name='announcement_delete'),

    path('customers/', views.customer_list, name='customer_list'),
]
