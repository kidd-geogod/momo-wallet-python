"""
MoMo Wallet - Lab 3 (Python, Level 200)
Name: [Ofei-Acquah George]
Index No: [2526403444]
"""

import json
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk, simpledialog

DATA_FILE = "momo_data.json"
MERCHANT_FEE_RATE = 0.01  # merchants pay 1% on money going out


# ---------------- Part 1: Custom exception ----------------

class InsufficientFundsError(Exception):
    """Raised when an account does not have enough money."""
    pass


# ---------------- Part 2: Model classes ----------------

class Transaction:
    """One line in an account's history."""

    def __init__(self, kind, amount, fee, balance_after, note="", time=None):
        self.kind = kind  # "Deposit", "Withdraw", "Sent", "Received", "Airtime"
        self.amount = amount
        self.fee = fee
        self.balance_after = balance_after
        self.note = note
        self.time = time or datetime.now().strftime("%d %b %H:%M")

    def to_dict(self):
        return {"kind": self.kind, "amount": self.amount, "fee": self.fee,
                "balance_after": self.balance_after, "note": self.note,
                "time": self.time}

    def __str__(self):
        return f"{self.time} {self.kind:<8} GHC {self.amount:>8.2f} bal GHC {self.balance_after:.2f}"


class Account:
    """A personal mobile money account."""

    def __init__(self, name, phone, balance=0.0, pin="1234"):
        self.name = name
        self.phone = phone
        self.balance = balance
        # [EXTENSION] Added default PIN "1234"
        self.pin = pin
        self.history = []

    def fee_for(self, amount):
        """Personal accounts pay no fee."""
        return 0.0

    def account_type(self):
        return "Personal"

    def _check_amount(self, amount):
        if amount <= 0:
            raise ValueError("Amount must be more than zero")

    def deposit(self, amount, kind="Deposit", note=""):
        self._check_amount(amount)
        self.balance = round(self.balance + amount, 2)
        self.history.append(Transaction(kind, amount, 0.0, self.balance, note))

    def withdraw(self, amount, kind="Withdraw", note=""):
        self._check_amount(amount)
        fee = self.fee_for(amount)
        total = round(amount + fee, 2)
        if total > self.balance:
            raise InsufficientFundsError(
                f"You need GHC {total:.2f}; but your balance is GHC {self.balance:.2f}")
        self.balance = round(self.balance - total, 2)
        self.history.append(Transaction(kind, amount, fee, self.balance, note))

    def transfer_to(self, other, amount):
        if other is self:
            raise ValueError("You cannot send money to yourself")
        self.withdraw(amount, kind="Sent", note=f"to {other.name}")
        other.deposit(amount, kind="Received", note=f"from {self.name}")

    def to_dict(self):
        return {"type": "personal", "name": self.name, "phone": self.phone,
                "balance": self.balance, "pin": self.pin,  # [EXTENSION] Save PIN
                "history": [t.to_dict() for t in self.history]}

    def __str__(self):
        return f"{self.name} ({self.phone}) - GHC {self.balance:.2f}"


class MerchantAccount(Account):
    """A business account: same as Account, but pays a fee on money going out."""

    def __init__(self, name, phone, business, balance=0.0, pin="1234"):
        super().__init__(name, phone, balance, pin)  # [EXTENSION] pass pin
        self.business = business

    def fee_for(self, amount):
        return round(amount * MERCHANT_FEE_RATE, 2)

    def account_type(self):
        return "Merchant"

    def to_dict(self):
        data = super().to_dict()
        data["type"] = "merchant"
        data["business"] = self.business
        return data

    def __str__(self):
        return f"{self.business} [Merchant] ({self.phone}) - GHC {self.balance:.2f}"


# ---------------- Part 3: Saving and loading ----------------

def account_from_dict(data):
    """Build the right kind of account from saved data."""
    # [EXTENSION] Handle backwards compatibility if old data didn't have a PIN
    pin = data.get("pin", "1234")

    if data["type"] == "merchant":
        account = MerchantAccount(data["name"], data["phone"], data["business"], data["balance"], pin)
    else:
        account = Account(data["name"], data["phone"], data["balance"], pin)
    account.history = [Transaction(**t) for t in data["history"]]
    return account


def save_accounts(accounts):
    with open(DATA_FILE, "w") as file:
        json.dump([a.to_dict() for a in accounts.values()], file, indent=2)


