# pages/2_Suppliers.py
import streamlit as st
import db

st.title("👥 Suppliers")

# Add
st.subheader("Add Supplier")
name = st.text_input("Supplier name")
if st.button("Add"):
    ok, msg = db.add_supplier(name)
    (st.success if ok else st.error)(msg)

st.divider()

# List + delete
st.subheader("All Suppliers")
df = db.get_suppliers_df()
if df.empty:
    st.info("No suppliers yet.")
else:
    st.dataframe(df, use_container_width=True, hide_index=True)
    with st.expander("Delete a supplier"):
        supp_name = st.selectbox("Select supplier to delete", df["name"].tolist())
        if supp_name:
            sid = int(df.loc[df["name"] == supp_name, "id"].values[0])
            confirm = st.checkbox("I understand this will delete all related price entries.")
            if st.button("Delete Supplier", type="primary", disabled=not confirm):
                db.delete_supplier(sid)
                st.success(f"Deleted supplier '{supp_name}' and related prices.")
                st.rerun()
