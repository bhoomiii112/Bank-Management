import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
import json
import random
import string

# ==========================================
# BACKEND LOGIC (Refactored for GUI)
# ==========================================
class BankController:
    database = 'database.json'
    data = []

    def __init__(self):
        self.load_data()

    def load_data(self):
        try:
            if Path(self.database).exists():
                with open(self.database) as fs:
                    BankController.data = json.loads(fs.read())
            else:
                BankController.data = []
        except Exception as err:
            print(f"Error loading DB: {err}")
            BankController.data = []

    def save_data(self):
        with open(self.database, 'w') as fs:
            fs.write(json.dumps(BankController.data))

    @staticmethod
    def generate_account_no():
        alpha = random.choices(string.ascii_letters, k=5)
        digits = random.choices(string.digits, k=4)
        id_list = alpha + digits
        random.shuffle(id_list)
        return "".join(id_list)

    def create_account(self, name, email, phone, pin):
        if len(str(pin)) != 4:
            return False, "PIN must be 4 digits."
        if len(str(phone)) != 10:
            return False, "Phone number must be 10 digits."

        acc_no = self.generate_account_no()
        new_user = {
            "name": name,
            "email": email,
            "phone No.": int(phone),
            "pin": int(pin),
            "Account No.": acc_no,
            "balance": 0
        }
        BankController.data.append(new_user)
        self.save_data()
        return True, acc_no

    def get_user(self, acc_no, pin):
        # Returns user dict if found, else None
        try:
            pin = int(pin)
            for user in BankController.data:
                if user['Account No.'] == acc_no and user['pin'] == pin:
                    return user
        except ValueError:
            return None
        return None

    def deposit(self, acc_no, pin, amount):
        user = self.get_user(acc_no, pin)
        if not user:
            return False, "Invalid Credentials"
        
        try:
            amount = int(amount)
        except ValueError:
            return False, "Amount must be a number"

        if amount <= 0:
            return False, "Invalid Amount"
        if amount > 10000:
            return False, "Limit exceeded (Max 10,000)"
        
        user['balance'] += amount
        self.save_data()
        return True, f"Success! New Balance: {user['balance']}"

    def withdraw(self, acc_no, pin, amount):
        user = self.get_user(acc_no, pin)
        if not user:
            return False, "Invalid Credentials"
        
        try:
            amount = int(amount)
        except ValueError:
            return False, "Amount must be a number"

        if amount <= 0:
            return False, "Invalid Amount"
        if user['balance'] < amount:
            return False, "Insufficient Balance"
        
        user['balance'] -= amount
        self.save_data()
        return True, f"Success! Remaining Balance: {user['balance']}"

    def update_info(self, acc_no, original_pin, new_name, new_email, new_phone, new_pin):
        user = self.get_user(acc_no, original_pin)
        if not user:
            return False, "User not found"

        # Only update if fields are not empty
        if new_name: user['name'] = new_name
        if new_email: user['email'] = new_email
        if new_phone: user['phone No.'] = int(new_phone)
        if new_pin: user['pin'] = int(new_pin)
        
        self.save_data()
        return True, "Details Updated Successfully"

    def delete_account(self, acc_no, pin):
        user = self.get_user(acc_no, pin)
        if user:
            BankController.data.remove(user)
            self.save_data()
            return True, "Account Deleted"
        return False, "User not found"


