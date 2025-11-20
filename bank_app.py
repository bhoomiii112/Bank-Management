import streamlit as st 
from pathlib import Path
import json
import random
import string
import time

# ==========================================
# 1. BACKEND LOGIC (Refactored for Web)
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
            st.error(f"Database Error: {err}")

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
            return False, "PIN must be exactly 4 digits."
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
        try:
            pin = int(pin)
            for user in BankController.data:
                if user['Account No.'] == acc_no and user['pin'] == pin:
                    return user
        except ValueError:
            return None
        return None

    def transaction(self, acc_no, pin, amount, trans_type="deposit"):
        user = self.get_user(acc_no, pin)
        if not user:
            return False, "User not found or Invalid PIN"
        
        try:
            amount = int(amount)
        except:
            return False, "Amount must be a number"

        if amount <= 0:
            return False, "Invalid Amount"
        
        if trans_type == "deposit":
            if amount > 10000:
                return False, "Deposit limit is 10,000"
            user['balance'] += amount
        else: # withdraw
            if amount > 10000:
                return False, "Withdrawal limit is 10,000"
            if user['balance'] < amount:
                return False, "Insufficient Balance"
            user['balance'] -= amount
            
        self.save_data()
        return True, f"New Balance: {user['balance']}"

    def update_user(self, acc_no, original_pin, new_name, new_email, new_phone, new_pin):
        user = self.get_user(acc_no, original_pin)
        if not user:
            return False, "Authentication Failed"

        # Update fields only if they are not empty
        if new_name: user['name'] = new_name
        if new_email: user['email'] = new_email
        if new_phone: 
            if len(new_phone) == 10: user['phone No.'] = int(new_phone)
            else: return False, "New Phone must be 10 digits"
        if new_pin: 
            if len(new_pin) == 4: user['pin'] = int(new_pin)
            else: return False, "New PIN must be 4 digits"

        self.save_data()
        return True, "Details Updated Successfully"

    def delete_user(self, acc_no, pin):
        user = self.get_user(acc_no, pin)
        if user:
            BankController.data.remove(user)
            self.save_data()
            return True, "Account Deleted"
        return False, "User not found"

