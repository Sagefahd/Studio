from django.urls import path
from . import views

app_name = 'catalog'

urlpatterns = [
    path('', views.package_list, name='package_list'),
    path('category/<slug:slug>/', views.category_detail, name='category_detail'),
    path('<slug:slug>/', views.package_detail, name='package_detail'),
]
