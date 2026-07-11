import streamlit as st
import requests
import pandas as pd
import sqlite3
import plotly

conn = sqlite3.connect('cars.db')
cmd = conn.cursor()
import sqlite3

conn = sqlite3.connect("cars.db")
cmd = conn.cursor()

cmd.execute("""
CREATE TABLE IF NOT EXISTS cars(
    Car_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Brand TEXT,
    Model TEXT,
    Year INTEGER,
    Fuel_Type TEXT,
    Status TEXT
)
""")

cmd.execute("""
CREATE TABLE IF NOT EXISTS customer(
    Customer_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Name TEXT,
    Phone TEXT,
    Email TEXT,
    Driving_License TEXT
)
""")

cmd.execute("""
CREATE TABLE IF NOT EXISTS employees(
    Employee_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Emp_Name TEXT,
    Position TEXT,
    Phone TEXT,
    Salary REAL
)
""")

cmd.execute("""
CREATE TABLE IF NOT EXISTS booking(
    Booking_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Customer_ID INTEGER,
    Car_ID INTEGER,
    Employee_ID INTEGER,
    Booking_Date TEXT,
    Total_Amount REAL,
    Booking_Status TEXT
)
""")

cmd.execute("""
CREATE TABLE IF NOT EXISTS payment(
    Payment_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Booking_ID INTEGER,
    Payment_Date TEXT,
    Amount REAL,
    Payment_Method TEXT,
    Payment_Status TEXT
)
""")

conn.commit()
conn.close()


st.set_page_config(
    page_title="Automobile Management System",
    page_icon="🚗",
    layout="wide"
)
setting = st.sidebar.radio(" ", ["Cars","Customer","Booking","Employees","Payments","Dashboard"])

if setting == "Cars":
    st.title("Cars Info")

    st.subheader("Add Cars")

    brand = st.text_input("Brand")
    model = st.text_input("Model")
    year = int(st.number_input("Year"))
    fuel_type = st.text_input("Fuel Type")
    status = st.text_input("Status")

    car_data = {
        "brand": brand,
        "model": model,
        "year": year,
        "fuel_type": fuel_type,
        "status": status
    }

    if st.button("Submit", use_container_width=True,key="cars_submit"):
        res = requests.post(
            "http://127.0.0.1:5000/add_car",
            json=car_data
        )
        st.success(res.json()["message"])
        


    st.subheader("Cars List")

    response = requests.get("http://127.0.0.1:5000/get_cars")
    cars = response.json()
    df = pd.DataFrame(
        cars,
        columns=["Car ID","Brand","Model","Year","FuelType","Status"]
    )
    st.dataframe(df, hide_index=True)
    st.subheader("Update Cars")
    car_id = int(st.number_input("Car ID"))
    
    if st.button("Update", use_container_width=True,key="cars_update"):
        res = requests.put(
        f"http://127.0.0.1:5000/update_cars/{car_id}",
        json=car_data
    )

        st.success(res.json()["message"])
       
if setting == "Customer":
    st.title("Customer Info")

    st.subheader("Add Customer")
    name = st.text_input("Name")
    cust_phone = st.number_input("Phone No")
    email = st.text_input("Email")
    driving_license = st.text_input("Driving License")
    btn = st.button("Submit", use_container_width=True,key="cust_submit")

    cust_data = {
        "name": name,
        "cust_phone": cust_phone,
        "email": email,
        "driving_license": driving_license
    }

    if btn:
        res = requests.post("http://127.0.0.1:5000/add_customer", json=cust_data)
        st.success(res.json()["message"])
 
    st.subheader("Customer List")
    response  = requests.get("http://127.0.0.1:5000/get_customers")
    data = response.json()
    df = pd.DataFrame(data,columns=["ID","Name","Phone","Email","Driving License"])
    st.dataframe(df,hide_index=True)
    
    st.subheader("Select Customer")
    id = st.selectbox("Select Your ID",df["ID"])
    customer = df[df["ID"]==id]
    st.write(customer)
    
    cust_id = int(st.number_input("Customer ID"))
    st.subheader("Update Customer")
    if st.button("Update", use_container_width=True,key="cust_update"):
        response = requests.put(f"http://127.0.0.1:5000/update_customer/{cust_id}",json=cust_data)
        st.success(response.json()["message"])
        
if setting == "Employees":

    st.title("Employees Info")
    emp_name = st.text_input("Employee Name")
    position = st.text_input("Position")
    emp_phone = st.number_input("Phone No")
    salary = st.number_input("Salary")

    btn = st.button("Submit", use_container_width=True,key="emp_submit")

    data = {
        "emp_name": emp_name,
        "position": position,
        "emp_phone": emp_phone,
        "salary": salary
    }

    if btn:
        res = requests.post("http://127.0.0.1:5000/add_employee", json=data)
        st.success(res.json()["message"])
          
if setting == "Booking":

    st.title("Booking Info")
    cust_id = st.number_input("Customer ID")
    car_id = st.number_input("Car ID")
    emp_id = st.number_input("Employee ID")
    book_date = st.text_input("Booking Date")
    book_amount = st.number_input("Amount")
    book_status = st.text_input("Status")

    btn = st.button("Submit", use_container_width=True,key="book_submit")

    data = {
        "cust_id": cust_id,
        "car_id": car_id,
        "emp_id": emp_id,
        "book_date": book_date,
        "book_amount": book_amount,
        "book_status": book_status
    }

    if btn:
        res = requests.post("http://127.0.0.1:5000/add_booking", json=data)
        st.success(res.json()["message"])

if setting == "Payments":

    st.title("Payment Info")
    booking_id = st.number_input("Booking ID")
    payment_date = st.text_input("Payment Date")
    payment_amount = st.number_input("Amount")
    payment_method = st.text_input("Method")
    payment_status = st.text_input("Status")

    btn = st.button("Submit", use_container_width=True,key="pay_submit")

    data = {
        "booking_id": booking_id,
        "payment_date": payment_date,
        "payment_amount": payment_amount,
        "payment_method": payment_method,
        "payment_status": payment_status
    }

    if btn:
        res = requests.post("http://127.0.0.1:5000/add_payment", json=data)
        st.success(res.json()["message"])
        

if setting == "Dashboard":
    res = requests.get("http://127.0.0.1:5000/select")
    data = res.json()

    df = pd.DataFrame(data, columns=[
            "Name",
            "Brand",
            "Model",
            "Fuel_Type",
            "Booking_Date",
            "Booking_Status",
            "Amount",
            "Payment_Method",
            "Payment_Status",
            "Employee_Name"
        ])

    st.dataframe(df, hide_index=True)
    