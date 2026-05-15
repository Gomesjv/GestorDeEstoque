from django.db.models import Sum, F
from django.utils.formats import number_format
from django.utils import timezone
from brands.models import Brand
from categories.models import Category
from products.models import Product
from outflows.models import Outflow


def get_product_metrics():
    # Produtos totais e ativos (ativos = quantity > 0)
    total_products = Product.objects.count()
    active_products_qs = Product.objects.filter(quantity__gt=0)
    active_products = active_products_qs.count()

    # Valor total em estoque considera apenas produtos com quantidade > 0
    total_value = active_products_qs.aggregate(
        total=Sum(F('cost_price') * F('quantity'))
    )['total'] or 0

    return dict(
        total_products=total_products,
        active_products=active_products,
        total_value=number_format(total_value, decimal_pos=2, force_grouping=True),
    )


def get_sales_metrics():
    total_sales = Outflow.objects.count()

    # Receita total (soma de quantidade * preco de venda)
    total_revenue = Outflow.objects.aggregate(
        total=Sum(F('quantity') * F('product__selling_price'))
    )['total'] or 0

    # Custo total
    total_cost = Outflow.objects.aggregate(
        total=Sum(F('quantity') * F('product__cost_price'))
    )['total'] or 0

    total_profit = (total_revenue or 0) - (total_cost or 0)

    # Vendas hoje (quantidade total vendida hoje)
    today = timezone.now().date()
    today_sales = Outflow.objects.filter(created_at__date=today).aggregate(
        total=Sum('quantity')
    )['total'] or 0

    return dict(
        total_sales=total_sales,
        total_revenue=number_format(total_revenue, decimal_pos=2, force_grouping=True),
        total_profit=number_format(total_profit, decimal_pos=2, force_grouping=True),
        today_sales=today_sales,
    )


def get_daily_sales_data():
    today = timezone.now().date()
    dates = [str(today - timezone.timedelta(days=i)) for i in range(6, -1, -1)]
    values = list()

    for date in dates:
        sales_total = Outflow.objects.filter(
            created_at__date=date
        ).aggregate(
            total_sales=Sum(F('product__selling_price') * F('quantity'))
        )['total_sales'] or 0
        values.append(float(sales_total))

    return dict(
        dates=dates,
        values=values,
    )


def get_daily_sales_quantity_data():
    today = timezone.now().date()
    dates = [str(today - timezone.timedelta(days=i)) for i in range(6, -1, -1)]
    quantities = list()

    for date in dates:
        # Somar a quantidade vendida no dia
        sales_quantity = Outflow.objects.filter(created_at__date=date).aggregate(
            total=Sum('quantity')
        )['total'] or 0
        quantities.append(sales_quantity)

    return dict(
        dates=dates,
        values=quantities,
    )


def get_graphic_product_category_metric():
    categories = Category.objects.all()
    return {category.name: Product.objects.filter(category=category).count() for category in categories}


def get_graphic_product_brand_metric():
    brands = Brand.objects.all()
    return {brand.name: Product.objects.filter(brand=brand).count() for brand in brands}
