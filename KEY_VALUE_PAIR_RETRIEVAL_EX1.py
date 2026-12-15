
# ==========================================================
# NoSQL KEY-VALUE DATABASE - ONLINE SHOPPING CART
# JSON Document Representation
# ==========================================================

import json

# STEP 1: Original Relational Tables

Customer = [
    {"CustomerID": "C101", "CustomerName": "Alice"},
    {"CustomerID": "C102", "CustomerName": "Bob"}
]

Product = [
    {"ProductID": "P01", "ProductName": "Laptop",
     "UnitPrice": 900},
    {"ProductID": "P02", "ProductName": "Mouse",
     "UnitPrice": 25},
    {"ProductID": "P03", "ProductName": "Keyboard",
     "UnitPrice": 75}
]

Cart = [
    {"CartID": "CT01", "CustomerID": "C101"},
    {"CartID": "CT02", "CustomerID": "C102"}
]

CartItem = [
    {"CartID": "CT01", "ProductID": "P01",
     "Quantity": 1},
    {"CartID": "CT01", "ProductID": "P02",
     "Quantity": 2},
    {"CartID": "CT02", "ProductID": "P03",
     "Quantity": 1}
]

# ==========================================================
# STEP 2: Convert Relational Tables to Key-Value Documents
# ==========================================================

# Create a dictionary to represent the key-value database
ShoppingCartDB = {}

for customer in Customer:

    customer_id = customer["CustomerID"]

    # Create a JSON-compatible document
    document = {
        "CustomerID": customer_id,
        "CustomerName": customer["CustomerName"],
        "Items": []
    }

    # Find the customer's cart
    for cart in Cart:

        if cart["CustomerID"] == customer_id:

            document["CartID"] = cart["CartID"]

            # Find items in this cart
            for item in CartItem:

                if item["CartID"] == cart["CartID"]:

                    # Find matching product information
                    for product in Product:

                        if item["ProductID"] == product["ProductID"]:

                            document["Items"].append({
                                "ProductID": product["ProductID"],
                                "ProductName": product["ProductName"],
                                "Quantity": item["Quantity"],
                                "UnitPrice": product["UnitPrice"]
                            })

    # Store the document under the CustomerID key
    ShoppingCartDB[customer_id] = document

# ==========================================================
# STEP 3: Display the Key-Value Database in JSON Format
# ==========================================================

print("\n===== KEY-VALUE DATABASE =====")

print(json.dumps(ShoppingCartDB, indent=4))

# ==========================================================
# STEP 4: Save the Database as a JSON File
# ==========================================================

with open("ShoppingCartDB.json", "w") as file:
    json.dump(ShoppingCartDB, file, indent=4)

print("\nDatabase saved as ShoppingCartDB.json")

# ==========================================================
# STEP 5: Retrieve Alice's Shopping Cart Using get()
# ==========================================================

print("\n===== ALICE'S SHOPPING CART =====")

alice_cart = ShoppingCartDB.get("C101")

print(json.dumps(alice_cart, indent=4))

# ==========================================================
# STEP 6: Retrieve Bob's Shopping Cart Using get()
# ==========================================================

print("\n===== BOB'S SHOPPING CART =====")

bob_cart = ShoppingCartDB.get("C102")

print(json.dumps(bob_cart, indent=4))

# ==========================================================
# STEP 7: Interactive Retrieval in Spyder Console
# ==========================================================

print("\n===== INTERACTIVE CART RETRIEVAL =====")
print("Enter C101 for Alice or C102 for Bob.")
print("Enter Q to quit.")

while True:

    customer_id = input("\nEnter CustomerID: ").strip().upper()

    if customer_id == "Q":
        print("Program terminated.")
        break

    result = ShoppingCartDB.get(customer_id)

    if result is not None:
        print(json.dumps(result, indent=4))
    else:
        print("Customer not found.")


#ShoppingCartDB.get("C101")
#ShoppingCartDB.get("C102")