# ==========================================
# FRONTEND UI (Tkinter)
# ==========================================
class BankApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.bank = BankController()
        
        # Window Configuration
        self.title("Nexus Banking System")
        self.geometry("500x600")
        self.configure(bg="#1e272e") # Dark Blue-Grey
        self.resizable(False, False)

        # Styles
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Define Colors
        self.colors = {
            "bg": "#1e272e",
            "fg": "#ffffff",
            "accent": "#00d2d3", # Cyan/Teal
            "danger": "#ff6b6b", # Red
            "input_bg": "#485460"
        }

        # Configure generic styles
        self.style.configure("TLabel", background=self.colors["bg"], foreground=self.colors["fg"], font=("Helvetica", 11))
        self.style.configure("TButton", font=("Helvetica", 10, "bold"), padding=6, borderwidth=0)
        self.style.map("TButton", background=[('active', '#0abde3')]) 

        # Title Label
        self.header_frame = tk.Frame(self, bg=self.colors["bg"])
        self.header_frame.pack(fill="x", pady=20)
        tk.Label(self.header_frame, text="NEXUS BANK", font=("Montserrat", 24, "bold"), 
                 bg=self.colors["bg"], fg=self.colors["accent"]).pack()

        # Main Content Area (Switchable Frames)
        self.container = tk.Frame(self, bg=self.colors["bg"])
        self.container.pack(fill="both", expand=True, padx=20, pady=10)

        self.show_home()

    def clear_container(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    # --- HELPER FOR INPUT FIELDS ---
    def create_entry(self, parent, label_text, is_password=False):
        tk.Label(parent, text=label_text, bg=self.colors["bg"], fg="#d2dae2", anchor="w").pack(fill="x", pady=(10, 0))
        entry = tk.Entry(parent, bg=self.colors["input_bg"], fg="white", 
                         insertbackground="white", relief="flat", show="*" if is_password else "")
        entry.config(font=("Helvetica", 12), highlightthickness=1, highlightbackground=self.colors["accent"])
        entry.pack(fill="x", ipady=5, pady=5)
        return entry

    def create_btn(self, parent, text, command, bg_color=None):
        if bg_color is None: bg_color = self.colors["accent"]
        btn = tk.Button(parent, text=text, command=command, bg=bg_color, fg="#1e272e", 
                        font=("Helvetica", 11, "bold"), relief="flat", activebackground="white")
        btn.pack(fill="x", pady=15, ipady=5)

    # --- SCREENS ---

    def show_home(self):
        self.clear_container()
        
        menu_items = [
            ("Create Account", self.show_create),
            ("Deposit Money", lambda: self.show_transaction("Deposit")),
            ("Withdraw Money", lambda: self.show_transaction("Withdraw")),
            ("Account Details", self.show_details),
            ("Update Profile", self.show_update),
            ("Delete Account", self.show_delete)
        ]

        for text, cmd in menu_items:
            btn = tk.Button(self.container, text=text, command=cmd, 
                            bg="#485460", fg="white", font=("Helvetica", 11), 
                            relief="flat", bd=0, activebackground=self.colors["accent"])
            btn.pack(fill="x", pady=8, ipady=5)

    def show_create(self):
        self.clear_container()
        tk.Label(self.container, text="Create New Account", font=("Helvetica", 16, "bold"), bg=self.colors["bg"], fg="white").pack(pady=10)

        name_e = self.create_entry(self.container, "Full Name")
        email_e = self.create_entry(self.container, "Email Address")
        phone_e = self.create_entry(self.container, "Phone Number")
        pin_e = self.create_entry(self.container, "Set PIN (4 Digits)", is_password=True)

        def submit():
            success, msg = self.bank.create_account(name_e.get(), email_e.get(), phone_e.get(), pin_e.get())
            if success:
                # Show the generated Account ID
                self.clear_container()
                tk.Label(self.container, text="Account Created!", font=("Helvetica", 18, "bold"), bg=self.colors["bg"], fg="#2ecc71").pack(pady=20)
                tk.Label(self.container, text="Your Account Number:", bg=self.colors["bg"], fg="white").pack()
                
                # Clickable/Copyable Entry for ID
                id_entry = tk.Entry(self.container, font=("Courier", 20, "bold"), justify="center", bg=self.colors["bg"], fg=self.colors["accent"], bd=0)
                id_entry.insert(0, msg)
                id_entry.pack(pady=10)
                
                tk.Label(self.container, text="(Please save this number)", bg=self.colors["bg"], fg="gray").pack()
                self.create_btn(self.container, "Back to Home", self.show_home)
            else:
                messagebox.showerror("Error", msg)

        self.create_btn(self.container, "Create Account", submit)
        self.create_btn(self.container, "Back", self.show_home, bg_color="#ff6b6b")

    def show_transaction(self, trans_type):
        self.clear_container()
        tk.Label(self.container, text=f"{trans_type} Money", font=("Helvetica", 16, "bold"), bg=self.colors["bg"], fg="white").pack(pady=10)

        acc_e = self.create_entry(self.container, "Account Number")
        pin_e = self.create_entry(self.container, "PIN", is_password=True)
        amt_e = self.create_entry(self.container, "Amount")

        def submit():
            acc = acc_e.get()
            pin = pin_e.get()
            amt = amt_e.get()

            if trans_type == "Deposit":
                success, msg = self.bank.deposit(acc, pin, amt)
            else:
                success, msg = self.bank.withdraw(acc, pin, amt)

            if success:
                messagebox.showinfo("Success", msg)
                self.show_home()
            else:
                messagebox.showerror("Transaction Failed", msg)

        self.create_btn(self.container, "Submit Transaction", submit)
        self.create_btn(self.container, "Back", self.show_home, bg_color="#ff6b6b")

    def show_details(self):
        self.clear_container()
        tk.Label(self.container, text="View Details", font=("Helvetica", 16, "bold"), bg=self.colors["bg"], fg="white").pack(pady=10)

        acc_e = self.create_entry(self.container, "Account Number")
        pin_e = self.create_entry(self.container, "PIN", is_password=True)

        def fetch():
            user = self.bank.get_user(acc_e.get(), pin_e.get())
            if user:
                self.clear_container()
                tk.Label(self.container, text=f"Welcome, {user['name']}", font=("Helvetica", 16), bg=self.colors["bg"], fg=self.colors["accent"]).pack(pady=10)
                
                details_frame = tk.Frame(self.container, bg="#485460", padx=10, pady=10)
                details_frame.pack(fill="x", pady=10)

                for k, v in user.items():
                    if k != "pin": # Don't show pin
                        row = tk.Frame(details_frame, bg="#485460")
                        row.pack(fill="x", pady=2)
                        tk.Label(row, text=k.title() + ":", font=("Helvetica", 10, "bold"), width=15, anchor="w", bg="#485460", fg="#d2dae2").pack(side="left")
                        tk.Label(row, text=str(v), font=("Helvetica", 10), bg="#485460", fg="white").pack(side="left")

                self.create_btn(self.container, "Back to Home", self.show_home)
            else:
                messagebox.showerror("Error", "User not found")

        self.create_btn(self.container, "View Details", fetch)
        self.create_btn(self.container, "Back", self.show_home, bg_color="#ff6b6b")

    def show_update(self):
        self.clear_container()
        tk.Label(self.container, text="Update Profile", font=("Helvetica", 16, "bold"), bg=self.colors["bg"], fg="white").pack(pady=10)
        
        # Step 1: Login to update
        acc_e = self.create_entry(self.container, "Account Number")
        pin_e = self.create_entry(self.container, "Current PIN", is_password=True)

        def show_edit_fields():
            acc = acc_e.get()
            pin = pin_e.get()
            user = self.bank.get_user(acc, pin)
            
            if not user:
                messagebox.showerror("Error", "Invalid Account or PIN")
                return

            self.clear_container()
            tk.Label(self.container, text="Edit Your Info", font=("Helvetica", 14), bg=self.colors["bg"], fg="white").pack(pady=5)
            tk.Label(self.container, text="(Leave blank to keep current)", font=("Helvetica", 9), bg=self.colors["bg"], fg="gray").pack(pady=5)

            new_name = self.create_entry(self.container, f"Name ({user['name']})")
            new_email = self.create_entry(self.container, f"Email ({user['email']})")
            new_phone = self.create_entry(self.container, f"Phone ({user['phone No.']})")
            new_pin = self.create_entry(self.container, "New PIN (4 Digits)")

            def save_updates():
                # Pass values to backend
                success, msg = self.bank.update_info(acc, pin, new_name.get(), new_email.get(), new_phone.get(), new_pin.get())
                if success:
                    messagebox.showinfo("Success", msg)
                    self.show_home()
                else:
                    messagebox.showerror("Error", msg)

            self.create_btn(self.container, "Save Changes", save_updates)
            self.create_btn(self.container, "Cancel", self.show_home, bg_color="#ff6b6b")

        self.create_btn(self.container, "Proceed to Update", show_edit_fields)
        self.create_btn(self.container, "Back", self.show_home, bg_color="#ff6b6b")

    def show_delete(self):
        self.clear_container()
        tk.Label(self.container, text="Delete Account", font=("Helvetica", 16, "bold"), bg=self.colors["bg"], fg=self.colors["danger"]).pack(pady=10)
        tk.Label(self.container, text="Warning: This cannot be undone.", bg=self.colors["bg"], fg="white").pack()

        acc_e = self.create_entry(self.container, "Account Number")
        pin_e = self.create_entry(self.container, "PIN", is_password=True)

        def confirm_delete():
            ans = messagebox.askyesno("Confirm", "Are you sure you want to delete your account?")
            if ans:
                success, msg = self.bank.delete_account(acc_e.get(), pin_e.get())
                if success:
                    messagebox.showinfo("Deleted", msg)
                    self.show_home()
                else:
                    messagebox.showerror("Error", msg)

        self.create_btn(self.container, "Permanently Delete", confirm_delete, bg_color="#ff6b6b")
        self.create_btn(self.container, "Cancel", self.show_home, bg_color="gray")

# ==========================================
# RUN APP
# ==========================================
if __name__ == "__main__":
    app = BankApp()
    app.mainloop()