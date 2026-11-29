
import streamlit as st
import pandas as pd
import numpy as np

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="PharmaAI",
    page_icon="💊",
    layout="wide"
)

# ==========================================
# PROFESSIONAL INTERFACE STYLING
# ==========================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #DCEBFA 0%,
        #EEF5FC 50%,
        #D6E6F7 100%
    ) !important;
}

[data-testid="stMain"] {
    background: transparent !important;
}

[data-testid="stSidebar"] {
    background-color: #C9DDF2 !important;
}

h1 {
    color: #123B63;
    font-weight: 800;
}

h2, h3 {
    color: #174A75;
}

[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #DCE6F1;
    padding: 18px;
    border-radius: 12px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.04);
}

[data-testid="stSidebar"] {
    background-color: #EAF1F8;
}

.stButton > button {
    background-color: #1769AA;
    color: white;
    border-radius: 8px;
}

[data-testid="stDataFrame"] {
    border: 1px solid #DCE6F1;
    border-radius: 10px;
}

/* Improve text readability */

.stApp,
.stApp p,
.stApp label,
.stApp span,
.stApp li,
.stApp div,
.stMarkdown {
    color: #18324B;
}

h1, h2, h3, h4 {
    color: #123B63 !important;
}

/* Sidebar text */
[data-testid="stSidebar"] {
    color: #18324B !important;
}

/* Metric cards */
[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
}

[data-testid="stMetric"] label,
[data-testid="stMetric"] [data-testid="stMetricValue"],
[data-testid="stMetric"] [data-testid="stMetricDelta"] {
    color: #123B63 !important;
}

/* Table text */
[data-testid="stDataFrame"] {
    color: #18324B !important;
}

