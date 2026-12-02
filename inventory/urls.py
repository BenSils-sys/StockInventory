from django.urls import path
from . import views

urlpatterns = [
    path("", views.StockInventoryLoginView.as_view(), name = "login"),
    path("dashboard/", views.dashbooard, name = "dashboard"),
    path("low-stock/", views.lowStockProducts, name="lowStockProducts"),
    path("logout/", views.StockInventoryLogoutView.as_view(), name = "logout"),
    path("products/", views.productList, name="productList"),
    path("products/add/", views.addProduct, name="addProduct"),
    path("products/edit/<int:productId>/", views.editProduct, name = "editProduct"),
    path("products/delete/<int:productId>/", views.deleteProduct, name="deleteProduct"),
    path("products/stock-in/<int:productId>/", views.stockIn, name = "stockIn"),
    path("products/stock-out/<int:productId>/", views.stockOut, name = "stockOut"),
    path("transactions/", views.transactionHistory, name = "transactionHistory"),
]