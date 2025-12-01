# pages/3_Prices.py
import streamlit as st
import pandas as pd
import db

st.title("💵 Prices")

products_df = db.get_products_df()
suppliers_df = db.get_suppliers_df()

if products_df.empty or suppliers_df.empty:
    st.warning("Add at least one product and one supplier first.")
else:
    st.subheader("Add a Price Entry")
    col1, col2 = st.columns(2)
    with col1:
        product_name = st.selectbox("Product", products_df["name"].tolist())
        brand = st.text_input("Brand (optional)")
    with col2:
        supplier_name = st.selectbox("Supplier", suppliers_df["name"].tolist())
        category = st.selectbox("Category", db.CATEGORIES, index=0)

    price = st.number_input("Price", min_value=0.0, step=0.01, format="%.2f")
    if st.button("Save Price", type="primary"):
        pid = int(products_df.loc[products_df["name"] == product_name, "id"].values[0])
        sid = int(suppliers_df.loc[suppliers_df["name"] == supplier_name, "id"].values[0])
        db.add_price(pid, sid, category, price, brand or None)
        st.success("Price saved ✔")
        st.rerun()

st.divider()
st.subheader("View / Delete Price Entries")

# Quick filters
flt_col1, flt_col2, flt_col3, flt_col4 = st.columns(4)
prod_filter = flt_col1.selectbox("Filter by product", ["All"] + products_df["name"].tolist())
supp_filter = flt_col2.selectbox("Filter by supplier", ["All"] + suppliers_df["name"].tolist())
cats = flt_col3.multiselect("Categories", db.CATEGORIES, default=db.CATEGORIES)
date_range = flt_col4.date_input("Date range", value=None)

start, end = None, None
if isinstance(date_range, tuple) and len(date_range) == 2:
    start = date_range[0].isoformat() if date_range[0] else None
    end   = date_range[1].isoformat() if date_range[1] else None

# load
if prod_filter != "All":
    pid = int(products_df.loc[products_df["name"] == prod_filter, "id"].values[0])
    df = db.get_prices_by_product_df(pid,
                                     supplier_id=None if supp_filter == "All" else int(
                                         suppliers_df.loc[suppliers_df["name"] == supp_filter, "id"].values[0]),
                                     categories=cats, start=start, end=end)
elif supp_filter != "All":
    sid = int(suppliers_df.loc[suppliers_df["name"] == supp_filter, "id"].values[0])
    df = db.get_prices_by_supplier_df(sid, categories=cats, start=start, end=end)
else:
    df = db.get_all_prices_df()
    if cats:
        df = df[df["category"].isin(cats)]
    if start:
        df = df[df["created_at"] >= start]
    if end:
        df = df[df["created_at"] <= end]

if df.empty:
    st.info("No price entries found.")
else:
    # highlight best deal when a single product is in view
    if prod_filter != "All":
        # best per category
        best_idx = df.groupby("category")["price"].idxmin()
        df["Best Deal"] = ""
        for idx in best_idx.dropna().values:
            df.loc[idx, "Best Deal"] = "✅ BEST DEAL"
    st.dataframe(df, use_container_width=True, hide_index=True)

    # delete single line
    with st.expander("🗑️ Delete a single price entry"):
        choices = df.apply(lambda r: f"[{r['id']}] {r['product']} — {r['supplier']} — {r['category']} — {r['price']} ({r['created_at']})", axis=1).tolist()
        sel = st.selectbox("Select entry to delete", choices)
        if st.button("Delete Selected Entry", type="primary"):
            price_id = int(sel.split("]")[0].strip("["))
            db.delete_price(price_id)
            st.success("Entry deleted.")
            st.rerun()
