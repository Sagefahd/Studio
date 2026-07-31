"""Simple session-based shopping cart for package selection before checkout."""
from decimal import Decimal

from catalog.models import Package

SESSION_KEY = 'cart'


class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(SESSION_KEY)
        if cart is None:
            cart = self.session[SESSION_KEY] = {}
        self.cart = cart

    def add(self, package: Package, quantity: int = 1):
        pid = str(package.id)
        if pid in self.cart:
            self.cart[pid] += quantity
        else:
            self.cart[pid] = quantity
        self.save()

    def set_quantity(self, package_id, quantity: int):
        pid = str(package_id)
        if quantity <= 0:
            self.remove(package_id)
        else:
            self.cart[pid] = quantity
            self.save()

    def remove(self, package_id):
        pid = str(package_id)
        if pid in self.cart:
            del self.cart[pid]
            self.save()

    def clear(self):
        self.session[SESSION_KEY] = {}
        self.save()

    def save(self):
        self.session[SESSION_KEY] = self.cart
        self.session.modified = True

    def __iter__(self):
        package_ids = self.cart.keys()
        packages = Package.objects.filter(id__in=package_ids)
        packages_map = {str(p.id): p for p in packages}
        for pid, qty in self.cart.items():
            package = packages_map.get(pid)
            if not package:
                continue
            yield {'package': package, 'quantity': qty, 'subtotal': package.price * qty}

    def __len__(self):
        return sum(self.cart.values())

    @property
    def total(self) -> Decimal:
        return sum((item['subtotal'] for item in self), Decimal('0.00'))

    @property
    def is_empty(self):
        return len(self.cart) == 0
