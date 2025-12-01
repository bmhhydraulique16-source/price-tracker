# app.py
import streamlit as st
import db

st.set_page_config(page_title="BMH Supplier Price Tracker", page_icon=r"C:\Users\DELL\Desktop\price-tracker\LOGO BMH  (2).ico", layout="wide")
db.init_db()
st.image(r"C:\Users\DELL\Desktop\price-tracker\LOGO BMH  (2).ico",width = 90)
st.title("BMH Supplier Price Tracker")
st.write("Clean, modular, and fast. Use the pages on the left to manage products, suppliers, prices, and run flexible queries.")

st.markdown("""
### Pages
- **📦 Products** – add/delete products  
- **👥 Suppliers** – add/delete suppliers  
- **💵 Prices** – add prices (pick product + supplier + category + brand), view & delete single entries  
- **🔎 Queries** – powerful filtering by product/supplier/category/date, and best-deal highlight  
""")