</style>
""", unsafe_allow_html=True)

# ==========================================
# LOAD EXCEL DATA
# ==========================================

@st.cache_data
def load_data():

    file_path = "PharmaAI_Sample_Medicine_Data.xlsx"

    medicines = pd.read_excel(
        file_path,
        sheet_name="Medicine_Master"
    )

    batches = pd.read_excel(
        file_path,
        sheet_name="Stock_Batches"
    )

    sales = pd.read_excel(
        file_path,
        sheet_name="Sales_History"
    )

    return medicines, batches, sales


medicines, batches, sales = load_data()

# ==========================================
# INVENTORY CALCULATIONS
# ==========================================

total_medicines = len(medicines)

total_stock = batches["Available_Quantity"].sum()

stock_details = batches.merge(
    medicines[["Medicine_ID", "Purchase_Price_INR"]],
    on="Medicine_ID",
    how="left"
)

inventory_value = (
    stock_details["Available_Quantity"] *
    stock_details["Purchase_Price_INR"]
).sum()

# Calculate medicine-wise stock
medicine_stock = (
    batches.groupby("Medicine_ID", as_index=False)
    ["Available_Quantity"].sum()
)

stock_status = medicines.merge(
    medicine_stock,
    on="Medicine_ID",
    how="left"
)

stock_status["Available_Quantity"] = (
    stock_status["Available_Quantity"].fillna(0)
)

# ==========================================
# LOW STOCK CALCULATION
# ==========================================

low_stock = stock_status[
    stock_status["Available_Quantity"] <
    stock_status["Safety_Stock_Units"]
].copy()

# ==========================================
# EXPIRY CALCULATIONS
# ==========================================

batches["Expiry_Date"] = pd.to_datetime(
    batches["Expiry_Date"],
    errors="coerce"
)

today = pd.Timestamp.today().normalize()

next_30_days = today + pd.Timedelta(days=30)

expiry_details = batches.merge(
    medicines[["Medicine_ID", "Medicine_Name"]],
    on="Medicine_ID",
    how="left"
)

expiry_details["Days_To_Expiry"] = (
    expiry_details["Expiry_Date"] - today
).dt.days

expiry_details = expiry_details[
    expiry_details["Available_Quantity"] > 0
]

expired_stock = expiry_details[
    expiry_details["Expiry_Date"] < today
].copy()

expiring_soon = expiry_details[
    (expiry_details["Expiry_Date"] >= today) &
    (expiry_details["Expiry_Date"] <= next_30_days)
].copy()

# ==========================================
# DEMAND ANALYSIS
# ==========================================

sales["Sale_Date"] = pd.to_datetime(
    sales["Sale_Date"],
    errors="coerce"
)

sales = sales.dropna(subset=["Sale_Date"])

# Use the complete period covered by sales history
history_start = sales["Sale_Date"].min()
history_end = sales["Sale_Date"].max()

history_days = max(
    (history_end - history_start).days + 1,
    1
)

total_sales = (
    sales.groupby("Medicine_ID")["Quantity_Sold"]
    .sum()
    .reset_index()
)

total_sales.columns = [
    "Medicine_ID",
    "Total_Units_Sold"
]

# ==========================================
# REORDER AND FORECAST ENGINE
# ==========================================

reorder_data = medicines.merge(
    stock_status[
        ["Medicine_ID", "Available_Quantity"]
    ],
    on="Medicine_ID",
    how="left"
)

reorder_data = reorder_data.merge(
    total_sales,
    on="Medicine_ID",
    how="left"
)

reorder_data["Total_Units_Sold"] = (
    reorder_data["Total_Units_Sold"].fillna(0)
)

reorder_data["Average_Daily_Demand"] = (
    reorder_data["Total_Units_Sold"] / history_days
)

reorder_data["Lead_Time_Demand"] = (
    reorder_data["Average_Daily_Demand"] *
    reorder_data["Lead_Time_Days"]
)

reorder_data["Reorder_Point"] = (
    reorder_data["Lead_Time_Demand"] +
    reorder_data["Safety_Stock_Units"]
)

reorder_data["Forecast_30_Days"] = (
    reorder_data["Average_Daily_Demand"] * 30
)

reorder_data["Target_Stock"] = (
    reorder_data["Forecast_30_Days"] +
    reorder_data["Safety_Stock_Units"]
)

reorder_data["Recommended_Order_Quantity"] = np.ceil(
    reorder_data["Target_Stock"] -
    reorder_data["Available_Quantity"]
).clip(lower=0).astype(int)

reorder_data["Reorder_Status"] = np.where(
    reorder_data["Available_Quantity"] <=
    reorder_data["Reorder_Point"],
    "Reorder Required",
    "Stock Sufficient"
)

reorder_recommendations = reorder_data[
    reorder_data["Reorder_Status"] == "Reorder Required"
].copy()

# ==========================================
# PHARMAAI SIDEBAR
# ==========================================

with st.sidebar:

    st.title("💊 PharmaAI")

    st.caption("PHARMACY INVENTORY INTELLIGENCE")

    st.divider()

    st.subheader("System Overview")

    st.metric(
        "Registered Medicines",
        total_medicines
    )

    st.metric(
        "Available Stock",
        f"{total_stock:,.0f} units"
    )

    st.metric(
        "Inventory Value",
        f"₹{inventory_value:,.0f}"
    )

    st.divider()

    st.subheader("Alert Summary")

    st.write(f"⚠️ Low stock: {len(low_stock)}")

    st.write(f"⏳ Expiring soon: {len(expiring_soon)}")

    st.write(f"❌ Expired batches: {len(expired_stock)}")

    st.divider()

    st.caption("Academic MMS Project")

    st.caption("PharmaAI Version 1.0")

# ==========================================
# DASHBOARD HEADING
# ==========================================

st.title("💊 PharmaAI")

st.subheader(
    "AI-Powered Pharmacy Inventory Management System"
)

st.write(
    "Intelligent pharmacy inventory monitoring, "
    "demand forecasting and reorder management."
)

st.caption(
    f"Sales history analysed: {history_days} days "
    f"({history_start.date()} to {history_end.date()})"
)

st.divider()

# ==========================================
# DASHBOARD METRICS
# ==========================================

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Medicines",
    total_medicines
)

col2.metric(
    "Total Stock Units",
    f"{total_stock:,.0f}"
)

col3.metric(
    "Estimated Inventory Value",
    f"₹{inventory_value:,.2f}"
)

st.divider()

# ==========================================
# ALERT SUMMARY
# ==========================================

st.header("🚨 Inventory Alerts")

alert1, alert2, alert3 = st.columns(3)

alert1.metric(
    "Low-Stock Medicines",
    len(low_stock)
)

alert2.metric(
    "Expiring Within 30 Days",
    len(expiring_soon)
)

alert3.metric(
    "Expired Batches",
    len(expired_stock)
)

# ==========================================
# LOW STOCK TABLE
# ==========================================

st.subheader("⚠️ Low-Stock Medicines")

if not low_stock.empty:

    st.warning(
        "Medicines below their safety-stock level."
    )

    st.dataframe(
        low_stock[
            [
                "Medicine_ID",
                "Medicine_Name",
                "Available_Quantity",
                "Safety_Stock_Units"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

else:

    st.success("No low-stock medicines detected.")

# ==========================================
# EXPIRY ALERTS
# ==========================================

st.subheader("⏳ Expiring Within 30 Days")

if not expiring_soon.empty:

    st.warning("Review the following batches.")

    st.dataframe(
        expiring_soon[
            [
                "Medicine_Name",
                "Batch_Number",
                "Available_Quantity",
                "Expiry_Date",
                "Days_To_Expiry"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

else:

    st.success(
        "No batches expiring within the next 30 days."
    )

st.subheader("❌ Expired Medicine Batches")

if not expired_stock.empty:

    st.error(
        "Expired batches with available stock detected."
    )

    st.dataframe(
        expired_stock[
            [
                "Medicine_Name",
                "Batch_Number",
                "Available_Quantity",
                "Expiry_Date"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

else:

    st.success("No expired batches detected.")

st.divider()

# ==========================================
# AUTOMATIC REORDER RECOMMENDATIONS
# ==========================================

st.header("🔄 Automatic Reorder Recommendations")

st.write(
    "Recommendations are calculated using historical demand, "
    "supplier lead time and safety stock."
)

st.metric(
    "Medicines Requiring Reorder",
    len(reorder_recommendations)
)

if not reorder_recommendations.empty:

    st.dataframe(
        reorder_recommendations[
            [
                "Medicine_ID",
                "Medicine_Name",
                "Available_Quantity",
                "Average_Daily_Demand",
                "Lead_Time_Days",
                "Reorder_Point",
                "Recommended_Order_Quantity",
                "Reorder_Status"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

else:

    st.success(
        "No medicines currently require reordering."
    )

st.divider()

# ==========================================
# DEMAND FORECASTING
# ==========================================

st.header("📈 Medicine Demand Forecasting")

selected_medicine = st.selectbox(
    "Select a medicine to view its demand forecast",
    medicines["Medicine_Name"].tolist()
)

selected_id = medicines.loc[
    medicines["Medicine_Name"] == selected_medicine,
    "Medicine_ID"
].iloc[0]

selected_sales = sales[
    sales["Medicine_ID"] == selected_id
].copy()

selected_daily_demand = reorder_data.loc[
    reorder_data["Medicine_ID"] == selected_id,
    "Average_Daily_Demand"
].iloc[0]

forecast_quantity = selected_daily_demand * 30

forecast_col1, forecast_col2 = st.columns(2)

forecast_col1.metric(
    "Average Daily Sales",
    f"{selected_daily_demand:.2f} units"
)

forecast_col2.metric(
    "Estimated 30-Day Demand",
    f"{forecast_quantity:.0f} units"
)

# Aggregate historical sales by month
selected_sales["Month"] = (
    selected_sales["Sale_Date"].dt.to_period("M").astype(str)
)

monthly_sales = (
    selected_sales.groupby("Month")["Quantity_Sold"]
    .sum()
    .reset_index()
)

st.subheader("Historical Monthly Sales")

st.bar_chart(
    monthly_sales,
    x="Month",
    y="Quantity_Sold"
)

st.caption(
    "Forecast uses average daily sales across the available "
    "history. It is a simple baseline forecast, not a "
    "machine-learning prediction."
)

st.divider()

# ==========================================
# MEDICINE INVENTORY
# ==========================================

st.header("📦 Medicine Inventory")

st.dataframe(
    medicines,
    use_container_width=True,
    hide_index=True
)

# ==========================================
# CATEGORY CHART
# ==========================================

st.header("📊 Medicines by Category")

category_data = (
    medicines["Category"]
    .value_counts()
    .reset_index()
)

category_data.columns = [
    "Category",
    "Number of Medicines"
]

st.bar_chart(
    category_data,
    x="Category",
    y="Number of Medicines"
)

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "PharmaAI Academic Prototype | Fictional sample data | "
    "All reorder recommendations require human approval."
)

# ==========================================
# PHARMAAI INTELLIGENT CHAT ASSISTANT
# ==========================================

st.divider()

st.header("🤖 PharmaAI Assistant")

st.write(
    "Ask questions about inventory, sales, "
    "expiry dates and reorder recommendations."
)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Function to process user questions
def get_ai_response(question):

    q = question.lower()

    # Low stock
    if "low stock" in q or "shortage" in q:

        if low_stock.empty:
            return "There are currently no medicines below their safety-stock levels."

        names = low_stock["Medicine_Name"].tolist()

        return (
            "The following medicines are below their safety-stock levels:\n\n"
            + "\n".join([f"- {name}" for name in names])
        )

    # Expiring medicines
    elif "expir" in q and "soon" in q:

        if expiring_soon.empty:
            return "No batches are expiring within the next 30 days."

        names = expiring_soon["Medicine_Name"].tolist()

        return (
            "Medicines with batches expiring within 30 days:\n\n"
            + "\n".join([f"- {name}" for name in names])
        )

    # Expired medicines
    elif "expired" in q:

        if expired_stock.empty:
            return "No expired batches with available stock were detected."

        names = expired_stock["Medicine_Name"].tolist()

        return (
            "Expired batches with available stock:\n\n"
            + "\n".join([f"- {name}" for name in names])
        )

    # Reorder recommendations
    elif "reorder" in q or "purchase" in q:

        if reorder_recommendations.empty:
            return "No medicines currently require reordering."

        result = reorder_recommendations[
            [
                "Medicine_Name",
                "Recommended_Order_Quantity"
            ]
        ]

        return (
            "Recommended medicines to reorder:\n\n"
            + result.to_string(index=False)
        )

    # Inventory value
    elif "inventory value" in q or "stock value" in q:

        return (
            f"The estimated inventory value is "
            f"₹{inventory_value:,.2f}."
        )

    # Total stock
    elif "total stock" in q or "stock units" in q:

        return (
            f"The total available inventory is "
            f"{total_stock:,.0f} units."
        )

    # Top selling medicines
    elif "top" in q and ("sales" in q or "selling" in q):

        top_sales = total_sales.merge(
            medicines[["Medicine_ID", "Medicine_Name"]],
            on="Medicine_ID",
            how="left"
        ).sort_values(
            "Total_Units_Sold",
            ascending=False
        ).head(5)

        return (
            "Top 5 medicines by total units sold:\n\n"
            + top_sales[
                ["Medicine_Name", "Total_Units_Sold"]
            ].to_string(index=False)
        )

    # Total medicines
    elif "total medicines" in q or "how many medicines" in q:

        return (
            f"There are {total_medicines} medicines "
            f"in the inventory."
        )

    # Help
    elif "help" in q:

        return (
            "You can ask me questions such as:\n\n"
            "- Which medicines are low in stock?\n"
            "- Which medicines are expiring soon?\n"
            "- Show expired medicines.\n"
            "- Which medicines need reorder?\n"
            "- What is the inventory value?\n"
            "- What is the total stock?\n"
            "- Show top 5 medicines by sales."
        )

    else:

        return (
            "I could not understand that question yet. "
            "Type 'help' to see the questions I can answer."
        )


# Chat input
user_question = st.chat_input(
    "Ask PharmaAI about your inventory..."
)

if user_question:

    # Display user message
    st.session_state.messages.append(
        {
            "role": "user",
            "content": user_question
        }
    )

    # Generate response
    answer = get_ai_response(user_question)

    # Save assistant response
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer
        }
    )

    # Refresh the dashboard
    st.rerun()
