
import streamlit as st
import pandas as pd
import plotly.express as px
import os
import uuid

st.set_page_config(
    page_title="Expense Tracker",
    page_icon="💰",
    layout="wide"
)

FILE = "expenses.csv"

# Create database file
if not os.path.exists(FILE):
    pd.DataFrame(columns=[
        "ID", "Date", "Type", "Category",
        "Amount", "Description"
    ]).to_csv(FILE, index=False)


# Load and save transactions
def load_data():
    return pd.read_csv(FILE, parse_dates=["Date"])


def save_data(data):
    data.to_csv(FILE, index=False)


# Website design
st.markdown("""
<style>
.stApp {
    background-color: #f4f6fb;
}
[data-testid="stMetric"] {
    background: white;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #e5e7eb;
}
h1 {
    color: #243b65;
}
</style>
""", unsafe_allow_html=True)


# Sidebar navigation
st.sidebar.title("💰 My Finance")
st.sidebar.write("Personal Expense Management")

page = st.sidebar.radio(
    "Menu",
    ["Dashboard", "Add Transaction", "History", "Reports"]
)

data = load_data()


# DASHBOARD
if page == "Dashboard":

    st.title("💰 Expense Tracker")
    st.write("Welcome! Manage your income and expenses easily.")

    income = data[data["Type"] == "Income"]["Amount"].sum()
    expense = data[data["Type"] == "Expense"]["Amount"].sum()
    balance = income - expense

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Income", f"₹{income:,.2f}")
    c2.metric("Total Expenses", f"₹{expense:,.2f}")
    c3.metric("Available Balance", f"₹{balance:,.2f}")

    st.divider()

    st.subheader("Recent Transactions")

    if not data.empty:
        st.dataframe(
            data.sort_values("Date", ascending=False).head(5),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No transactions yet. Add your first transaction!")


# ADD TRANSACTION
elif page == "Add Transaction":

    st.title("➕ Add Transaction")

    with st.form("transaction_form"):

        transaction_type = st.selectbox(
            "Transaction Type",
            ["Expense", "Income"]
        )

        categories = {
            "Expense": [
                "Food", "Travel", "Shopping",
                "Education", "Bills", "Health", "Other"
            ],
            "Income": [
                "Salary", "Pocket Money",
                "Business", "Gift", "Other"
            ]
        }

        category = st.selectbox(
            "Select Category",
            categories[transaction_type]
        )

        amount = st.number_input(
            "Amount (₹)",
            min_value=0.0,
            step=100.0
        )

        date = st.date_input("Date")

        description = st.text_input("Description")

        submit = st.form_submit_button(
            "Save Transaction",
            use_container_width=True
        )

        if submit:

            if amount <= 0:
                st.error("Enter an amount greater than zero.")

            else:
                new_data = pd.DataFrame([{
                    "ID": str(uuid.uuid4()),
                    "Date": pd.Timestamp(date),
                    "Type": transaction_type,
                    "Category": category,
                    "Amount": amount,
                    "Description": description
                }])

                data = pd.concat(
                    [data, new_data],
                    ignore_index=True
                )

                save_data(data)

                st.success("Transaction added successfully!")
                st.rerun()


# TRANSACTION HISTORY
elif page == "History":

    st.title("📋 Transaction History")

    if not data.empty:

        choice = st.selectbox(
            "Filter",
            ["All", "Income", "Expense"]
        )

        filtered = data.copy()

        if choice != "All":
            filtered = filtered[filtered["Type"] == choice]

        st.dataframe(
            filtered.sort_values("Date", ascending=False),
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Delete Transaction")

        selected = st.selectbox(
            "Choose transaction",
            filtered["ID"].tolist()
        )

        if st.button("Delete Selected Transaction"):
            data = data[data["ID"] != selected]
            save_data(data)
            st.success("Transaction deleted!")
            st.rerun()

    else:
        st.info("No transaction history available.")


# REPORTS
elif page == "Reports":

    st.title("📊 Expense Reports")

    expenses = data[data["Type"] == "Expense"].copy()

    if not expenses.empty:

        col1, col2 = st.columns(2)

        with col1:
            st.subheader("Category-wise Spending")

            category_data = expenses.groupby(
                "Category"
            )["Amount"].sum().reset_index()

            fig = px.pie(
                category_data,
                names="Category",
                values="Amount",
                hole=0.4
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("Monthly Spending")

            expenses["Month"] = expenses["Date"].dt.strftime("%Y-%m")

            monthly = expenses.groupby(
                "Month"
            )["Amount"].sum().reset_index()

            fig = px.bar(
                monthly,
                x="Month",
                y="Amount",
                color="Amount"
            )

            st.plotly_chart(fig, use_container_width=True)

        st.subheader("Download Expense Report")

        csv = expenses.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download CSV Report",
            data=csv,
            file_name="expense_report.csv",
            mime="text/csv"
        )

    else:
        st.info("Add some expenses to generate reports.")


st.sidebar.divider()
st.sidebar.caption("Personal Expense Tracker | 2026")
