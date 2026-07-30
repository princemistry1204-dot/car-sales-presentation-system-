import create as cr
import inputs
import streamlit as st

cr.create_tables()
layout , setting = inputs.page_config()

if setting == "Cars":
    st.title("Cars Info")
    inputs.cars_inputs()
    
if setting == "Customer":
    st.title("Customer Info")
    inputs.customer_inputs()
    
if setting == "Employees":
    st.title("Employees Info")
    inputs.employee_inputs()
       
if setting == "Booking":
    st.title("Booking Info")
    inputs.booking_inputs()

if setting == "Payments":
    st.title("Payment Info")
    inputs.payment_inputs()   

if setting == "Dashboard":
    inputs.dashboard()