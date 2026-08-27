import pandas as pd
import requests
import streamlit as st

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="Retail AI Optimizer", page_icon="🛒", layout="wide"
)


def api_request(method, path, **kwargs):
    try:
        return requests.request(
            method, f"{API_URL}{path}", timeout=10, **kwargs
        )
    except requests.RequestException as error:
        st.error(f"Backend unavailable: {error}")
        return None


def register_page():
    st.title("📝 Create Account")
    username = st.text_input("Username", key="register_username")
    password = st.text_input(
        "Password", type="password", key="register_password"
    )
    if st.button("Register", key="register_button"):
        response = api_request(
            "POST",
            "/register",
            json={"username": username, "password": password},
        )
        if response and response.status_code == 200:
            st.success("Registration successful! Please login.")
        elif response:
            st.error(
                response.json().get("detail", "Registration failed")
            )


def reset_password_page(use_current_user=False):
    st.title("🔑 Change Password")
    username = st.text_input(
        "Username",
        value=st.session_state.username if use_current_user else "",
        disabled=use_current_user,
        key="reset_username",
    )
    new_password = st.text_input(
        "New Password", type="password", key="reset_new_password"
    )
    confirm_password = st.text_input(
        "Confirm New Password",
        type="password",
        key="reset_confirm_password",
    )
    if st.button("Change Password", key="reset_password_button"):
        if not username.strip():
            st.error("Enter your username.")
            return
        if len(new_password) < 4:
            st.error("Password must contain at least 4 characters.")
            return
        if new_password != confirm_password:
            st.error("The passwords do not match.")
            return

        response = api_request(
            "POST",
            "/reset-password",
            json={"username": username, "new_password": new_password},
        )
        if response and response.status_code == 200:
            st.success(
                "Password changed successfully. You can now login."
            )
        elif response:
            st.error(
                response.json().get("detail", "Unable to change password")
            )


def change_username_page():
    st.title("👤 Change Username")
    current_username = st.text_input(
        "Current Username",
        value=st.session_state.username,
        key="current_username",
    )
    new_username = st.text_input("New Username", key="new_username")

    if st.button("Change Username", key="change_username_button"):
        response = api_request(
            "POST",
            "/change-username",
            json={
                "current_username": current_username,
                "new_username": new_username,
            },
        )
        if response and response.status_code == 200:
            st.session_state.username = response.json()["username"]
            st.success("Username changed successfully.")
        elif response:
            st.error(
                response.json().get("detail", "Unable to change username")
            )


def login_page():
    st.title("🛒 Dynamic Retail Price Optimization")
    st.subheader("🔐 Login")
    username = st.text_input("Username", key="login_username")
    password = st.text_input(
        "Password", type="password", key="login_password"
    )
    if st.button("Login", key="login_button"):
        response = api_request(
            "POST",
            "/login",
            json={"username": username, "password": password},
        )
        if response and response.status_code == 200:
            st.session_state.logged_in = True
            st.session_state.username = username
            st.rerun()
        elif response:
            st.error("Invalid username or password")


def add_product_page():
    st.header("➕ Add New Product")
    with st.form("product_form"):
        product_id = st.text_input("Product ID", key="new_product_id")
        product_name = st.text_input("Product Name", key="new_product_name")
        category = st.text_input(
            "Category", value="Fruit", key="new_product_category"
        )
        cost = st.number_input(
            "Cost Price", min_value=0.0, key="new_product_cost"
        )
        min_price = st.number_input(
            "Minimum Price", min_value=0.0, key="new_product_min"
        )
        max_price = st.number_input(
            "Maximum Price", min_value=0.0, key="new_product_max"
        )
        submit = st.form_submit_button("Add Product")

    if submit:
        if (
            not product_id.strip()
            or not product_name.strip()
            or not category.strip()
        ):
            st.error(
                "Product ID, product name, and category are required."
            )
            return

        if cost <= 0 or min_price <= 0 or max_price <= 0:
            st.error(
                "Cost, minimum price, and maximum price must all be greater than zero."
            )
            return

        if min_price > max_price:
            st.error("Minimum price cannot be greater than maximum price.")
            return

        if cost > max_price:
            st.error("Cost price cannot be greater than maximum price.")
            return

        response = api_request(
            "POST",
            "/products",
            json={
                "product_id": product_id.strip(),
                "product_name": product_name.strip(),
                "category": category.strip(),
                "cost": float(cost),
                "min_price": float(min_price),
                "max_price": float(max_price),
            },
        )
        if response and response.status_code == 200:
            st.success(
                "Product added successfully and is ready for optimization."
            )
            st.rerun()
        elif response:
            try:
                detail = response.json().get(
                    "detail", "Unable to add product"
                )
            except ValueError:
                detail = (
                    f"Unable to add product (HTTP {response.status_code})"
                )
            st.error(detail)


