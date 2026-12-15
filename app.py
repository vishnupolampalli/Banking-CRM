import streamlit as st
import sqlite3
import pandas as pd
from datetime import date
# Page configuration
st.set_page_config(
    page_title="Banking CRM",
    page_icon="🏦",
    layout="wide"
)
# Database connection
conn = sqlite3.connect("customers.db")
cursor = conn.cursor()
# Create table
cursor.execute("""
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT NOT NULL,
    product TEXT NOT NULL,
    status TEXT NOT NULL,
    followup TEXT NOT NULL
)
""")
conn.commit()
# Application title
st.title("🏦 Banking CRM System")
st.caption("Customer Relationship Management System")
# Banking products
products = [
    "Savings Account",
    "Current Account",
    "Personal Loan",
    "Home Loan",
    "Credit Card",
    "Fixed Deposit"
]
statuses = [
    "Pending",
    "Interested",
    "Converted",
    "Not Interested"
]
# Sidebar menu
st.sidebar.title("Navigation")
menu = st.sidebar.radio(
    "Select Option",
    [
        "Dashboard",
        "Add Customer",
        "View Customers",
        "Update Customer",
        "Delete Customer"
    ]
)
# Read customer records
def get_customers():
    return pd.read_sql_query(
        "SELECT * FROM customers", conn
    )
# ---------------- DASHBOARD ----------------
if menu == "Dashboard":
    st.header("Customer Dashboard")
    df = get_customers()
    total = len(df)
    pending = len(df[df["status"] == "Pending"])
    interested = len(df[df["status"] == "Interested"])
    converted = len(df[df["status"] == "Converted"])
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Customers", total)
    c2.metric("Pending", pending)
    c3.metric("Interested", interested)
    c4.metric("Converted", converted)
    rate = (converted / total * 100) if total else 0
    st.metric("Conversion Rate", f"{rate:.1f}%")
    if not df.empty:
        col1, col2 = st.columns(2)
        with col1:
            st.subheader("Product Interests")
            st.bar_chart(df["product"].value_counts())
        with col2:
            st.subheader("Sales Status")
            st.bar_chart(df["status"].value_counts())
        st.subheader("Due Customer Follow-ups")
        followups = df[
            (df["followup"] <= str(date.today())) &
            (df["status"].isin(["Pending", "Interested"]))
        ]
        if followups.empty:
            st.info("No follow-ups due.")
        else:
            st.dataframe(followups, hide_index=True)
    else:
        st.info("No customer records available.")
# ---------------- ADD CUSTOMER ----------------
elif menu == "Add Customer":
    st.header("Add New Customer")
    with st.form("add_customer", clear_on_submit=True):
        name = st.text_input("Customer Name")
        phone = st.text_input("Phone Number")
        product = st.selectbox("Banking Product", products)
        status = st.selectbox("Customer Status", statuses)
        followup = st.date_input("Follow-up Date")
        submit = st.form_submit_button("Add Customer")
        if submit:
            if not name.strip():
                st.error("Please enter customer name.")
            elif len(phone) != 10 or not phone.isdigit():
                st.error("Enter a valid 10-digit phone number.")
            else:
                cursor.execute("""
                    INSERT INTO customers
                    (name, phone, product, status, followup)
                    VALUES (?, ?, ?, ?, ?)
                """, (
                    name.strip(),
                    phone,
                    product,
                    status,
                    str(followup)
                ))
                conn.commit()
                st.success("Customer added successfully!")
# ---------------- VIEW CUSTOMERS ----------------
elif menu == "View Customers":
    st.header("Customer Records")
    df = get_customers()
    search = st.text_input("Search Customer Name")
    selected_status = st.selectbox(
        "Filter by Status",
        ["All"] + statuses
    )
    if search:
        df = df[df["name"].str.contains(
            search, case=False, regex=False
        )]
    if selected_status != "All":
        df = df[df["status"] == selected_status]
    st.dataframe(
        df,
        hide_index=True,
        use_container_width=True
    )
    st.download_button(
        "Download Customer Records",
        df.to_csv(index=False),
        file_name="customer_records.csv",
        mime="text/csv"
    )
# ---------------- UPDATE CUSTOMER ----------------
elif menu == "Update Customer":
    st.header("Update Customer Details")
    customers = cursor.execute(
        "SELECT * FROM customers"
    ).fetchall()
    if customers:
        customer = st.selectbox(
            "Select Customer",
            customers,
            format_func=lambda x: f"{x[0]} - {x[1]}"
        )
        with st.form("update_customer"):
            name = st.text_input(
                "Customer Name", customer[1]
            )
            phone = st.text_input(
                "Phone Number", customer[2]
            )
            product = st.selectbox(
                "Banking Product",
                products,
                index=products.index(customer[3])
            )
            status = st.selectbox(
                "Customer Status",
                statuses,
                index=statuses.index(customer[4])
            )
            followup = st.date_input(
                "Follow-up Date",
                value=date.fromisoformat(customer[5])
            )
            submit = st.form_submit_button("Update Customer")
            if submit:
                if not name.strip():
                    st.error("Please enter customer name.")
                elif len(phone) != 10 or not phone.isdigit():
                    st.error("Enter a valid phone number.")
                else:
                    cursor.execute("""
                        UPDATE customers
                        SET name=?, phone=?, product=?,
                            status=?, followup=?
                        WHERE id=?
                    """, (
                        name.strip(),
                        phone,
                        product,
                        status,
                        str(followup),
                        customer[0]
                    ))
                    conn.commit()
                    st.success("Customer updated successfully!")
    else:
        st.info("No customers available.")
# ---------------- DELETE CUSTOMER ----------------
elif menu == "Delete Customer":
    st.header("Delete Customer")
    customers = cursor.execute(
        "SELECT id, name FROM customers"
    ).fetchall()
    if customers:
        customer = st.selectbox(
            "Select Customer",
            customers,
            format_func=lambda x: f"{x[0]} - {x[1]}"
        )
        confirm = st.checkbox(
            "Confirm customer deletion"
        )
        if st.button("Delete Customer"):
            if confirm:
                cursor.execute(
                    "DELETE FROM customers WHERE id=?",
                    (customer[0],)
                )
                conn.commit()
                st.success("Customer deleted successfully!")
            else:
                st.warning("Please confirm deletion.")
    else:
        st.info("No customers available.")
# Close database connection
conn.close()
# Sidebar footer
st.sidebar.divider()
st.sidebar.caption("Developed by Polampalli Vishnu")
