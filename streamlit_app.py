import os

import pandas as pd
import requests
import streamlit as st

API_URL = os.environ.get("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Employee Management", page_icon="👥", layout="wide")
st.title("Employee Management")

api_url = st.sidebar.text_input("API base URL", value=API_URL).rstrip("/")


def api(method: str, path: str, **kwargs) -> requests.Response | None:
    try:
        response = requests.request(method, f"{api_url}{path}", timeout=10, **kwargs)
    except requests.RequestException as exc:
        st.error(f"Could not reach the API at {api_url}: {exc}")
        return None
    if not response.ok:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        st.error(f"{response.status_code}: {detail}")
        return None
    return response


def fetch_employees() -> list[dict]:
    response = api("GET", "/employees")
    return response.json() if response is not None else []


tab_list, tab_add, tab_update, tab_delete = st.tabs(
    ["Employees", "Add Employee", "Update Employee", "Delete Employee"]
)

with tab_list:
    if st.button("Refresh"):
        st.rerun()
    employees = fetch_employees()
    if employees:
        st.dataframe(pd.DataFrame(employees), use_container_width=True, hide_index=True)
    else:
        st.info("No employees yet.")

with tab_add:
    with st.form("add_employee", clear_on_submit=True):
        name = st.text_input("Name")
        email = st.text_input("Email")
        department = st.text_input("Department")
        salary = st.number_input("Salary", min_value=0.01, step=1000.0, format="%.2f")
        if st.form_submit_button("Add Employee"):
            payload = {
                "name": name,
                "email": email,
                "department": department,
                "salary": salary,
            }
            response = api("POST", "/employees", json=payload)
            if response is not None:
                st.success(f"Employee created with ID {response.json()['id']}")

employees = fetch_employees()
options = {f"#{e['id']} — {e['name']}": e["id"] for e in employees}

with tab_update:
    if not options:
        st.info("No employees to update.")
    else:
        selected = st.selectbox("Select employee", options.keys(), key="update_select")
        employee_id = options[selected]
        current = next(e for e in employees if e["id"] == employee_id)
        with st.form("update_employee"):
            name = st.text_input("Name", value=current["name"])
            email = st.text_input("Email", value=current["email"])
            department = st.text_input("Department", value=current["department"])
            salary = st.number_input(
                "Salary", min_value=0.01, step=1000.0, format="%.2f",
                value=float(current["salary"]),
            )
            if st.form_submit_button("Update Employee"):
                payload = {
                    "name": name,
                    "email": email,
                    "department": department,
                    "salary": salary,
                }
                response = api("PUT", f"/employees/{employee_id}", json=payload)
                if response is not None:
                    st.success(f"Employee {employee_id} updated")
                    st.rerun()

with tab_delete:
    if not options:
        st.info("No employees to delete.")
    else:
        selected = st.selectbox("Select employee", options.keys(), key="delete_select")
        employee_id = options[selected]
        if st.button("Delete Employee", type="primary"):
            response = api("DELETE", f"/employees/{employee_id}")
            if response is not None:
                st.success(f"Employee {employee_id} deleted")
                st.rerun()
