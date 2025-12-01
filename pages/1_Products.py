# pages/1_Products.py
import streamlit as st
import db
import pandas as pd

st.title("📦 Products")

# Add
st.subheader("Add Product")
name = st.text_input("Product name")
if st.button("Add"):
    ok, msg = db.add_product(name)
    (st.success if ok else st.error)(msg)

st.divider()

# List + delete
st.subheader("All Products")
df = db.get_products_df()
if df.empty:
    st.info("No products yet.")
else:
    st.dataframe(df, use_container_width=True, hide_index=True)
    with st.expander("Delete a product"):
        prod_name = st.selectbox("Select product to delete", df["name"].tolist())
        if prod_name:
            pid = int(df.loc[df["name"] == prod_name, "id"].values[0])
            confirm = st.checkbox("I understand this will delete all related price entries.")
            if st.button("Delete Product", type="primary", disabled=not confirm):
                db.delete_product(pid)
                st.success(f"Deleted product '{prod_name}' and related prices.")
                st.rerun()
