from django.contrib import admin
from .models import Package, PackageFeature, ServiceCategory


class PackageFeatureInline(admin.TabularInline):
    model = PackageFeature
    extra = 3


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'order']
    list_editable = ['is_active', 'order']
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Package)
class PackageAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'price', 'is_active', 'is_featured', 'created_at']
    list_filter = ['category', 'is_active', 'is_featured']
    search_fields = ['name', 'description']
    list_editable = ['is_active', 'is_featured']
    prepopulated_fields = {'slug': ('name',)}
    inlines = [PackageFeatureInline]