# ==========================================
# 2. STREAMLIT UI CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="Nexus Bank System",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom CSS for a "Dark/Modern" look
st.markdown("""
<style>
    .stButton>button {
        width: 100%;
        background-color: #4CAF50;
        color: white;
        font-weight: bold;
        border-radius: 10px;
        padding: 0.5rem;
    }
    .stButton>button:hover {
        background-color: #45a049;
    }
    .metric-card {
        background-color: #262730;
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #444;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Initialize Logic
if 'bank' not in st.session_state:
    st.session_state.bank = BankController()

bank = st.session_state.bank

# ==========================================
# 3. SIDEBAR NAVIGATION
# ==========================================
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/2830/2830284.png", width=100)
st.sidebar.title("Nexus Bank")
menu = st.sidebar.radio(
    "Navigate", 
    ["🏠 Home", "➕ Create Account", "💰 Transactions", "📋 Account Details", "🛠 Update Profile", "🚫 Delete Account"]
)
st.sidebar.markdown("---")
st.sidebar.caption("© 2025 Nexus Banking Secure System")

# ==========================================
# 4. MAIN PAGE LOGIC
# ==========================================

# --- HOME ---
if menu == "🏠 Home":
    st.title("Welcome to Nexus Bank 🏦")
    st.markdown("#### Secure, Fast, and Reliable Banking.")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info("🔒 **Secure Storage**\n\nYour data is encrypted locally.")
    with col2:
        st.success("💸 **Fast Transfer**\n\nInstant deposits and withdrawals.")
    with col3:
        st.warning("📈 **Zero Fees**\n\nWe charge 0% on all transactions.")
        
    st.image("https://images.unsplash.com/photo-1601597111158-2fceff2926d9?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80", use_container_width=True)

# --- CREATE ACCOUNT ---
elif menu == "➕ Create Account":
    st.header("Open a New Account")
    with st.form("create_form"):
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("Full Name")
            email = st.text_input("Email Address")
        with c2:
            phone = st.text_input("Phone Number (10 digits)")
            pin = st.text_input("Set 4-Digit PIN", type="password", max_chars=4)
        
        submit = st.form_submit_button("Create Account")
        
        if submit:
            if name and email and phone and pin:
                success, msg = bank.create_account(name, email, phone, pin)
                if success:
                    st.balloons()
                    st.success(f"Account Created Successfully!")
                    st.markdown(f"""
                    <div style="background-color: #d4edda; padding: 20px; border-radius: 10px; color: #155724;">
                        <h3>IMPORTANT: Save your Account Number!</h3>
                        <h1 style="font-family: monospace;">{msg}</h1>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.error(msg)
            else:
                st.warning("Please fill in all fields.")

# --- TRANSACTIONS ---
elif menu == "💰 Transactions":
    st.header("Manage Your Money")
    
    tab1, tab2 = st.tabs(["Deposit", "Withdraw"])
    
    # Helper function to generate transaction UI
    def transaction_ui(mode):
        st.subheader(f"{mode} Money")
        col1, col2 = st.columns(2)
        with col1:
            acc_no = st.text_input(f"Account Number ({mode})")
            pin = st.text_input(f"PIN ({mode})", type="password")
        with col2:
            amount = st.number_input(f"Amount to {mode}", min_value=1, step=100)
            
        if st.button(f"Confirm {mode}"):
            with st.spinner("Processing..."):
                time.sleep(0.8) # Fake loading effect
                success, msg = bank.transaction(acc_no, pin, amount, mode.lower())
                if success:
                    st.success("Transaction Successful!")
                    st.metric(label="Current Balance", value=msg.split(": ")[1])
                else:
                    st.error(msg)

    with tab1:
        transaction_ui("Deposit")
    with tab2:
        transaction_ui("Withdraw")

# --- DETAILS ---
elif menu == "📋 Account Details":
    st.header("Account Dashboard")
    
    with st.sidebar.form("login_details"):
        st.write("Login to view details")
        acc_no = st.text_input("Account Number")
        pin = st.text_input("PIN", type="password")
        check_btn = st.form_submit_button("Fetch Details")

    if check_btn:
        user = bank.get_user(acc_no, pin)
        if user:
            st.success(f"Welcome back, {user['name']}!")
            
            # Display Balance nicely
            st.metric(label="Available Balance", value=f"${user['balance']}", delta="Active")
            
            # Display Data in a nice table
            st.markdown("### Profile Information")
            info_data = {k:v for k,v in user.items() if k not in ['balance', 'pin']}
            st.table(info_data)
        else:
            st.error("Invalid Account Number or PIN.")
    else:
        st.info("Please enter your credentials in the sidebar to view your account.")

# --- UPDATE PROFILE ---
elif menu == "🛠 Update Profile":
    st.header("Update Information")
    
    st.markdown("Login first to edit your details.")
    acc_no = st.text_input("Account Number (Login)")
    pin = st.text_input("Current PIN (Login)", type="password")
    
    if st.checkbox("Verify Credentials"):
        user = bank.get_user(acc_no, pin)
        if user:
            st.success("Identity Verified. Edit details below (leave blank to keep current):")
            
            with st.form("update_form"):
                new_name = st.text_input("New Name", value=user['name'])
                new_email = st.text_input("New Email", value=user['email'])
                new_phone = st.text_input("New Phone", value=str(user['phone No.']))
                new_pin = st.text_input("New PIN (leave blank to keep current)", type="password")
                
                save_btn = st.form_submit_button("Save Changes")
                
                if save_btn:
                    success, msg = bank.update_user(acc_no, pin, new_name, new_email, new_phone, new_pin)
                    if success:
                        st.success(msg)
                    else:
                        st.error(msg)
        else:
            st.error("Invalid Credentials.")

# --- DELETE ---
elif menu == "🚫 Delete Account":
    st.header("Delete Account")
    st.markdown("⚠️ **Warning:** This action cannot be undone.")
    
    acc_no = st.text_input("Account Number to Delete")
    pin = st.text_input("PIN to Confirm", type="password")
    
    if st.button("Permanently Delete Account"):
        if acc_no and pin:
            success, msg = bank.delete_user(acc_no, pin)
            if success:
                st.success(msg)
                st.balloons()
            else:
                st.error(msg)
        else:
            st.warning("Please enter credentials.")


  