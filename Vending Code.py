import os
import time
import json

DATA_FILE = "vending_data.json"

logo = """ 
__     __             _ _              
\ \   / /__ _ __   __| (_)_ __   __ _  
 \ \ / / _ \ '_ \ / _` | | '_ \ / _` | 
  \ V /  __/ | | | (_| | | | | | (_| | 
   \_/ \___|_| |_|\__,_|_|_| |_|\__, | 
                                |___/  
 __  __            _     _             
|  \/  | __ _  ___| |__ (_)_ __   ___  
| |\/| |/ _` |/ __| '_ \| | '_ \ / _ \ 
| |  | | (_| | (__| | | | | | | |  __/ 
|_|  |_|\__,_|\___|_| |_|_|_| |_|\___| 
"""

class VendingMachine:
    def __init__(self):
        self.default_inventory = {
            "Drinks": {
                "1": {"name": "Coca-cola", "stock": 30, "price": 20, "max": 30},
                "2": {"name": "Pepsi", "stock": 30, "price": 20, "max": 30},
                "3": {"name": "Thumbs-up", "stock": 30, "price": 20, "max": 30},
                "4": {"name": "Sprite", "stock": 30, "price": 20, "max": 30},
                "5": {"name": "7-Up", "stock": 30, "price": 20, "max": 30},
            },
            "Snacks": {
                "1": {"name": "Lays", "stock": 15, "price": 10, "max": 15},
                "2": {"name": "Kurkure", "stock": 15, "price": 10, "max": 15},
                "3": {"name": "Bingo", "stock": 15, "price": 10, "max": 15},
                "4": {"name": "Bhujia", "stock": 15, "price": 10, "max": 15},
                "5": {"name": "Mad Angles", "stock": 15, "price": 10, "max": 15},
            }
        }
        self.inventory = {}
        self.profit = 0
        self.load_data()

    def clear(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump({"inventory": self.inventory, "profit": self.profit}, f, indent=4)

    def load_data(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, "r") as f:
                data = json.load(f)
                self.inventory = data["inventory"]
                self.profit = data["profit"]
            # Patch missing max values
            for category, items in self.default_inventory.items():
                for key, def_item in items.items():
                    if key in self.inventory[category]:
                        if "max" not in self.inventory[category][key]:
                            self.inventory[category][key]["max"] = def_item["max"]
                    else:
                        self.inventory[category][key] = def_item
        else:
            self.inventory = self.default_inventory
            self.profit = 0
            self.save_data()

    def auto_restock(self):
        restocked = False
        for category, items in self.inventory.items():
            for item in items.values():
                if item["stock"] < 1:
                    restocked = True
                    break
            if restocked:
                break

        if restocked:
            for category, items in self.inventory.items():
                for key, item in items.items():
                    item["stock"] = item["max"]
            print("\n♻️ Machine auto-restocked to full capacity!\n")
            self.save_data()

    def show_menu(self, category):
        self.auto_restock()
        print(f"\n--- {category} Menu ---")
        for key, item in self.inventory[category].items():
            print(f"{key}. {item['name']}  - ₹{item['price']} (Stock: {item['stock']})")

    def take_payment(self, amount_due):
        print(f"\nAmount Due: ₹{amount_due}")
        paid = 0

        high_notes = [(500, "₹500"), (200, "₹200"), (100, "₹100")]
        low_notes = [(50, "₹50"), (20, "₹20"), (10, "₹10")]

        while paid < amount_due:
            try:
                print("\nInsert notes (enter quantity of each):")

                if amount_due > 100:
                    for value, label in high_notes:
                        if paid >= amount_due:
                            break
                        qty = input(f"How many {label} notes? (Enter for 0) ")
                        qty = int(qty) if qty.strip() else 0
                        paid += qty * value
                        print(f"Inserted: ₹{qty * value}, Total Paid: ₹{paid}")

                    if paid < amount_due and (amount_due - paid) < 100:
                        for value, label in low_notes:
                            if paid >= amount_due:
                                break
                            qty = input(f"How many {label} notes? (Enter for 0) ")
                            qty = int(qty) if qty.strip() else 0
                            paid += qty * value
                            print(f"Inserted: ₹{qty * value}, Total Paid: ₹{paid}")

                else:
                    for value, label in [(100, "₹100"), (50, "₹50"), (20, "₹20"), (10, "₹10")]:
                        if paid >= amount_due:
                            break
                        qty = input(f"How many {label} notes? (Enter for 0) ")
                        qty = int(qty) if qty.strip() else 0
                        paid += qty * value
                        print(f"Inserted: ₹{qty * value}, Total Paid: ₹{paid}")

            except ValueError:
                print("⚠️ Invalid input. Please enter numbers only.")
                continue

            if paid < amount_due:
                print(f"⚠️ You still need to pay ₹{amount_due - paid}")

        change = paid - amount_due
        self.profit += amount_due
        self.save_data()

        if change > 0:
            print(f"Returning change: ₹{change}")
        return True

    def collect_order(self, category):
        self.show_menu(category)
        choices = input("Enter item numbers separated by space (e.g., 1 2): ").split()

        orders = {}
        cost = 0
        unavailable = []

        for choice in choices:
            if choice not in self.inventory[category]:
                unavailable.append(choice)
                continue

            item = self.inventory[category][choice]

            while True:
                try:
                    qty = int(input(f"How many {item['name']} do you want? "))
                except ValueError:
                    print("⚠️ Invalid number. Try again.")
                    continue

                if qty <= 0:
                    print("⚠️ Quantity must be positive.")
                    continue

                if qty > item["stock"]:
                    print(f"⚠️ Only {item['stock']} {item['name']} available. Please re-enter quantity.")
                else:
                    break

            orders[(category, choice)] = qty
            cost += qty * item["price"]

        if unavailable:
            print(f"⚠️ Invalid items ignored: {', '.join(unavailable)}")

        return orders, cost

    def buy_items(self, selection):
        all_orders = {}
        total_cost = 0

        if selection in ["Drinks", "Both"]:
            orders, cost = self.collect_order("Drinks")
            all_orders.update(orders)
            total_cost += cost

        if selection in ["Snacks", "Both"]:
            orders, cost = self.collect_order("Snacks")
            all_orders.update(orders)
            total_cost += cost

        if not all_orders:
            print("❌ Sorry, no valid orders placed.")
            return

        print("\n🛒 Order Summary:")
        for (category, choice), qty in all_orders.items():
            item = self.inventory[category][choice]
            print(f"{qty} x {item['name']} = ₹{qty * item['price']}")

        print(f"💵 Total Cost: ₹{total_cost}")

        if self.take_payment(total_cost):
            for (category, choice), qty in all_orders.items():
                self.inventory[category][choice]["stock"] -= qty
            self.save_data()
            print("✅ Enjoy your items! Thank you for buying.\n")

    def start(self):
        while True:
            self.clear()
            self.auto_restock()
            print(logo)
            print("======= Welcome to Smart Vending Machine =======")
            print("1. Drinks\n2. Snacks\n3. Both\n4. Check Profit (Admin)\n5. Exit")

            try:
                choice = int(input("Enter your choice: "))
            except ValueError:
                print("Invalid input. Try again.")
                time.sleep(2)
                continue

            if choice == 1:
                self.buy_items("Drinks")
            elif choice == 2:
                self.buy_items("Snacks")
            elif choice == 3:
                self.buy_items("Both")
            elif choice == 4:
                print(f"💰 Total profit: ₹{self.profit}")
            elif choice == 5:
                print("Saving data... Goodbye! 👋")
                self.save_data()
                break
            else:
                print("Invalid choice, please try again.")

            print("\n⏳ Returning to main menu in 5 seconds...")
            time.sleep(5)   # Auto-return to menu


if __name__ == "__main__":
    machine = VendingMachine()
    machine.start()
