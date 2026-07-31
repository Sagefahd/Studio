from django.shortcuts import get_object_or_404, render

from .models import Package, ServiceCategory


def package_list(request):
    categories = ServiceCategory.objects.filter(is_active=True).prefetch_related('packages')
    selected_category = request.GET.get('category')
    packages = Package.objects.filter(is_active=True).select_related('category').prefetch_related('features')
    if selected_category:
        packages = packages.filter(category__slug=selected_category)
    return render(request, 'catalog/package_list.html', {
        'categories': categories,
        'packages': packages,
        'selected_category': selected_category,
    })


def category_detail(request, slug):
    category = get_object_or_404(ServiceCategory, slug=slug, is_active=True)
    packages = category.packages.filter(is_active=True).prefetch_related('features')
    return render(request, 'catalog/category_detail.html', {'category': category, 'packages': packages})


def package_detail(request, slug):
    package = get_object_or_404(Package.objects.select_related('category').prefetch_related('features'), slug=slug, is_active=True)
    related = Package.objects.filter(category=package.category, is_active=True).exclude(pk=package.pk)[:3]
    return render(request, 'catalog/package_detail.html', {'package': package, 'related': related})
