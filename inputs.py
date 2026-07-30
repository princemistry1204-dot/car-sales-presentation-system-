def libaraies():
    import streamlit as st
    import requests
    import pandas as pd
    return st , requests , pd
    
def page_config():
    st , requests , pd = libaraies()
    layout = st.set_page_config(
    page_title="Automobile Management System",
    page_icon="🚗",
    layout="wide"
)
    setting = st.sidebar.radio(" ", ["Cars","Customer","Booking","Employees","Payments","Dashboard"])
    return layout , setting

def cars_inputs():
    st , requests , pd = libaraies()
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
    
def customer_inputs():
    st , requests , pd = libaraies()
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
    customers = response.json()
    df = pd.DataFrame(customers,columns=["ID","Name","Phone","Email","Driving License"])
    st.dataframe(df,hide_index=True)
    
    st.subheader("Select Customer")
    id = st.selectbox("Select Your ID",df["ID"])
    customer = df[df["ID"]==id]
    st.write(customer)
    
def employee_inputs():
        st , requests , pd = libaraies()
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
        res = requests.get("http://127.0.0.1:5000/get_employees")
        employees = res.json()
        df = pd.DataFrame(employees,columns=["ID","Name","Position","Phone","Salary"])
        st.dataframe(df,hide_index=True)
        
def booking_inputs():
        st , requests , pd = libaraies()
        st.subheader("Add Booking")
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
        res = requests.get("http://127.0.0.1:5000/get_bookings")
        bookings = res.json()
        df = pd.DataFrame(bookings,columns=["ID","Customer ID","Car ID","Employee ID","Booking Date","Amount","Status"])
        st.dataframe(df,hide_index=True)
        
def payment_inputs():
            st , requests , pd = libaraies()
            st.subheader("Add Payment")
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
            res = requests.get("http://127.0.0.1:5000/get_payments")
            payments = res.json()
            df = pd.DataFrame(payments,columns=["ID","Booking ID","Payment Date","Amount","Method","Status"])
            st.dataframe(df,hide_index=True)
            
def dashboard():
        st , requests , pd = libaraies()
        st.subheader("Dashboard")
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
        