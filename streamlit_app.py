import os

import requests
import streamlit as st

API_URL = os.environ.get("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Employee Management", page_icon="👥", layout="wide")
st.title("Employee Management")

api_url = st.sidebar.text_input("API base URL", value=API_URL).rstrip("/")

if st.session_state.get("flash"):
    st.success(st.session_state.pop("flash"))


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


employees = fetch_employees()
options = {f"#{e['id']} — {e['name']}": e["id"] for e in employees}

tab_list, tab_add, tab_update, tab_delete = st.tabs(
    ["Employees", "Add Employee", "Update Employee", "Delete Employee"]
)

with tab_list:
    if st.button("Refresh"):
        st.rerun()
    if employees:
        st.dataframe(employees, use_container_width=True, hide_index=True)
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
                st.session_state["flash"] = (
                    f"Employee created with ID {response.json()['id']}"
                )
                st.rerun()

with tab_update:
    if not options:
        st.info("No employees to update.")
    else:
        selected = st.selectbox("Select employee", options.keys(), key="update_select")
        employee_id = options.get(selected)
        if employee_id is None:
            st.warning("Selected employee no longer exists.")
        else:
            current = next(e for e in employees if e["id"] == employee_id)
            with st.form(f"update_employee_{employee_id}"):
                name = st.text_input(
                    "Name", value=current["name"], key=f"update_name_{employee_id}"
                )
                email = st.text_input(
                    "Email", value=current["email"], key=f"update_email_{employee_id}"
                )
                department = st.text_input(
                    "Department",
                    value=current["department"],
                    key=f"update_department_{employee_id}",
                )
                salary = st.number_input(
                    "Salary",
                    min_value=0.01,
                    step=1000.0,
                    format="%.2f",
                    value=float(current["salary"]),
                    key=f"update_salary_{employee_id}",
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
                        st.session_state["flash"] = f"Employee {employee_id} updated"
                        st.rerun()

with tab_delete:
    if not options:
        st.info("No employees to delete.")
    else:
        selected = st.selectbox("Select employee", options.keys(), key="delete_select")
        employee_id = options.get(selected)
        if employee_id is None:
            st.warning("Selected employee no longer exists.")
        else:
            confirm = st.checkbox(
                "Confirm deletion", key=f"confirm_delete_{employee_id}"
            )
            if st.button("Delete Employee", type="primary", disabled=not confirm):
                response = api("DELETE", f"/employees/{employee_id}")
                if response is not None:
                    st.session_state["flash"] = f"Employee {employee_id} deleted"
                    st.rerun()
