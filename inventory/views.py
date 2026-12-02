from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import reverse_lazy
from django.db import models, transaction
from django.db.models import Sum
from .models import Product, Category, StockTransaction
from django.shortcuts import render, redirect, get_object_or_404
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.authentication import TokenAuthentication
from .serializers import (CategorySerializer, ProductSerializer, StockTransactionSerializer)
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from django.db.models import ProtectedError

class StockInventoryLoginView(LoginView):
    template_name = "inventory/login.html"
    redirect_authenticated_user = True

class StockInventoryLogoutView(LogoutView):
    next_page = reverse_lazy("login")

@login_required
def dashbooard(request):
    totalProducts = Product.objects.count()

    totalStock = Product.objects.aggregate(total=Sum("quantity"))["total"] or 0

    lowStock = Product.objects.filter(
        quantity__lte = models.F("minimumStock")
    ).count()

    context = {
        "TotalProducts": totalProducts,
        "TotalStock": totalStock,
        "LowStock": lowStock
    }

    return render(request, "inventory/dashboard.html", context)


@login_required
def lowStockProducts(request):
    products = Product.objects.filter(
        quantity__lte=models.F("minimumStock")
    ).order_by("productName")

    return render(request, "inventory/lowStockProducts.html", {
        "products": products
    })

@login_required
def productList(request):
    products = Product.objects.all()

    context = {
        "products": products
    }

    return render(request, "inventory/productList.html", context)

@login_required
def addProduct(request):
    categories = Category.objects.all()

    if request.method == "POST":
        productName = request.POST.get("productName")
        categoryId = request.POST.get("category")
        price = request.POST.get("price")
        quantity = request.POST.get("quantity")
        minimumStock = request.POST.get("minimumStock")

        category = Category.objects.get(id=categoryId)

        Product.objects.create(
            productName = productName,
            category = category,
            price = price,
            quantity = quantity,
            minimumStock = minimumStock
        )

        return redirect("productList")

    context = {
        "categories": categories
    }

    return render(request, "inventory/addProduct.html", context)


@login_required
def editProduct(request, productId):
    product = Product.objects.get(id = productId)
    categoies = Category.objects.all()

    if request.method == "POST":
        product.productName = request.POST.get("productName")
        categoryId = request.POST.get("category")
        product.category = Category.objects.get(id = categoryId)
        product.price = request.POST.get("price")
        product.quantity = request.POST.get("quantity")
        product.minimumStock = request.POST.get("minimumStock")
        product.save()

        return redirect("productList")

    context = {
        "product": product,
        "categories": categoies
    }

    return render(request, "inventory/editProduct.html", context)

@login_required
def deleteProduct(request, productId):
    product = Product.objects.get(id = productId)
    error = ""

    if request.method == "POST":
        try:
            product.delete()
            return redirect("productList")
        except ProtectedError:
            error = "This product has existing transaction records and cannot be deleted."

    context = {
        "product": product,
        "error": error
    }

    return render(request, "inventory/deleteProduct.html", context)

@login_required
def stockIn(request, productId):
    product = get_object_or_404(Product, id=productId)
    error = ""

    if request.method == "POST":
        quantity = request.POST.get("quantity")

        if not quantity or not quantity.isdigit() or int(quantity) <= 0:
            error = "Please enter a valid quantity"

        else:
            quantity = int(quantity)

            with transaction.atomic():
                product = Product.objects.select_for_update().get(id=productId)
                product.quantity += quantity
                product.save()

                StockTransaction.objects.create(
                    product=product,
                    transaction_type="STOCK_IN",
                    quantity=quantity,
                    user=request.user
                )

            return redirect("productList")

    context = {
        "product": product,
        "error": error
    }

    return render(request, "inventory/stockIn.html", context)


@login_required
def stockOut(request, productId):
    product = get_object_or_404(Product, id = productId)
    error = ""

    if request.method == "POST":
        quantity = request.POST.get("quantity")

        if not quantity or not quantity.isdigit() or int(quantity) <= 0:
            error = "Please enter a valid quantity"

        else: 
            quantity = int(quantity)

            with transaction.atomic():
                product = Product.objects.select_for_update().get(id = productId)

                if quantity > product.quantity:
                    error = "There is not enough stock available"
                else:
                    product.quantity -= quantity
                    product.save()

                    StockTransaction.objects.create(
                        product = product,
                        transaction_type = "STOCK_OUT",
                        quantity = quantity,
                        user = request.user
                    )

            if not error:
                return redirect("productList")

    context = {
        "product": product,
        "error": error
    }

    return render(request, "inventory/stockOut.html", context)


@login_required
def transactionHistory(request):
    transactions = StockTransaction.objects.all().order_by("-date")

    context = {
        "transactions": transactions
    }

    return render(request, "inventory/transactionHistory.html", context)

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]

    @action(detail = True, methods = ["post"])
    def stockIn(self, request, pk = None):
        product = self.get_object()

        try: 
            quantity = int(request.data.get("quantity", 0))

            if quantity <= 0:
                return Response({"error": "Quantity must be greater than 0" }, status = status.HTTP_400_BAD_REQUEST)

            with transaction.atomic():
                product = Product.objects.select_for_update().get(pk = product.pk)
                product.quantity += quantity
                product.save()

                StockTransaction.objects.create(
                    product = product,
                    transaction_type = "STOCK_IN",
                    quantity = quantity,
                    user = request.user

                )

            return Response({
                "message": "Stock in success",
                "newQuantity": product.quantity
            })


        except ValueError:
            return Response({"error": "Please enter a valid quantity"}, status = status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=["post"])
    def stockOut(self, request, pk=None):
        product = self.get_object()

        try:
            quantity = int(request.data.get("quantity", 0))

            if quantity <= 0:
                return Response(
                    {"error": "Quantity must be greater than zero."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            with transaction.atomic():
                    product = Product.objects.select_for_update().get(pk=product.pk)

                    if quantity > product.quantity:
                        return Response(
                            {"error": "Insufficient stock."},
                            status=status.HTTP_400_BAD_REQUEST
                        )

                    product.quantity -= quantity
                    product.save()

                    StockTransaction.objects.create(
                        product=product,
                        transaction_type="STOCK_OUT",
                        quantity=quantity,
                        user=request.user
                    )

            return Response({
                "message": "Stock-out successful.",
                "newQuantity": product.quantity
            })

        except ValueError:
            return Response(
                {"error": "Please enter a valid quantity."}, status=status.HTTP_400_BAD_REQUEST)
        
        except Exception as error:
            return Response(
                {
                    "error": str(error),
                    "type": type(error).__name__
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class StockTransactionViewSet(viewsets.ModelViewSet):
    queryset = StockTransaction.objects.all().order_by("-date")
    serializer_class = StockTransactionSerializer
    authentication_classes = [TokenAuthentication]
    permission_classes = [IsAuthenticated]