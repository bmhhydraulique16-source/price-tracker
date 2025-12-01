# pages/4_Queries.py
import streamlit as st
import pandas as pd
import db
from io import BytesIO

st.title("🔎 Queries & Reports")

products_df = db.get_products_df()
suppliers_df = db.get_suppliers_df()

mode = st.radio("Query mode", ["By Product", "By Supplier", "Free Filter", "All Data"], horizontal=True)

def show_download(df: pd.DataFrame, filename: str):
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download CSV", data=csv, file_name=filename, mime="text/csv", use_container_width=True)

# By Product
if mode == "By Product":
    if products_df.empty:
        st.info("No products yet.")
    else:
        col1, col2, col3 = st.columns([2,2,2])
        product_name = col1.selectbox("Product", products_df["name"].tolist())
        supplier_sel = col2.selectbox("Supplier (optional)", ["All"] + suppliers_df["name"].tolist())
        cats = col3.multiselect("Categories", db.CATEGORIES, default=db.CATEGORIES)

        date_range = st.date_input("Date range (optional)", value=None)
        start, end = None, None
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start = date_range[0].isoformat() if date_range[0] else None
            end   = date_range[1].isoformat() if date_range[1] else None

        pid = int(products_df.loc[products_df["name"] == product_name, "id"].values[0])
        sid = None if supplier_sel == "All" else int(suppliers_df.loc[suppliers_df["name"] == supplier_sel, "id"].values[0])

        df = db.get_prices_by_product_df(pid, supplier_id=sid, categories=cats, start=start, end=end)

        if df.empty:
            st.info("No results.")
        else:
            # best deal per category (only when supplier not restricted)
            df = df.sort_values(["category", "price", "created_at"])
            df["Best Deal"] = ""
            if supplier_sel == "All":
                best_idx = df.groupby("category")["price"].idxmin()
                for idx in best_idx.values:
                    df.loc[idx, "Best Deal"] = "✅ BEST DEAL"
            st.dataframe(df, use_container_width=True, hide_index=True)
            show_download(df, f"product_{product_name}_prices.csv")

# By Supplier
elif mode == "By Supplier":
    if suppliers_df.empty:
        st.info("No suppliers yet.")
    else:
        col1, col2, col3 = st.columns([2,2,2])
        supplier_name = col1.selectbox("Supplier", suppliers_df["name"].tolist())
        product_sel = col2.selectbox("Product (optional)", ["All"] + products_df["name"].tolist())
        cats = col3.multiselect("Categories", db.CATEGORIES, default=db.CATEGORIES)

        date_range = st.date_input("Date range (optional)", value=None)
        start, end = None, None
        if isinstance(date_range, tuple) and len(date_range) == 2:
            start = date_range[0].isoformat() if date_range[0] else None
            end   = date_range[1].isoformat() if date_range[1] else None

        sid = int(suppliers_df.loc[suppliers_df["name"] == supplier_name, "id"].values[0])
        pid = None if product_sel == "All" else int(products_df.loc[products_df["name"] == product_sel, "id"].values[0])

        df = db.get_prices_by_supplier_df(sid, product_id=pid, categories=cats, start=start, end=end)

        if df.empty:
            st.info("No results.")
        else:
            st.dataframe(df, use_container_width=True, hide_index=True)
            show_download(df, f"supplier_{supplier_name}_prices.csv")

# Free Filter
elif mode == "Free Filter":
    # all flexible filters at once
    col1, col2 = st.columns(2)
    prod = col1.selectbox("Product", ["All"] + products_df["name"].tolist())
    supp = col2.selectbox("Supplier", ["All"] + suppliers_df["name"].tolist())
    cats = st.multiselect("Categories", db.CATEGORIES, default=db.CATEGORIES)
    date_range = st.date_input("Date range (optional)", value=None)
    start, end = None, None
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start = date_range[0].isoformat() if date_range[0] else None
        end   = date_range[1].isoformat() if date_range[1] else None

    # build from helpers
    if prod != "All":
        pid = int(products_df.loc[products_df["name"] == prod, "id"].values[0])
        sid = None if supp == "All" else int(suppliers_df.loc[suppliers_df["name"] == supp, "id"].values[0])
        df = db.get_prices_by_product_df(pid, supplier_id=sid, categories=cats, start=start, end=end)
    elif supp != "All":
        sid = int(suppliers_df.loc[suppliers_df["name"] == supp, "id"].values[0])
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
        st.info("No results.")
    else:
        # optional global best deal when single product in result
        if prod != "All":
            df = df.sort_values(["category", "price", "created_at"])
            df["Best Deal"] = ""
            best_idx = df.groupby("category")["price"].idxmin()
            for idx in best_idx.values:
                df.loc[idx, "Best Deal"] = "✅ BEST DEAL"
        st.dataframe(df, use_container_width=True, hide_index=True)
        show_download(df, "free_filter_results.csv")

# All Data
else:
    df = db.get_all_prices_df()
    if df.empty:
        st.info("No data yet.")
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)
        show_download(df, "all_prices.csv")