def load_accounts():
    """Return a dictionary {phone: account}. Makes 3 demo accounts on the first run."""
    try:
        with open(DATA_FILE, "r") as file:
            data = json.load(file)
            accounts = [account_from_dict(d) for d in data]
    except (FileNotFoundError, json.JSONDecodeError):
        accounts = [
            Account("Bombele", "0244557766", 500.0),
            Account("Mbuemo", "055220099", 200.0),
            MerchantAccount("Adjoa Tee", "020674906", "Auntie Akos Chop Bar", 1000.0)
        ]
    return {a.phone: a for a in accounts}


# ---------------- Part 4: The app (GUI) ----------------

class MoMoApp:
    """The window. Everything the GUI needs lives on self, so no global."""

    def __init__(self, root):
        self.root = root
        self.accounts = load_accounts()
        self.current = None

        root.title("MoMo Wallet")
        root.configure(bg="#fff8e1")
        root.resizable(False, False)

        tk.Label(root, text="MoMo Wallet", font=("Segoe UI", 22, "bold"),
                 fg="#1a237e", bg="#fff8e1").pack(pady=(12, 4))

        top = tk.Frame(root, bg="#fff8e1")
        top.pack(pady=4)

        tk.Label(top, text="Account:", bg="#fff8e1").pack(side="left")
        self.picker = ttk.Combobox(top, width=48, state="readonly")
        self.picker.pack(side="left", padx=6)
        self.picker.bind("<<ComboboxSelected>>", self.on_pick)

        # [EXTENSION] Register New Account button
        tk.Button(top, text="+ New Account", bg="#4caf50", fg="white",
                  command=self.open_register_window).pack(side="left", padx=5)

        card = tk.Frame(root, bg="#ffcc00", padx=20, pady=12)
        card.pack(padx=20, pady=8, fill="x")
        self.name_label = tk.Label(card, text="", font=("Segoe UI", 12, "bold"), bg="#ffcc00")
        self.name_label.pack(anchor="w")
        self.balance_label = tk.Label(card, text="", font=("Segoe UI", 26, "bold"), bg="#ffcc00")
        self.balance_label.pack(anchor="w")

        form = tk.Frame(root, bg="#fff8e1")
        form.pack(pady=6)

        tk.Label(form, text="Amount (GHC):", bg="#fff8e1").grid(row=0, column=0, sticky="e", pady=3)
        self.amount_entry = tk.Entry(form, width=18)
        self.amount_entry.grid(row=0, column=1, padx=6)

        tk.Label(form, text="Send to (phone):", bg="#fff8e1").grid(row=1, column=0, sticky="e", pady=3)
        self.phone_entry = tk.Entry(form, width=18)
        self.phone_entry.grid(row=1, column=1, padx=6)

        buttons = tk.Frame(root, bg="#fff8e1")
        buttons.pack(pady=6)

        # [EXTENSION] Added Airtime button to the loop
        for text, command in (("Deposit", self.on_deposit),
                              ("Withdraw", self.on_withdraw),
                              ("Send", self.on_send),
                              ("Buy Airtime", self.on_airtime)):
            tk.Button(buttons, text=text, width=10, command=command,
                      bg="#1a237e", fg="white").pack(side="left", padx=5)

        columns = ("time", "kind", "amount", "fee", "balance", "note")
        self.table = ttk.Treeview(root, columns=columns, show="headings", height=8)
        for col, width in zip(columns, (100, 80, 75, 55, 80, 150)):
            self.table.heading(col, text=col.title())
            self.table.column(col, width=width, anchor="center")
        self.table.pack(padx=20, pady=(6, 16))

        self.refresh_picker()
        if self.picker["values"]:
            self.picker.current(0)
            self.on_pick()

    # ----- helpers -----

    def refresh_picker(self):
        self.phones = list(self.accounts.keys())
        self.picker["values"] = [str(self.accounts[p]) for p in self.phones]

    def read_amount(self):
        """Read the amount box as a float, or raise ValueError."""
        text = self.amount_entry.get().strip()
        try:
            return float(text)
        except ValueError:
            raise ValueError(f"'{text}' is not a valid amount")

    def refresh(self):
        """Show the current account's details and history, then save."""
        acc = self.current
        if not acc:
            return

        self.name_label.config(text=f"{acc.name} · {acc.phone} · {acc.account_type()}")
        self.balance_label.config(text=f"GHC {acc.balance:.2f}")
        self.table.delete(*self.table.get_children())
        for t in reversed(acc.history):
            self.table.insert("", "end", values=(t.time, t.kind, f"{t.amount:.2f}",
                                                 f"{t.fee:.2f}", f"{t.balance_after:.2f}", t.note))
        index = self.picker.current()
        self.refresh_picker()
        self.picker.current(index)
        self.amount_entry.delete(0, "end")
        save_accounts(self.accounts)

    # ----- [EXTENSION] New Account Window -----

    def open_register_window(self):
        """Opens a Toplevel window to register a new account."""
        win = tk.Toplevel(self.root)
        win.title("Register New Account")
        win.geometry("300x250")
        win.configure(bg="#fff8e1")
        win.grab_set()  # Make it modal

        tk.Label(win, text="Name:", bg="#fff8e1").pack(pady=(10, 0))
        name_entry = tk.Entry(win, width=30)
        name_entry.pack()

        tk.Label(win, text="Phone:", bg="#fff8e1").pack(pady=(5, 0))
        phone_entry = tk.Entry(win, width=30)
        phone_entry.pack()

        tk.Label(win, text="4-Digit PIN:", bg="#fff8e1").pack(pady=(5, 0))
        pin_entry = tk.Entry(win, width=30, show="*")
        pin_entry.pack()

        tk.Label(win, text="Account Type:", bg="#fff8e1").pack(pady=(5, 0))
        type_var = tk.StringVar(value="Personal")
        type_combo = ttk.Combobox(win, textvariable=type_var, values=["Personal", "Merchant"], state="readonly")
        type_combo.pack()

        def save_new_account():
            name = name_entry.get().strip()
            phone = phone_entry.get().strip()
            pin = pin_entry.get().strip()

            if not name or not phone or not pin:
                messagebox.showerror("Error", "All fields are required", parent=win)
                return

            if phone in self.accounts:
                messagebox.showerror("Error", f"Phone number {phone} already exists!", parent=win)
                return

            if len(pin) != 4 or not pin.isdigit():
                messagebox.showerror("Error", "PIN must be exactly 4 digits", parent=win)
                return

            if type_var.get() == "Merchant":
                new_acc = MerchantAccount(name, phone, "New Business", 0.0, pin)
            else:
                new_acc = Account(name, phone, 0.0, pin)

            self.accounts[phone] = new_acc
            save_accounts(self.accounts)
            self.refresh_picker()

            # Select the newly created account
            self.picker.current(len(self.phones) - 1)
            self.on_pick()
            win.destroy()
            messagebox.showinfo("Success", "Account created successfully!")

        tk.Button(win, text="Register", bg="#4caf50", fg="white", command=save_new_account).pack(pady=15)

    # ----- event handlers -----

    def on_pick(self, event=None):
        self.current = self.accounts[self.phones[self.picker.current()]]
        self.refresh()

    def run_safely(self, action):
        """Run an action and turn any error into a friendly message box."""
        try:
            action()
            self.refresh()
        except InsufficientFundsError as error:
            messagebox.showerror("Insufficient funds", str(error))
        except ValueError as error:
            messagebox.showerror("Check your input", str(error))

    # [EXTENSION] PIN Verification Helper
    def verify_pin(self):
        """Asks for PIN and verifies it. Returns True if correct."""
        if not self.current:
            return False
        pin = simpledialog.askstring("Security Check", "Enter your 4-digit PIN:", show="*", parent=self.root)
        if pin is None:  # User cancelled
            return False
        if pin != self.current.pin:
            messagebox.showerror("Error", "Incorrect PIN. Transaction cancelled.")
            return False
        return True

    def on_deposit(self):
        self.run_safely(lambda: self.current.deposit(self.read_amount()))

    def on_withdraw(self):
        # [EXTENSION] Check PIN first
        if self.verify_pin():
            self.run_safely(lambda: self.current.withdraw(self.read_amount()))

    def on_send(self):
        def send():
            phone = self.phone_entry.get().strip()
            if phone not in self.accounts:
                raise ValueError(f"No MoMo account with number {phone}")
            self.current.transfer_to(self.accounts[phone], self.read_amount())

        # [EXTENSION] Check PIN first
        if self.verify_pin():
            self.run_safely(send)

    # [EXTENSION] Airtime logic
    def on_airtime(self):
        def buy_airtime():
            amount = self.read_amount()
            # We reuse the withdraw logic, but pass the specific 'kind' and 'note'
            self.current.withdraw(amount, kind="Airtime", note="Airtime Purchase")

        if self.verify_pin():
            self.run_safely(buy_airtime)


# ---------------- Part 5: Start the app ----------------

if __name__ == "__main__":
    root = tk.Tk()
    app = MoMoApp(root)
    root.mainloop()