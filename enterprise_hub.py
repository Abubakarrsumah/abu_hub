import streamlit as st
import sqlite3
import pandas as pd
import hashlib
import datetime
import random

# =========================
# OFFLINE DATABASE
# =========================
db = sqlite3.connect("abubakarr_offline.db", check_same_thread=False)
c = db.cursor()

c.execute("CREATE TABLE IF NOT EXISTS users(u TEXT,p TEXT,r TEXT)")
c.execute("CREATE TABLE IF NOT EXISTS charging(customer TEXT,device TEXT,collected TEXT)")
c.execute("CREATE TABLE IF NOT EXISTS inventory(item TEXT,qty INT,price INT)")
c.execute("CREATE TABLE IF NOT EXISTS sales(item TEXT,amount INT,date TEXT)")
c.execute("CREATE TABLE IF NOT EXISTS staff(name TEXT,role TEXT)")
c.execute("CREATE TABLE IF NOT EXISTS moneybag(bag TEXT,amount INT)")
db.commit()

# =========================
# DEVICE LIST (SIERRA LEONE COMMON)
# =========================
DEVICES=[
"iPhone 6","iPhone 7","iPhone 8","iPhone X","iPhone 11","iPhone 12",
"Samsung A10","Samsung A12","Samsung A20","Samsung A50",
"Tecno Pop 5","Tecno Pop 7","Tecno Spark 10",
"Infinix Smart 6","Infinix Hot 10","Infinix Note 12",
"Itel A16","Itel S23","Nokia C1",
"Power Bank","Bluetooth Speaker","Tablet","Laptop","Other Electronic"
]

# =========================
# SECURITY
# =========================
def hash_pw(p):
    return hashlib.sha256(p.encode()).hexdigest()

if not c.execute("SELECT * FROM users").fetchall():
    c.execute("INSERT INTO users VALUES(?,?,?)",
              ("admin",hash_pw("admin123"),"admin"))
    db.commit()

# =========================
# AI ENGINE (OFFLINE MOCK)
# =========================
def predict_income(df):
    if len(df)==0:
        return 0
    return int(df["amount"].mean()*1.2)

def predict_busy():
    return ["Friday","Saturday"]

def predict_charging_demand():
    return random.randint(20,60)

# =========================
# WHATSAPP MOCK
# =========================
def send_whatsapp_profit(amount):
    st.success(f"WhatsApp Profit Report Sent: {amount}")

# =========================
# LOGIN
# =========================
if "user" not in st.session_state:
    st.session_state.user=None
    st.session_state.role=None

if not st.session_state.user:
    st.title("🔐 Abubakarr Enterprise Offline Pro")
    u=st.text_input("Username")
    p=st.text_input("Password",type="password")

    if st.button("Login"):
        r=c.execute("SELECT * FROM users WHERE u=? AND p=?",
                    (u,hash_pw(p))).fetchone()
        if r:
            st.session_state.user=u
            st.session_state.role=r[2]
            st.rerun()
        else:
            st.error("Wrong login")
    st.stop()

# =========================
# MOBILE MENU
# =========================
menu=[
"🏪 Charging Queue",
"📦 Inventory",
"🧾 POS",
"👥 Staff",
"📊 Dashboard",
"💰 Three Bags",
"🧠 AI Brain",
"🎤 Voice Assistant"
]

if st.session_state.role=="admin":
    menu.append("⚙️ Admin Master")

choice=st.sidebar.selectbox("Menu",menu)

# =========================
# CHARGING MANAGEMENT
# =========================
if choice=="🏪 Charging Queue":
    st.header("Charging Management")

    cust=st.text_input("Customer Name")
    device=st.selectbox("Device",DEVICES)

    if st.button("Add Charging"):
        c.execute("INSERT INTO charging VALUES(?,?,?)",
                  (cust,device,"no"))
        db.commit()

    df=pd.read_sql("SELECT * FROM charging",db)
    st.dataframe(df)

    if st.button("Confirm Customer Pickup"):
        c.execute("UPDATE charging SET collected='yes' WHERE collected='no'")
        db.commit()

# =========================
# INVENTORY
# =========================
elif choice=="📦 Inventory":
    if st.session_state.role!="admin":
        st.warning("Admin Only")
        st.stop()

    item=st.text_input("Item")
    qty=st.number_input("Qty",0)
    price=st.number_input("Price",0)

    if st.button("Add Stock"):
        c.execute("INSERT INTO inventory VALUES(?,?,?)",
                  (item,qty,price))
        db.commit()

    st.dataframe(pd.read_sql("SELECT * FROM inventory",db))

# =========================
# POS + RECEIPT
# =========================
elif choice=="🧾 POS":
    df=pd.read_sql("SELECT * FROM inventory",db)
    if len(df)>0:
        item=st.selectbox("Item",df["item"])
        qty=st.number_input("Qty",1)

        if st.button("Sell Item"):
            price=df[df["item"]==item]["price"].iloc[0]
            total=price*qty
            today=str(datetime.date.today())
            c.execute("INSERT INTO sales VALUES(?,?,?)",
                      (item,total,today))
            db.commit()

            st.success("Receipt Printed")
            st.write("Item:",item)
            st.write("Total:",total)

# =========================
# STAFF
# =========================
elif choice=="👥 Staff":
    if st.session_state.role!="admin":
        st.stop()

    name=st.text_input("Staff Name")
    role=st.text_input("Role")

    if st.button("Add Staff"):
        c.execute("INSERT INTO staff VALUES(?,?)",(name,role))
        db.commit()

    st.dataframe(pd.read_sql("SELECT * FROM staff",db))

# =========================
# DASHBOARD
# =========================
elif choice=="📊 Dashboard":
    df=pd.read_sql("SELECT * FROM sales",db)
    st.dataframe(df)

    if len(df)>0:
        total=df["amount"].sum()
        st.write("Total Income:",total)

        if st.button("Send Daily WhatsApp Profit"):
            send_whatsapp_profit(total)

# =========================
# THREE BAG SYSTEM
# =========================
elif choice=="💰 Three Bags":
    for b in ["Save","Expense","Owner"]:
        amt=st.number_input(b,0)
        if st.button("Update "+b):
            c.execute("INSERT INTO moneybag VALUES(?,?)",(b,amt))
            db.commit()

    st.dataframe(pd.read_sql("SELECT * FROM moneybag",db))

# =========================
# AI BRAIN
# =========================
elif choice=="🧠 AI Brain":
    sales=pd.read_sql("SELECT * FROM sales",db)

    st.write("Predicted Busy Days:",predict_busy())
    st.write("Predicted Income:",predict_income(sales))
    st.write("Charging Demand:",predict_charging_demand())

# =========================
# VOICE ASSISTANT PLACEHOLDER
# =========================
elif choice=="🎤 Voice Assistant":
    st.info("Krio + English Voice Assistant Ready (connect Vosk or Whisper offline model)")

# =========================
# ADMIN MASTER CONTROL
# =========================
elif choice=="⚙️ Admin Master":
    st.header("Admin Control")

    if st.button("Clear App History"):
        c.execute("DELETE FROM sales")
        db.commit()

    newu=st.text_input("New Username")
    newp=st.text_input("Password")
    role=st.selectbox("Role",["staff","admin"])

    if st.button("Create User"):
        c.execute("INSERT INTO users VALUES(?,?,?)",
                  (newu,hash_pw(newp),role))
        db.commit()