def load_products():
    response = api_request("GET", "/products")
    if not response or response.status_code != 200:
        return []
    return response.json()


def view_products_page():
    st.header("📋 Products")
    products = load_products()
    if products:
        st.dataframe(pd.DataFrame(products), use_container_width=True)
    else:
        st.info("No products added yet.")


def delete_product_page():
    st.header("🗑️ Delete Product")
    products = load_products()
    if not products:
        st.info("No products available to delete.")
        return

    products_by_name = {
        product["product_name"]: product for product in products
    }
    product_name = st.selectbox(
        "Select product to delete",
        list(products_by_name),
        key="delete_product",
    )
    selected = products_by_name[product_name]
    st.warning(
        f"This will permanently remove {product_name} from the catalog."
    )
    if st.button("Delete Product", key="delete_product_button"):
        response = api_request(
            "DELETE", f"/products/{selected['product_id']}"
        )
        if response and response.status_code == 200:
            st.success("Product deleted successfully.")
            st.rerun()
        elif response:
            st.error(
                response.json().get("detail", "Unable to delete product")
            )


def optimize_page():
    st.header("🤖 AI Price Optimization")
    products = load_products()
    if not products:
        st.warning("Add a product first.")
        return

    products_by_name = {
        product["product_name"]: product for product in products
    }
    product_name = st.selectbox(
        "Select Product", list(products_by_name), key="optimize_product"
    )
    selected = products_by_name[product_name]

    col1, col2 = st.columns(2)
    with col1:
        current_price = st.number_input(
            "Current Market Price",
            value=float(selected.get("current_price", selected["min_price"])),
            disabled=True,
            key="current_market_price",
        )
        competitor_price = st.number_input(
            "Competitor Price",
            value=float(selected.get("competitor_price", selected["min_price"] * 1.05)),
            disabled=True,
            key="competitor_market_price",
        )
    with col2:
        inventory = st.number_input(
            "Inventory", min_value=1, value=100, key="inventory"
        )
        promotion = st.selectbox(
            "Promotion", ["No", "Yes"], key="promotion"
        )
        season_options = ["Normal", "Festival"]
        default_season = selected.get("season", "Normal")
        season_index = (
            season_options.index(default_season)
            if default_season in season_options
            else 0
        )
        season_val = st.selectbox(
            "Season", season_options, index=season_index, key="selected_season"
        )

    st.caption(
        f"Reference: {selected.get('price_source', 'Default Catalog')} on {selected.get('reference_date', 'N/A')}. "
        "Connect a regional market API for live exchange prices."
    )

    if st.button("✨ Optimize Price", key="optimize_button"):
        response = api_request(
            "POST",
            "/optimize",
            json={
                "product_id": selected["product_id"],
                "current_price": current_price,
                "competitor_price": competitor_price,
                "inventory": inventory,
                "promotion": 1 if promotion == "Yes" else 0,
                "season": season_val,
            },
        )
        if response and response.status_code == 200:
            result = response.json()
            st.success("AI Optimization Complete!")
            metric1, metric2, metric3 = st.columns(3)
            metric1.metric(
                "Recommended Price", f"₹{result['recommended_price']:,.0f}"
            )
            metric2.metric(
                "Predicted Demand", f"{result['predicted_demand']} Units"
            )
            metric3.metric(
                "Expected Profit", f"₹{result['expected_profit']:,.0f}"
            )
            chart_df = pd.DataFrame(result["all_options"])
            st.subheader("📈 Profit Simulation")
            st.line_chart(chart_df.set_index("price")["profit"])
        elif response:
            st.error(
                response.json().get("detail", "Optimization failed")
            )


def dashboard():
    st.sidebar.title("🛒 Retail AI")
    st.sidebar.write(f"Welcome, **{st.session_state.username}**")
    page = st.sidebar.radio(
        "Navigation",
        [
            "🤖 Optimize Price",
            "➕ Add Product",
            "📋 Products",
            "🗑️ Delete Product",
            "👤 Change Username",
            "🔑 Change Password",
        ],
        key="navigation",
    )
    if st.sidebar.button("🚪 Logout", key="logout_button"):
        st.session_state.logged_in = False
        st.rerun()

    if page == "🤖 Optimize Price":
        optimize_page()
    elif page == "➕ Add Product":
        add_product_page()
    elif page == "📋 Products":
        view_products_page()
    elif page == "🗑️ Delete Product":
        delete_product_page()
    elif page == "👤 Change Username":
        change_username_page()
    else:
        reset_password_page(use_current_user=True)


if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""

if not st.session_state.logged_in:
    login_tab, register_tab, reset_tab = st.tabs(
        ["Login", "Register", "Forgot password?"]
    )
    with login_tab:
        login_page()
    with register_tab:
        register_page()
    with reset_tab:
        reset_password_page()
else:
    dashboard()