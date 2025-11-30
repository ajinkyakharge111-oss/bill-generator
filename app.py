import streamlit as st
from fpdf import FPDF
from datetime import datetime
import random
import string

# --- PDF GENERATOR CLASS ---
class BillGenerator(FPDF):
    def header(self):
        # Header Title "Booking History"
        self.set_font('Arial', 'B', 14)
        self.cell(0, 10, 'Booking History', 0, 1, 'L') 
        self.ln(5)

    def footer(self):
        # Footer Disclaimers
        self.set_y(-40)
        self.set_font('Arial', '', 8)
        self.set_text_color(100, 100, 100) # Grey
        
        self.multi_cell(0, 4, "This document is issued on request by the passenger.")
        self.ln(1)
        self.multi_cell(0, 4, "Rapido does not collect any fee/commission from passengers and shall not issue tax invoices to the passengers under this segment.")
        self.ln(1)
        self.multi_cell(0, 4, "The document may be used for all official / reimbursement purposes.")
        self.ln(1)
        self.multi_cell(0, 4, "*Selected Price refers to the initial price decided between User and Drivers from the estimated price range")

    def add_ride_details(self, data):
        self.set_text_color(0, 0, 0)
        
        # --- SECTION 1: RIDE DETAILS ---
        fields = [
            ("Customer Name", data["Customer Name"]),
            ("Ride ID", data["Ride ID"]),
            ("Driver name", data["Driver Name"]),
            ("Vehicle Number", data["Vehicle Number"]),
            ("Mode of Vehicle", data["Mode of Vehicle"]),
            ("Time of Ride", data["Time of Ride"]),
            ("Selected Price", " " + data["Selected Price"]) # Space for currency
        ]

        self.set_font('Arial', '', 10)
        line_height = 8

        for label, value in fields:
            # Column 1: Label (Grey)
            self.set_text_color(100, 100, 100)
            self.cell(50, line_height, label, 0, 0)
            
            # Column 2: Value (Black, Bold)
            self.set_text_color(0, 0, 0)
            self.set_font('Arial', 'B', 10)
            self.cell(0, line_height, str(value), 0, 1)
            self.set_font('Arial', '', 10)

        self.ln(5)
        self.set_draw_color(220, 220, 220)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

        # --- SECTION 2: LOCATIONS ---
        self.set_text_color(100, 100, 100)
        self.cell(50, 6, "Pick-up Address", 0, 1)
        self.set_text_color(0, 0, 0)
        self.set_font('Arial', '', 10)
        self.multi_cell(0, 5, data["Pick-up Location"])
        self.ln(4)

        self.set_text_color(100, 100, 100)
        self.cell(50, 6, "Drop-off Address", 0, 1)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 5, data["Drop-off Location"])

def create_pdf(data):
    pdf = BillGenerator()
    pdf.add_page()
    pdf.add_ride_details(data)
    return pdf.output(dest='S').encode('latin-1')

# --- HELPER: RANDOM ID ---
def generate_random_id():
    digits = ''.join(random.choices(string.digits, k=17))
    return f"RD{digits}"

# --- STREAMLIT UI ---
st.set_page_config(page_title="Ride Receipt", page_icon="🚖")
st.title("🚖 Receipt Generator")

if 'ride_id' not in st.session_state:
    st.session_state.ride_id = generate_random_id()

def update_id():
    st.session_state.ride_id = generate_random_id()

with st.form("receipt_form"):
    col_id1, col_id2 = st.columns([3, 1])
    with col_id1:
        ride_id = st.text_input("Ride ID", value=st.session_state.ride_id)
    with col_id2:
        st.text(" ")
        st.text(" ")
        st.form_submit_button("🔁", on_click=update_id)

    col1, col2 = st.columns(2)
    with col1:
        customer = st.text_input("Customer Name", "Ajinkya K")
        driver_name = st.text_input("Driver Name", "DipakPangarkar")
        vehicle_no = st.text_input("Vehicle Number", "MH43BC1477")
    
    with col2:
        ride_date = st.date_input("Date", datetime.now())
        ride_time = st.time_input("Time", datetime.now())
        mode = st.selectbox("Mode", ["Auto", "Bike", "Cab"])
        price = st.text_input("Price (₹)", "128")

    pickup = st.text_area("Pick-up", "P-131, Sector 1, MIDC Industrial Area...", height=70)
    dropoff = st.text_area("Drop-off", "Industrial Area, Digha Naka, Subhash Nagar...", height=70)

    submitted = st.form_submit_button("Generate PDF", use_container_width=True)

if submitted:
    dt_str = f"{ride_date.strftime('%b %d %Y')}, {ride_time.strftime('%I:%M %p')}"
    data = {
        "Customer Name": customer,
        "Ride ID": ride_id,
        "Driver Name": driver_name,
        "Vehicle Number": vehicle_no,
        "Mode of Vehicle": mode,
        "Time of Ride": dt_str,
        "Selected Price": price,
        "Pick-up Location": pickup,
        "Drop-off Location": dropoff
    }
    pdf_bytes = create_pdf(data)
    st.success("Receipt Ready!")
    st.download_button(label="Download PDF", data=pdf_bytes, file_name=f"Ride_Receipt_{ride_id}.pdf", mime="application/pdf", use_container_width=True)
