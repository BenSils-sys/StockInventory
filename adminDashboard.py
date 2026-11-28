
import tkinter as tk
from tkinter import ttk
import requests

root = tk.Tk()

root.title("StockInventory - Administrative Dashboard")
root.geometry("900x500")

titleLabel = tk.Label(
    root,
    text="StockInventory Administrative Dashboard",
    font=("Arial", 20, "bold")
)

titleLabel.pack(pady=20)

tokenFrame = tk.Frame(root)
tokenFrame.pack(pady=10)

tokenLabel = tk.Label(
    tokenFrame,
    text="API Token:"
)
tokenLabel.pack(side="left", padx=5)

tokenEntry = tk.Entry(
    tokenFrame,
    width=50,
    show="*"
)
tokenEntry.pack(side="left", padx=5)

summaryFrame = tk.Frame(root)
summaryFrame.pack(pady= 10)

totalProductsLabel = tk.Label(
    summaryFrame,
    text="Total Products: 0",
    font=("Arial", 12, "bold")
)
totalProductsLabel.grid(row = 0, column = 0, padx = 30)

totalStockLabel = tk.Label(
    summaryFrame,
    text="Total Stock: 0",
    font=("Arial", 12, "bold")
)
totalStockLabel.grid(row = 0, column = 1, padx = 30)

lowStockLabel = tk.Label(
    summaryFrame,
    text="Low Stock: 0",
    font=("Arial", 12, "bold")
)
lowStockLabel.grid(row = 0, column = 2, padx = 30)

columns = ("ID", "Product Name", "Category", "Price", "Quantity")

productTable = ttk.Treeview(
    root,
    columns = columns,
    show = "headings"
)

for column in columns:
    productTable.heading(column, text = column)
    productTable.column(column, width = 150)

productTable.pack(fill = "both", expand = True, padx =20, pady= 10)


def loadProducts():
    token = tokenEntry.get().strip()

    if not token:
        print("Please enter your API token.")
        return

    headers = {
        "Authorization": f"Token {token}"
    }

    try:
        response = requests.get(
            "http://127.0.0.1:8000/api/products/",
            headers = headers,
            timeout = 10
        )

        response.raise_for_status()
        products = response.json()

        for product in productTable.get_children():
            productTable.delete(product)

        totalProducts = len(products)
        totalStock = sum(product["quantity"] for product in products)
        lowStock = sum(
            1 for product in products
            if product["quantity"] <= product["minimumStock"]
        )

        totalProductsLabel.config(text = f"Total Products: {totalProducts}")
        totalStockLabel.config(text = f"Total Stock: {totalStock}")
        lowStockLabel.config(text = f"Low Stock: {lowStock}")

        for product in products:
            productTable.insert(
                "",
                "end",
                values = (
                    product["id"],
                    product["productName"],
                    product["categoryName"],
                    product["price"],
                    product["quantity"]
                )
            )

    except requests.exceptions.RequestException as error:
        print("API Error:", error)



def updateStock(action):
    token = tokenEntry.get().strip()
    if not token:
        print("Please enter your API token.")
        return

    try:
        productId = int(productIdEntry.get())
        quantity = int(quantityEntry.get())

        if productId <= 0 or quantity <= 0:
            print("Product ID and quantity must be greater than zero.")
            return

        headers = {
            "Authorization": f"Token {token}"
        }

        data = {
            "quantity": quantity
        }

        response = requests.post(
            f"http://127.0.0.1:8000/api/products/{productId}/{action}/",
            headers=headers,
            data=data,
            timeout=10
        )

        if response.status_code != 200:
            print("Stock operation failed.")
            print("Status Code:", response.status_code)
            return

        result = response.json()

        print(result["message"])
        print("New Quantity:", result["newQuantity"])

        loadProducts()

        productIdEntry.delete(0, tk.END)
        quantityEntry.delete(0, tk.END)

    except ValueError:
        print("Please enter valid numbers.")

    except requests.exceptions.RequestException as error:
        print("API Error:", error)


def stockIn():
    updateStock("stockIn")


def stockOut():
    updateStock("stockOut")


loadButton = tk.Button(
    root,
    text="Load Products",
    command=loadProducts
)

loadButton.pack(pady=10)

stockFrame = tk.Frame(root)
stockFrame.pack(pady  = 10)

productIdLabel = tk.Label(
    stockFrame,
    text = "Product ID:"
)
productIdLabel.grid(row=0, column=0, padx=5)

productIdEntry = tk.Entry(
    stockFrame,
    width = 10
)
productIdEntry.grid(row=0, column=1, padx=5)

quantityLabel = tk.Label(
    stockFrame,
    text = "Quantity:"
)
quantityLabel.grid(row=0, column=2, padx=5)

quantityEntry = tk.Entry(
    stockFrame,
    width = 10
)
quantityEntry.grid(row=0, column=3, padx=5)

stockInButton = tk.Button(
    stockFrame,
    text="Stock In",
    command=stockIn
)
stockInButton.grid(row=0, column=4, padx=10)

stockOutButton = tk.Button(
    stockFrame,
    text="Stock Out",
    command=stockOut
)
stockOutButton.grid(row=0, column=5, padx=10)
root.mainloop()
