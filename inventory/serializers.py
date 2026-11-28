from rest_framework import serializers
from .models import Category, Product, StockTransaction

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = "__all__"

class ProductSerializer(serializers.ModelSerializer):
    categoryName = serializers.CharField(
        source = "category.categoryName",
        read_only = True
    )
    class Meta:
        model = Product
        fields = "__all__"

class StockTransactionSerializer(serializers.ModelSerializer):
    productName = serializers.CharField(
        source = "product.productName",
        read_only = True
    )

    username = serializers.CharField(
        source = "user.username",
        read_only = True
    )

    class Meta:
        model = StockTransaction
        fields = "__all__"
        

