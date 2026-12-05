 
import streamlit as st
import pandas as pd
import numpy as np

from datetime import date, timedelta

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="PharmaAI",
    page_icon="💊",
    layout="wide"
)

# ==========================================
# CUSTOM STYLING
# ==========================================

st.markdown("""
<style>
.stApp {
    background: linear-gradient(
        135deg,
        #DCEBFA 0%,
        #EEF5FC 50%,
        #D6E6F7 100%
    );
}

[data-testid="stMain"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background-color: #C9DDF2;
}

.stApp p,
.stApp label,
.stApp li {
    color: #18324B;
}

h1, h2, h3, h4 {
    color: #123B63 !important;
}

[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #DCE6F1;
    padding: 18px;
    border-radius: 12px;
    box-shadow: 0 2px 6px rgba(0,0,0,0.04);
}

[data-testid="stMetric"] label,
[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #123B63 !important;
}

.stButton > button {
    background-color: #1769AA;
    color: white;
    border-radius: 8px;
}

/* Fix visibility of buttons and interactive elements */

.stButton > button,
.stDownloadButton > button {
    background-color: #1769AA !important;
    color: #FFFFFF !important;
    border: none !important;
}

.stButton > button *,
.stDownloadButton > button * {
    color: #FFFFFF !important;
}

/* Sidebar navigation */
[data-testid="stSidebar"] [role="radiogroup"] label {
    color: #123B63 !important;
}

/* Selected navigation option */
[data-testid="stSidebar"] [role="radiogroup"] label p {
    color: #123B63 !important;
}

/* Text inputs */
.stTextInput input,
.stChatInput input,
.stSelectbox div[data-baseweb="select"] {
    background-color: #FFFFFF !important;
    color: #18324B !important;
}

/* Expanders */
[data-testid="stExpander"] {
    background-color: #FFFFFF !important;
    border: 1px solid #DCE6F1 !important;
    border-radius: 10px;
}

[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary * {
    color: #123B63 !important;
}

/* Alerts and information boxes */
[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
    color: #18324B !important;
}

/* Chat messages */
[data-testid="stChatMessage"] p {
    color: #18324B !important;
}

/* Download report text */
[data-testid="stSidebar"] .stDownloadButton button {
    color: #FFFFFF !important;
    background-color: #1769AA !important;
}
/* Date picker popup readability */
[data-baseweb="popover"] {
    background-color: #ffffff !important;
    color: #1f2937 !important;
}

[data-baseweb="calendar"] {
    background-color: #ffffff !important;
    color: #1f2937 !important;
}

[data-baseweb="calendar"] * {
    color: #1f2937 !important;
}

[data-baseweb="calendar"] button {
    background-color: #ffffff !important;
    color: #1f2937 !important;
}

[data-baseweb="calendar"] button:hover {
    background-color: #dbeafe !important;
}

[data-baseweb="calendar"] [aria-selected="true"] {
    background-color: #2563eb !important;
    color: #ffffff !important;
}
/* Force light theme inside date picker popup */
div[data-baseweb="popover"],
div[data-baseweb="popover"] > div {
    background: #ffffff !important;
    color: #1f2937 !important;
}

div[data-baseweb="calendar"] {
    background: #ffffff !important;
    color: #1f2937 !important;
}

div[data-baseweb="calendar"] * {
    color: #1f2937 !important;
}

div[data-baseweb="calendar"] button,
div[data-baseweb="calendar"] button span {
    background-color: #ffffff !important;
    color: #1f2937 !important;
}

div[data-baseweb="calendar"] button:hover {
    background-color: #dbeafe !important;
}

div[data-baseweb="calendar"] button[aria-pressed="true"],
div[data-baseweb="calendar"] button[aria-selected="true"] {
    background-color: #2563eb !important;
    color: #ffffff !important;
}

div[data-baseweb="calendar"] button[aria-selected="true"] * {
    color: #ffffff !important;
}
/* Maroon alert background with white text */
[data-testid="stAlert"],
[data-testid="stAlert"] > div,
[data-testid="stAlert"] > div > div {
    background-color: #800000 !important;
    background: #800000 !important;
    color: #ffffff !important;
    border: 1px solid #600000 !important;
}

[data-testid="stAlert"] * {
    color: #ffffff !important;
}

[data-testid="stAlert"] svg {
    fill: #ffffff !important;
    color: #ffffff !important;
}
/* Force alert text to pure white */
[data-testid="stAlert"],
[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] div,
[data-testid="stAlert"] label,
[data-testid="stAlert"] strong,
[data-testid="stAlert"] [data-testid="stMarkdownContainer"],
[data-testid="stAlert"] [data-testid="stMarkdownContainer"] * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# LOAD DATA
# ==========================================

@st.cache_data
def load_data():

    medicine = pd.read_excel(
        "PharmaAI_Sample_Medicine_Data_FSN_Updated.xlsx",
        sheet_name="Medicine_Master"
    )

    batches = pd.read_excel(
        "PharmaAI_Sample_Medicine_Data_FSN_Updated.xlsx",
        sheet_name="Stock_Batches"
    )

    sales = pd.read_excel(
        "PharmaAI_Sample_Medicine_Data_FSN_Updated.xlsx",
        sheet_name="Sales_History"
    )

    return medicine, batches, sales


medicine, batches, sales = load_data()


# ==========================================
# DATA PREPARATION
# ==========================================

batches["Expiry_Date"] = pd.to_datetime(
    batches["Expiry_Date"]
)

batches["Manufacturing_Date"] = pd.to_datetime(
    batches["Manufacturing_Date"]
)

sales["Sale_Date"] = pd.to_datetime(
    sales["Sale_Date"]
)

today = pd.Timestamp(date.today())

inventory = batches.merge(
    medicine,
    on="Medicine_ID",
    how="left"
)

inventory["Stock_Value"] = (
    inventory["Available_Quantity"] *
    inventory["Purchase_Price_INR"]
)

total_medicines = medicine["Medicine_ID"].nunique()

total_stock = batches["Available_Quantity"].sum()

inventory_value = inventory["Stock_Value"].sum()

low_stock = (
    inventory.groupby(
        ["Medicine_ID", "Medicine_Name", "Safety_Stock_Units"],
        as_index=False
    )["Available_Quantity"].sum()
)

low_stock = low_stock[
    low_stock["Available_Quantity"] <=
    low_stock["Safety_Stock_Units"]
]

expiring_soon = batches[
    (batches["Expiry_Date"] >= today) &
    (batches["Expiry_Date"] <= today + timedelta(days=30))
]

expired_stock = batches[
    batches["Expiry_Date"] < today
]

# ==========================================
# DEMAND FORECASTING AND REORDER CALCULATIONS
# ==========================================

history_days = max(
    1,
    (sales["Sale_Date"].max() -
     sales["Sale_Date"].min()).days + 1
)

total_sales = sales.groupby(
    "Medicine_ID"
)["Quantity_Sold"].sum()

demand = medicine.copy()

demand["Total_Sold"] = (
    demand["Medicine_ID"]
    .map(total_sales)
    .fillna(0)
)

demand["Average_Daily_Demand"] = (
    demand["Total_Sold"] / history_days
)

demand["Lead_Time_Demand"] = (
    demand["Average_Daily_Demand"] *
    demand["Lead_Time_Days"]
)

demand["Reorder_Point"] = (
    demand["Lead_Time_Demand"] +
    demand["Safety_Stock_Units"]
)

demand["Forecast_30_Days"] = (
    demand["Average_Daily_Demand"] * 30
)

current_stock = batches.groupby(
    "Medicine_ID"
)["Available_Quantity"].sum()

demand["Available_Quantity"] = (
    demand["Medicine_ID"]
    .map(current_stock)
    .fillna(0)
)

demand["Target_Stock"] = (
    demand["Forecast_30_Days"] +
    demand["Safety_Stock_Units"]
)

demand["Recommended_Order"] = np.maximum(
    0,
    np.ceil(
        demand["Target_Stock"] -
        demand["Available_Quantity"]
    )
)

demand["Reorder_Status"] = np.where(
    demand["Available_Quantity"] <= demand["Reorder_Point"],
    "Reorder Required",
    "Sufficient Stock"
)


# ==========================================
# TRANSACTION MANAGEMENT
# ==========================================

import os
from datetime import datetime

TRANSACTION_FILE = "transactions.csv"

TRANSACTION_COLUMNS = [
    "Transaction_ID",
    "Date",
    "Medicine_ID",
    "Transaction_Type",
    "Quantity",
    "Batch_Details",
    "Remarks"
]


def load_transactions():

    if os.path.exists(TRANSACTION_FILE):

        transactions = pd.read_csv(TRANSACTION_FILE)

        # Add Batch_Details to older transaction records
        if "Batch_Details" not in transactions.columns:
            transactions["Batch_Details"] = ""

        # Keep columns in the correct order
        transactions = transactions[TRANSACTION_COLUMNS]

        return transactions

    return pd.DataFrame(columns=TRANSACTION_COLUMNS)


def save_transaction(
    medicine_id,
    transaction_type,
    quantity,
    remarks,
    batch_details=""
):

    transactions = load_transactions()

    new_transaction = pd.DataFrame([{
        "Transaction_ID": f"TXN{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
        "Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Medicine_ID": medicine_id,
        "Transaction_Type": transaction_type,
        "Quantity": quantity,
        "Batch_Details": batch_details,
        "Remarks": remarks
    }])

    transactions = pd.concat(
        [transactions, new_transaction],
        ignore_index=True
    )

    transactions.to_csv(
        TRANSACTION_FILE,
        index=False
    )

    return True


transactions = load_transactions()

# ==========================================
# BATCH INVENTORY INITIALIZATION
# ==========================================

BATCH_FILE = "batch_inventory.csv"
st.write("Batch inventory file location:", os.path.abspath(BATCH_FILE))
def load_batch_inventory():

    if os.path.exists(BATCH_FILE):

        batch_data = pd.read_csv(BATCH_FILE)

        if not batch_data.empty:
            return batch_data

    # Initialize from original Excel batch records
    batch_data = batches[
        [
            "Batch_ID",
            "Medicine_ID",
            "Batch_Number",
            "Available_Quantity",
            "Expiry_Date"
        ]
    ].copy()

    batch_data["Expiry_Date"] = pd.to_datetime(
        batch_data["Expiry_Date"]
    ).dt.strftime("%Y-%m-%d")

    batch_data.to_csv(BATCH_FILE, index=False)

    return batch_data


batch_inventory = load_batch_inventory()

batch_inventory["Expiry_Date"] = pd.to_datetime(
    batch_inventory["Expiry_Date"],
    format="mixed",
    dayfirst=True
)

batch_inventory["Available_Quantity"] = pd.to_numeric(
    batch_inventory["Available_Quantity"],
    errors="coerce"
).fillna(0)


# ==========================================
# FEFO STOCK OUT ALLOCATION
# ==========================================


def allocate_fefo_stock(medicine_id, quantity):

    global batch_inventory

    today = pd.Timestamp(date.today())

    # Select non-expired batches of the selected medicine
    eligible_batches = batch_inventory[
        (batch_inventory["Medicine_ID"] == medicine_id) &
        (batch_inventory["Expiry_Date"] >= today) &
        (batch_inventory["Available_Quantity"] > 0)
    ].copy()

    # Sort by earliest expiry date
    eligible_batches = eligible_batches.sort_values(
        "Expiry_Date",
        ascending=True
    )

    available = eligible_batches["Available_Quantity"].sum()

    if quantity > available:
        return False, "Insufficient usable stock.", ""

    remaining = quantity
    allocated_batches = []

    # Deduct stock from earliest-expiring batches first
    for index in eligible_batches.index:

        if remaining <= 0:
            break

        batch_quantity = batch_inventory.loc[
            index, "Available_Quantity"
        ]

        deduction = min(batch_quantity, remaining)

        batch_inventory.loc[
            index, "Available_Quantity"
        ] -= deduction

        batch_number = batch_inventory.loc[
            index, "Batch_Number"
        ]

        expiry = batch_inventory.loc[
            index, "Expiry_Date"
        ].strftime("%Y-%m-%d")

        allocated_batches.append(
            f"{batch_number}: {deduction} units (Expiry: {expiry})"
        )

        remaining -= deduction

    # Refresh expiry and usable stock calculations
    today = pd.Timestamp(date.today())

    batch_inventory["Is_Expired"] = (
        batch_inventory["Expiry_Date"] < today
    )

    batch_inventory["Usable_Quantity"] = np.where(
        batch_inventory["Is_Expired"],
        0,
        batch_inventory["Available_Quantity"]
    )

    # Save updated batch quantities
    batch_inventory.to_csv(
        BATCH_FILE,
        index=False
    )

    batch_details = "; ".join(allocated_batches)

    return True, "Stock deducted using FEFO successfully.", batch_details
# ==========================================
# FEFO BATCH INVENTORY CALCULATIONS
# ==========================================

today = pd.Timestamp(date.today())

# Exclude expired batches from usable stock
batch_inventory["Is_Expired"] = (
    batch_inventory["Expiry_Date"] < today
)

batch_inventory["Usable_Quantity"] = np.where(
    batch_inventory["Is_Expired"],
    0,
    batch_inventory["Available_Quantity"]
)
# Save refreshed batch inventory calculations
batch_inventory.to_csv(
    BATCH_FILE,
    index=False
)
# Calculate usable stock for each medicine
adjusted_stock = batch_inventory.groupby(
    "Medicine_ID"
)["Usable_Quantity"].sum()


# Update total usable stock
total_stock = adjusted_stock.sum()


# Update demand and reorder calculations
demand["Available_Quantity"] = (
    demand["Medicine_ID"]
    .map(adjusted_stock)
    .fillna(0)
)

demand["Recommended_Order"] = np.maximum(
    0,
    np.ceil(
        demand["Target_Stock"] -
        demand["Available_Quantity"]
    )
)

demand["Reorder_Status"] = np.where(
    demand["Available_Quantity"] <= demand["Reorder_Point"],
    "Reorder Required",
    "Sufficient Stock"
)


# Update low-stock medicine list
low_stock = medicine[
    ["Medicine_ID", "Medicine_Name", "Safety_Stock_Units"]
].copy()

low_stock["Available_Quantity"] = (
    low_stock["Medicine_ID"]
    .map(adjusted_stock)
    .fillna(0)
)

low_stock = low_stock[
    low_stock["Available_Quantity"] <=
    low_stock["Safety_Stock_Units"]
]


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================
# Calculate live inventory value for sidebar
current_inventory = batch_inventory.merge(
    medicine[
        ["Medicine_ID", "Purchase_Price_INR"]
    ],
    on="Medicine_ID",
    how="left"
)

inventory_value = (
    current_inventory["Available_Quantity"] *
    current_inventory["Purchase_Price_INR"]
).sum()
with st.sidebar:

    st.title("💊 PharmaAI")

    st.caption("PHARMACY INVENTORY INTELLIGENCE")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Overview",
            "Inventory",
            "Alerts",
            "Forecast & Reordering",
            "Inventory Analysis",
            "Stock Management",
            "AI Assistant"
        ]
    )

    st.divider()

    st.subheader("System Overview")

    st.metric("Medicines", total_medicines)

    st.metric("Available Stock", f"{total_stock:,.0f} units")

    st.metric("Inventory Value", f"₹{inventory_value:,.0f}")

    st.divider()

    st.caption("Academic MMS Project")
    st.caption("PharmaAI Version 1.0")


# ==========================================
# PAGE: STOCK MANAGEMENT
# ==========================================

if page == "Inventory Analysis":

    st.title("📊 Inventory Analysis")

    st.write(
        "ABC Analysis classifies medicines according to their contribution "
        "to total inventory value."
    )

    # Prepare current inventory data
    abc_data = batch_inventory.merge(
        medicine[
            [
                "Medicine_ID",
                "Medicine_Name",
                "Category",
                "Purchase_Price_INR"
            ]
        ],
        on="Medicine_ID",
        how="left"
    )

    # Calculate usable stock value
    abc_data["Usable_Stock_Value"] = (
        abc_data["Usable_Quantity"] *
        abc_data["Purchase_Price_INR"]
    )

    
    # Summarise value and quantity medicine-wise
    abc_summary = abc_data.groupby(
        ["Medicine_ID", "Medicine_Name", "Category"],
        as_index=False
    ).agg(
        Usable_Stock_Value=("Usable_Stock_Value", "sum"),
        Usable_Quantity=("Usable_Quantity", "sum")
    )

    # ABC classification based on inventory value
    abc_summary = abc_summary.sort_values(
        "Usable_Stock_Value",
        ascending=False
    )

    total_value = abc_summary["Usable_Stock_Value"].sum()

    if total_value > 0:

        abc_summary["Value_Contribution_%"] = (
            abc_summary["Usable_Stock_Value"] /
            total_value * 100
        )

        abc_summary["Cumulative_Value_%"] = (
            abc_summary["Value_Contribution_%"].cumsum()
        )

        previous_cumulative = (
            abc_summary["Cumulative_Value_%"] -
            abc_summary["Value_Contribution_%"]
        )

        abc_summary["ABC_Category"] = np.where(
            previous_cumulative < 70,
            "A",
            np.where(previous_cumulative < 90, "B", "C")
        )

        # ABC classification based on stock quantity
        quantity_summary = abc_summary[
            ["Medicine_ID", "Usable_Quantity"]
        ].copy()

        quantity_summary = quantity_summary.sort_values(
            "Usable_Quantity",
            ascending=False
        )

        total_quantity = quantity_summary["Usable_Quantity"].sum()

        if total_quantity > 0:

            quantity_summary["Quantity_Contribution_%"] = (
                quantity_summary["Usable_Quantity"] /
                total_quantity * 100
            )

            quantity_summary["Cumulative_Quantity_%"] = (
                quantity_summary["Quantity_Contribution_%"].cumsum()
            )

            previous_quantity = (
                quantity_summary["Cumulative_Quantity_%"] -
                quantity_summary["Quantity_Contribution_%"]
            )

            quantity_summary["ABC_Quantity_Category"] = np.where(
                previous_quantity < 70,
                "A",
                np.where(previous_quantity < 90, "B", "C")
            )

            abc_summary["ABC_Quantity_Category"] = (
                abc_summary["Medicine_ID"].map(
                    quantity_summary.set_index("Medicine_ID")[
                        "ABC_Quantity_Category"
                    ]
                )
            )

        else:
            abc_summary["ABC_Quantity_Category"] = "C"

        # Classification summary
        

        st.divider()

        # Results table
        st.subheader("ABC Analysis Results")

        st.dataframe(
            abc_summary[
                [
                    "Medicine_ID",
                    "Medicine_Name",
                    "Usable_Stock_Value",
                    "ABC_Category",
                    "Usable_Quantity",
                    "ABC_Quantity_Category"
                ]
            ],
            use_container_width=True,
            hide_index=True
        )

        # Combined Bar and Line Chart
        st.subheader("ABC Analysis: Inventory Value vs Stock Quantity")

        import plotly.graph_objects as go

        categories = ["A", "B", "C"]

        value_by_category = (
            abc_summary.groupby("ABC_Category")["Usable_Stock_Value"]
            .sum()
            .reindex(categories, fill_value=0)
        )

        quantity_by_category = (
         abc_summary.groupby("ABC_Category")["Usable_Quantity"]
            .sum()
            .reindex(categories, fill_value=0)
        )
        st.subheader("ABC Chart Data Check")

        chart_check = abc_summary.groupby("ABC_Category").agg(
            Total_Value=("Usable_Stock_Value", "sum"),
            Total_Quantity=("Usable_Quantity", "sum")
        ).reindex(["A", "B", "C"], fill_value=0)

        st.dataframe(chart_check)

        fig = go.Figure()

        fig.add_trace(
            go.Bar(
                x=categories,
                y=value_by_category.values,
                name="Inventory Value (₹)",
                yaxis="y"
            )
        )

        fig.add_trace(
            go.Scatter(
                x=categories,
                y=quantity_by_category.values,
                name="Stock Quantity (Units)",
                mode="lines+markers",
                line=dict(width=4),
                marker=dict(size=10),
                yaxis="y2"
            )
        )

        fig.update_layout(
            xaxis_title="ABC Categories",
            yaxis=dict(
                title="Inventory Value (₹)",
                side="left"
            ),
            yaxis2=dict(
                title="Stock Quantity (Units)",
                overlaying="y",
                side="right"
            ),
            legend_title="Analysis",
            height=500
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    # Sort medicines by inventory value
    abc_summary = abc_summary.sort_values(
        "Usable_Stock_Value",
        ascending=False
    )

    total_value = abc_summary["Usable_Stock_Value"].sum()

    if total_value > 0:

        abc_summary["Value_Contribution_%"] = (
            abc_summary["Usable_Stock_Value"] /
            total_value * 100
        )

        abc_summary["Cumulative_Value_%"] = (
            abc_summary["Value_Contribution_%"].cumsum()
        )

        previous_cumulative = (
            abc_summary["Cumulative_Value_%"] -
            abc_summary["Value_Contribution_%"]
        )

        abc_summary["ABC_Category"] = np.where(
            previous_cumulative < 70,
            "A",
            np.where(
                previous_cumulative < 90,
                "B",
                "C"
            )
        )

        st.subheader("ABC Classification Summary")

        a, b, c = st.columns(3)

        a.metric(
            "A Category",
            len(abc_summary[abc_summary["ABC_Category"] == "A"])
        )

        b.metric(
            "B Category",
            len(abc_summary[abc_summary["ABC_Category"] == "B"])
        )

        c.metric(
            "C Category",
            len(abc_summary[abc_summary["ABC_Category"] == "C"])
        )

        st.divider()

        st.subheader("ABC Analysis Results")

        st.dataframe(
            abc_summary[
                [
                    "Medicine_ID",
                    "Medicine_Name",
                    "Usable_Stock_Value",
                    "Value_Contribution_%",
                    "Cumulative_Value_%",
                    "ABC_Category"
                ]
            ].round(2),
            use_container_width=True,
            hide_index=True
        )


    else:

        st.warning("No usable inventory value available for ABC analysis.")

    st.divider()

    st.subheader("FSN Analysis")

    st.write(
        "FSN Analysis classifies medicines based on their sales frequency "
        "during the available historical period."
    )

    # Calculate total days in sales history
    total_days = sales["Sale_Date"].nunique()

    # Count days on which each medicine recorded sales
    sales_activity = sales[
        sales["Quantity_Sold"] > 0
    ].groupby("Medicine_ID")["Sale_Date"].nunique()

    fsn_data = medicine[
        ["Medicine_ID", "Medicine_Name", "Category"]
    ].copy()

    fsn_data["Days_With_Sales"] = (
        fsn_data["Medicine_ID"]
        .map(sales_activity)
        .fillna(0)
    )

    # Calculate sales frequency
    fsn_data["Sales_Frequency_%"] = (
        fsn_data["Days_With_Sales"] /
        total_days * 100
    ) if total_days > 0 else 0
    st.subheader("FSN Frequency Check")

    st.write("Total days in sales history:", total_days)

    st.dataframe(
        fsn_data[
            [
                "Medicine_Name",
                "Days_With_Sales",
                "Sales_Frequency_%"
            ]
        ].sort_values(
            "Sales_Frequency_%",
            ascending=False
        ).round(2),
        use_container_width=True,
        hide_index=True
    )
    # Classify medicines
    fsn_data["FSN_Category"] = np.select(
        [
            fsn_data["Sales_Frequency_%"] >= 70,
            fsn_data["Sales_Frequency_%"] > 0
        ],
        [
            "Fast Moving",
            "Slow Moving"
        ],
        default="Non-Moving"
    )

    st.subheader("FSN Classification Summary")

    f, s, n = st.columns(3)

    f.metric(
        "Fast Moving",
        len(fsn_data[fsn_data["FSN_Category"] == "Fast Moving"])
    )

    s.metric(
        "Slow Moving",
        len(fsn_data[fsn_data["FSN_Category"] == "Slow Moving"])
    )

    n.metric(
        "Non-Moving",
        len(fsn_data[fsn_data["FSN_Category"] == "Non-Moving"])
    )

    st.subheader("FSN Analysis Results")

    st.dataframe(
        fsn_data[
            [
                "Medicine_ID",
                "Medicine_Name",
                "Days_With_Sales",
                "Sales_Frequency_%",
                "FSN_Category"
            ]
        ].round(2),
        use_container_width=True,
        hide_index=True
    )

    st.subheader("FSN Category Distribution")

    st.bar_chart(
        fsn_data["FSN_Category"].value_counts()
    )

if page == "Stock Management":

    st.title("📋 Stock Management")

    st.write(
        "Record incoming and outgoing stock movements."
    )

    tab1, tab2, tab3 = st.tabs([
        "Stock In",
        "Stock Out",
        "Transaction History"
    ])

    with tab1:
        if "stock_in_reset" not in st.session_state:
            st.session_state.stock_in_reset = 0        

        st.subheader("Record New Stock")

        selected_in = st.selectbox(
            "Select Medicine",
            medicine["Medicine_Name"].tolist(),
            key=f"stock_in_medicine_{st.session_state.stock_in_reset}"
        )

        medicine_id_in = medicine.loc[
            medicine["Medicine_Name"] == selected_in,
            "Medicine_ID"
        ].iloc[0]

        quantity_in = st.number_input(
            "Quantity Received",
            min_value=1,
            step=1,
            key=f"quantity_in_{st.session_state.stock_in_reset}"
        )

        remarks_in = st.text_input(
            "Supplier / Remarks",
            key=f"remarks_in_{st.session_state.stock_in_reset}"
        )
        batch_number_in = st.text_input(
            "Batch Number",
            key=f"batch_number_in_{st.session_state.stock_in_reset}"
        )

        expiry_date_in = st.date_input(
            "Batch Expiry Date",
            min_value=date.today(),
            key=f"expiry_date_in_{st.session_state.stock_in_reset}"
        )

        if st.button("Confirm Stock In"):

            if not batch_number_in.strip():
                st.error("Please enter a batch number.")

            elif expiry_date_in <= date.today():
                st.error("Please enter a future expiry date.")

            else:
                new_batch = pd.DataFrame([{
                    "Batch_ID": f"NEW{datetime.now().strftime('%Y%m%d%H%M%S%f')}",
                    "Medicine_ID": medicine_id_in,
                    "Batch_Number": batch_number_in.strip(),
                    "Available_Quantity": quantity_in,
                    "Expiry_Date": pd.Timestamp(expiry_date_in)
                }])

                batch_inventory = pd.concat(
                    [batch_inventory, new_batch],
                    ignore_index=True
                )

                # Refresh expiry and usable stock calculations
                today = pd.Timestamp(date.today())

                batch_inventory["Is_Expired"] = (
                    batch_inventory["Expiry_Date"] < today
                )

                batch_inventory["Usable_Quantity"] = np.where(
                    batch_inventory["Is_Expired"],
                    0,
                    batch_inventory["Available_Quantity"]
                )

                batch_inventory.to_csv(
                    BATCH_FILE,
                    index=False
                )

                save_transaction(
                    medicine_id_in,
                    "Stock In",
                    quantity_in,
                    remarks_in
                )
                st.session_state.stock_in_reset += 1

                st.success("New batch added and Stock In recorded successfully!")
                st.rerun()
    with tab2:

        st.subheader("Record Stock Out")

        selected_out = st.selectbox(
            "Select Medicine",
            medicine["Medicine_Name"].tolist(),
            key="stock_out_medicine"
        )

        medicine_id_out = medicine.loc[
            medicine["Medicine_Name"] == selected_out,
            "Medicine_ID"
        ].iloc[0]

        current_quantity = int(
            batches.loc[
                batches["Medicine_ID"] == medicine_id_out,
                "Available_Quantity"
            ].sum()
        )

        st.metric(
            "Current Available Stock",
            f"{current_quantity} units"
        )

        quantity_out = st.number_input(
            "Quantity Sold / Removed",
            min_value=1,
            max_value=max(1, current_quantity),
            step=1,
            key="quantity_out"
        )

        remarks_out = st.text_input(
            "Reason / Remarks",
            key="remarks_out"
        )


        if st.button("Confirm Stock Out"):

            if quantity_out <= 0:
                st.error("Please enter a valid quantity.")

            else:
                success, message, batch_details = allocate_fefo_stock(
                    medicine_id_out,
                    quantity_out
                )

                if success:
                    save_transaction(
                        medicine_id_out,
                        "Stock Out",
                        quantity_out,
                        remarks_out,
                        batch_details=batch_details
                    )

                    st.success(message)
                    st.info(f"Batch allocation: {batch_details}")
                    st.rerun()

                else:
                    st.error(message)
    with tab3:

        st.subheader("Transaction History")

        transactions = load_transactions()

        if not transactions.empty:

            st.dataframe(
                transactions,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download Transaction History",
                data=transactions.to_csv(index=False),
                file_name="PharmaAI_Transaction_History.csv",
                mime="text/csv"
            )

        else:

            st.info("No transactions recorded yet.")

# ==========================================
# PAGE 1: OVERVIEW
# ==========================================


if page == "Overview":

    st.title("💊 PharmaAI")
    st.caption(
    "AI-Powered Pharmacy Inventory Management System | Academic Prototype"
)

    st.write(
        "AI-powered pharmacy inventory monitoring and decision support."
    )

    # Calculate live inventory value
    current_inventory = batch_inventory.merge(
        medicine[
            [
                "Medicine_ID",
                "Medicine_Name",
                "Category",
                "Purchase_Price_INR"
            ]
        ],
        on="Medicine_ID",
        how="left"
    )

    current_inventory["Stock_Value"] = (
        current_inventory["Available_Quantity"] *
        current_inventory["Purchase_Price_INR"]
    )

    inventory_value = current_inventory["Stock_Value"].sum()

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Medicines", total_medicines)

    col2.metric("Total Usable Stock Units", f"{total_stock:,.0f}")

    col3.metric("Inventory Value", f"₹{inventory_value:,.2f}")

    st.divider()

    st.subheader("Inventory Alert Summary")

    c1, c2, c3 = st.columns(3)

    c1.metric("Low Stock Medicines", len(low_stock))

    c2.metric("Expiring Batches", len(expiring_soon))

    c3.metric("Expired Batches", len(expired_stock))

    st.divider()

    st.subheader("Stock by Category")

    category_stock = current_inventory.groupby(
    "Category"
)["Usable_Quantity"].sum()

    st.bar_chart(category_stock)

    st.subheader("Top 5 Medicines by Sales")

    top_sales = sales.groupby(
        "Medicine_ID"
    )["Quantity_Sold"].sum().nlargest(5)

    top_sales = top_sales.reset_index().merge(
        medicine[["Medicine_ID", "Medicine_Name"]],
        on="Medicine_ID"
    )

    st.dataframe(
        top_sales[["Medicine_Name", "Quantity_Sold"]],
        use_container_width=True,
        hide_index=True
    )
# ==========================================
# PAGE 2: INVENTORY
# ==========================================

elif page == "Inventory":

    st.title("📦 Medicine Inventory")

    st.write("Search and review medicine and batch information.")

    search = st.text_input(
        "Search by medicine name or Medicine ID"
    )

    # Use updated batch-level inventory
    filtered_inventory = batch_inventory.merge(
        medicine[
            [
                "Medicine_ID",
                "Medicine_Name",
                "Category",
                "Purchase_Price_INR"
            ]
        ],
        on="Medicine_ID",
        how="left"
    )

    # Calculate stock value
    filtered_inventory["Stock_Value"] = (
        filtered_inventory["Available_Quantity"] *
        filtered_inventory["Purchase_Price_INR"]
    )

    if search:

        filtered_inventory = filtered_inventory[
            filtered_inventory["Medicine_Name"].str.contains(
                search,
                case=False,
                na=False
            ) |
            filtered_inventory["Medicine_ID"].str.contains(
                search,
                case=False,
                na=False
            )
        ]

    st.dataframe(
        filtered_inventory[
            [
                "Medicine_ID",
                "Medicine_Name",
                "Category",
                "Batch_Number",
                "Available_Quantity",
                "Purchase_Price_INR",
                "Expiry_Date",
                "Stock_Value"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        f"Showing {len(filtered_inventory)} batch records."
    )
# ==========================================
# PAGE 3: ALERTS
# ==========================================


elif page == "Alerts":

    st.title("⚠️ Inventory Alerts")

    # Prepare live batch inventory
    alert_batches = batch_inventory.merge(
        medicine[
            ["Medicine_ID", "Medicine_Name", "Category"]
        ],
        on="Medicine_ID",
        how="left"
    )

    today = pd.Timestamp(date.today())
    next_30_days = today + pd.Timedelta(days=30)

    # Calculate batches expiring within 30 days
    live_expiring_soon = alert_batches[
        (alert_batches["Expiry_Date"] >= today) &
        (alert_batches["Expiry_Date"] <= next_30_days) &
        (alert_batches["Available_Quantity"] > 0)
    ].copy()

    # Calculate expired batches
    live_expired_stock = alert_batches[
        (alert_batches["Expiry_Date"] < today) &
        (alert_batches["Available_Quantity"] > 0)
    ].copy()

    st.subheader("Low Stock Medicines")

    if len(low_stock) > 0:

        st.dataframe(
            low_stock,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.success("No low-stock medicines detected.")

    st.divider()

    st.subheader("Batches Expiring Within 30 Days")

    if len(live_expiring_soon) > 0:

        st.dataframe(
            live_expiring_soon[
                [
                    "Medicine_ID",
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

        st.success("No batches expiring within 30 days.")

    st.divider()

    st.subheader("Expired Batches")

    if len(live_expired_stock) > 0:

        st.dataframe(
            live_expired_stock[
                [
                    "Medicine_ID",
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

# ==========================================
# PAGE 4: FORECAST AND REORDERING
# ==========================================


elif page == "Forecast & Reordering":

    st.title("📈 Demand Forecast & Reordering")

    st.write(
        "Demand estimates are based on historical average daily sales."
    )

    st.subheader("Reorder Recommendations")

    st.dataframe(
        demand[
            [
                "Medicine_ID",
                "Medicine_Name",
                "Available_Quantity",
                "Average_Daily_Demand",
                "Lead_Time_Days",
                "Reorder_Point",
                "Forecast_30_Days",
                "Recommended_Order",
                "Reorder_Status"
            ]
        ],
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    st.subheader("Medicine Demand Forecast")

    selected_medicine = st.selectbox(
        "Select Medicine",
        medicine["Medicine_Name"].tolist()
    )

    selected_id = medicine.loc[
        medicine["Medicine_Name"] == selected_medicine,
        "Medicine_ID"
    ].iloc[0]

    selected_sales = sales[
        sales["Medicine_ID"] == selected_id
    ]

    monthly_sales = (
        selected_sales
        .set_index("Sale_Date")
        .resample("ME")["Quantity_Sold"]
        .sum()
    )

    st.subheader("Historical Monthly Sales")

    st.line_chart(monthly_sales)

    selected_demand = demand[
        demand["Medicine_ID"] == selected_id
    ].iloc[0]

    st.divider()

    st.subheader("Inventory Decision Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Current Usable Stock",
        f"{selected_demand['Available_Quantity']:.0f} units"
    )

    col2.metric(
        "Reorder Point",
        f"{selected_demand['Reorder_Point']:.0f} units"
    )

    col3.metric(
        "30-Day Demand Forecast",
        f"{selected_demand['Forecast_30_Days']:.0f} units"
    )

    st.subheader("Reorder Status")

    if selected_demand["Reorder_Status"] == "Reorder Required":

        st.error(
            "⚠️ REORDER REQUIRED: Current stock has reached or fallen "
            "below the reorder point."
        )

    else:

        st.success(
            "✓ SUFFICIENT STOCK: Current stock is above the reorder point."
        )

    st.metric(
        "Recommended Order Quantity",
        f"{selected_demand['Recommended_Order']:.0f} units"
    )

# ==========================================
# AI ASSISTANT
# ==========================================


def get_ai_response(question):

    q = question.lower()

    # Low stock medicines
    if "low stock" in q or ("low" in q and "stock" in q):

        if low_stock.empty:
            return "There are currently no low-stock medicines."

        result = []

        for _, row in low_stock.iterrows():
            result.append(
                f"{row['Medicine_Name']} ({row['Medicine_ID']}): "
                f"{row['Available_Quantity']:.0f} units available"
            )

        return "Low-stock medicines:\n\n" + "\n".join(result)

    # Expiring batches
    elif "expiring" in q:

        today = pd.Timestamp(date.today())
        next_30_days = today + pd.Timedelta(days=30)

        expiring = batch_inventory[
            (batch_inventory["Expiry_Date"] >= today) &
            (batch_inventory["Expiry_Date"] <= next_30_days) &
            (batch_inventory["Available_Quantity"] > 0)
        ].merge(
            medicine[["Medicine_ID", "Medicine_Name"]],
            on="Medicine_ID",
            how="left"
        )

        if expiring.empty:
            return "No batches are expiring within 30 days."

        result = []

        for _, row in expiring.iterrows():
            result.append(
                f"{row['Medicine_Name']} - "
                f"Batch {row['Batch_Number']}: "
                f"{row['Available_Quantity']:.0f} units, "
                f"Expiry: {row['Expiry_Date'].strftime('%d-%m-%Y')}"
            )

        return (
            f"{len(expiring)} batches are expiring within 30 days:\n\n"
            + "\n".join(result)
        )

    # Expired batches
    elif "expired" in q:

        today = pd.Timestamp(date.today())

        expired = batch_inventory[
            (batch_inventory["Expiry_Date"] < today) &
            (batch_inventory["Available_Quantity"] > 0)
        ]

        return f"There are {len(expired)} expired batches."

    # Reorder recommendations
    elif ("reorder" in q or "purchase" in q) and "value" not in q:

        reorder_list = demand[
            demand["Reorder_Status"] == "Reorder Required"
        ]

        if reorder_list.empty:
            return "No medicines currently require reordering."

        result = []

        for _, row in reorder_list.iterrows():
            result.append(
                f"{row['Medicine_Name']}: "
                f"{row['Available_Quantity']:.0f} units available, "
                f"recommended order: "
                f"{row['Recommended_Order']:.0f} units"
            )

        return (
            f"{len(reorder_list)} medicines require reordering:\n\n"
            + "\n".join(result)
        )

    # Inventory value
    elif "value" in q:

        return (
            f"The total inventory purchase value is "
            f"₹{inventory_value:,.2f}."
        )

    # Sales information
    elif "sales" in q or "top-selling" in q or "top selling" in q:

        top = sales.groupby(
            "Medicine_ID"
        )["Quantity_Sold"].sum().nlargest(5)

        names = medicine.set_index(
            "Medicine_ID"
        )["Medicine_Name"]

        result = []

        for med_id, qty in top.items():
            result.append(
                f"{names.get(med_id, med_id)}: {qty} units"
            )

        return "Top-selling medicines:\n\n" + "\n".join(result)

    # Total stock
    elif "stock" in q or "inventory" in q:

        return (
            f"The pharmacy has {total_stock:,.0f} "
            "usable units in stock."
        )

    # Medicine count
    elif "medicine" in q:

        return f"There are {total_medicines} registered medicines."

    else:

        return (
            "I can help with low-stock medicines, expiring batches, "
            "expired batches, reorder recommendations, inventory "
            "value, total stock and top-selling medicines."
        )


if page == "AI Assistant":

    st.title("🤖 PharmaAI Assistant")

    st.write(
        "Ask questions about the pharmacy inventory."
    )

    st.info(
        "This prototype uses a rule-based assistant, "
        "not a generative AI model."
    )

    if "messages" not in st.session_state:
        st.session_state.messages = []

    for message in st.session_state.messages:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    question = st.chat_input(
        "Ask about stock, expiry, sales or reordering..."
    )

    if question:

        st.session_state.messages.append(
            {"role": "user", "content": question}
        )

        answer = get_ai_response(question)

        st.session_state.messages.append(
            {"role": "assistant", "content": answer}
        )

        st.rerun()

# ==========================================
# EXCEL REPORT CENTRE
# ==========================================

from io import BytesIO

def create_excel_report(dataframe):

    output = BytesIO()

    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:

        dataframe.to_excel(
            writer,
            index=False,
            sheet_name="Report"
        )

    output.seek(0)

    return output.getvalue()


st.sidebar.divider()

with st.sidebar.expander("📥 Download Reports"):

    st.write("Generate and download inventory reports.")

    # Complete Inventory Report
    inventory_report = inventory.copy()

    inventory_report["Expiry_Date"] = (
        inventory_report["Expiry_Date"].dt.strftime("%d-%m-%Y")
    )

    st.download_button(
        label="Download Complete Inventory",
        data=create_excel_report(inventory_report),
        file_name="PharmaAI_Inventory_Report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    # Low Stock Report
    st.download_button(
        label="Download Low Stock Report",
        data=create_excel_report(low_stock),
        file_name="PharmaAI_Low_Stock_Report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    # Expiry Report
    expiry_report = batches[
        batches["Expiry_Date"] <= today + timedelta(days=30)
    ].copy()

    expiry_report["Expiry_Status"] = np.where(
        expiry_report["Expiry_Date"] < today,
        "Expired",
        "Expiring Soon"
    )

    expiry_report["Expiry_Date"] = (
        expiry_report["Expiry_Date"].dt.strftime("%d-%m-%Y")
    )

    st.download_button(
        label="Download Expiry Report",
        data=create_excel_report(expiry_report),
        file_name="PharmaAI_Expiry_Report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    # Forecast and Reorder Report
    st.download_button(
        label="Download Forecast Report",
        data=create_excel_report(demand),
        file_name="PharmaAI_Forecast_Reorder_Report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "PharmaAI | Academic MMS Project | "
    "Uses fictional data for demonstration only. "
    "All purchase and stock decisions require human approval."
)
