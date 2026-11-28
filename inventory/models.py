from django.db import models

class Category(models.Model):
    categoryName = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.categoryName


class Product(models.Model):
    productName = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField(default=0)
    minimumStock = models.PositiveIntegerField(default=5)

    def __str__(self):
        return self.productName

class StockTransaction(models.Model):
    TRANSACTION_TYPES = [
        ("STOCK_IN", "Stock-in"),
        ("STOCK_OUT", "Stock-out"),
    ]

    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    transaction_type = models.CharField(max_length=50, choices=TRANSACTION_TYPES)

    quantity = models.PositiveIntegerField()
    date = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(
        "auth.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    def __str__(self):
        return f"{self.product.productName} - {self.transaction_type}"