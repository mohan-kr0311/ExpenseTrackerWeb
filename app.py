import json
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Personal Expense Tracker",
    page_icon="💰",
    layout="wide",
)

DATA_FILE = Path("expenses.json")


def load_data():
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def save_data():
    with DATA_FILE.open("w", encoding="utf-8") as file:
        json.dump(st.session_state.expenses, file, indent=4)


if "expenses" not in st.session_state:
    st.session_state.expenses = load_data()

if "edit_index" not in st.session_state:
    st.session_state.edit_index = None

st.title("💰 Personal Expense Tracker")
st.caption("Record, manage, and review your daily expenses.")

expenses = st.session_state.expenses
total = sum(float(item.get("price", 0)) for item in expenses)

m1, m2, m3 = st.columns(3)
m1.metric("Total Expenses", f"₹{total:,.2f}")
m2.metric("Total Records", len(expenses))
m3.metric("Current Date", date.today().strftime("%d %b %Y"))

st.divider()

left, right = st.columns([1, 1.5], gap="large")

with left:
    st.subheader("Add / Edit Expense")
    editing = st.session_state.edit_index
    selected = expenses[editing] if editing is not None and editing < len(expenses) else {}

    with st.form("expense_form", clear_on_submit=True):
        item_name = st.text_input(
            "Item Name",
            value=selected.get("name", ""),
            placeholder="e.g. Books",
        )
        item_price = st.number_input(
            "Item Price (₹)",
            min_value=0.0,
            value=float(selected.get("price", 0.0)),
            step=1.0,
            format="%.2f",
        )
        default_date = date.today()
        try:
            if selected.get("date"):
                default_date = date.fromisoformat(selected["date"])
        except ValueError:
            pass
        purchase_date = st.date_input("Purchase Date", value=default_date)
        submitted = st.form_submit_button(
            "Update Record" if editing is not None else "Save Record",
            use_container_width=True,
            type="primary",
        )

    if submitted:
        if not item_name.strip():
            st.error("Please enter the item name.")
        else:
            record = {
                "name": item_name.strip(),
                "price": float(item_price),
                "date": purchase_date.isoformat(),
            }
            if editing is not None:
                expenses[editing] = record
                st.session_state.edit_index = None
                st.success("Record updated successfully.")
            else:
                expenses.append(record)
                st.success("Expense saved successfully.")
            save_data()
            st.rerun()

    if editing is not None:
        if st.button("Cancel Edit", use_container_width=True):
            st.session_state.edit_index = None
            st.rerun()

    if st.button("Use Current Date", use_container_width=True):
        st.info(f"Today's date is {date.today().isoformat()}")

with right:
    st.subheader("Expense Records")
    if expenses:
        table_rows = [
            {
                "Serial No.": i + 1,
                "Item Name": item.get("name", ""),
                "Item Price (₹)": f'{float(item.get("price", 0)):,.2f}',
                "Purchase Date": item.get("date", ""),
            }
            for i, item in enumerate(expenses)
        ]
        st.dataframe(
            pd.DataFrame(table_rows),
            use_container_width=True,
            hide_index=True,
        )

        choices = {
            f'{i + 1}. {item.get("name", "Expense")} — ₹{float(item.get("price", 0)):,.2f}':
            i
            for i, item in enumerate(expenses)
        }
        selected_label = st.selectbox("Select a record to manage", list(choices))
        selected_index = choices[selected_label]
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Load for Update", use_container_width=True):
                st.session_state.edit_index = selected_index
                st.rerun()
        with c2:
            if st.button("Delete Selected", use_container_width=True):
                expenses.pop(selected_index)
                st.session_state.edit_index = None
                save_data()
                st.success("Record deleted successfully.")
                st.rerun()
    else:
        st.info("No expenses recorded yet. Add your first expense using the form.")

st.divider()
st.caption("Note: This web version stores records in a local JSON file. On free cloud hosting, local files may not be permanent across restarts or redeployments.")
