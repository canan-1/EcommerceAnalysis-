from flask import Flask, render_template, request, send_file
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import os
from reportlab.pdfgen import canvas

from config import Config
from models import db, Customer
app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)

# =========================
# FOLDERS
# =========================
UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs("static/images", exist_ok=True)
with app.app_context():
    db.create_all()

# =========================
# LOAD DATASET
# =========================
df = pd.read_csv("dataset/customer.csv")
print(df.columns)
with app.app_context():

    if Customer.query.count() == 0:

        for _, row in df.iterrows():

            customer = Customer(
                customer_id=row["CustomerID"],
                age=row["Age"],
                city=row["City"],
                product=row["Product"],
                price=row["Price"],
                visit_count=row["VisitCount"],
                purchased=row["Purchased"]
            )

            db.session.add(customer)

        db.session.commit()

        print("Customers imported successfully.")

        print("Customers imported into SQLite successfully.")



# =========================
# CREATE CHARTS
# =========================
def create_charts(data):

    if data.empty:
        return

    # Sales by Product
    product_counts = data["Product"].value_counts()

    if not product_counts.empty:
        plt.figure(figsize=(6,4))
        product_counts.plot(kind="bar")
        plt.title("Sales by Product")
        plt.tight_layout()
        plt.savefig("static/images/sales_chart.png")
        plt.close()

    # Customers by City
    city_counts = data["City"].value_counts()

    if not city_counts.empty:
        plt.figure(figsize=(6,4))
        city_counts.plot(kind="bar")
        plt.title("Customers by City")
        plt.tight_layout()
        plt.savefig("static/images/city_chart.png")
        plt.close()

    # Age Distribution
    if not data["Age"].empty:
        plt.figure(figsize=(6,4))
        plt.hist(data["Age"], bins=6)
        plt.title("Age Distribution")
        plt.tight_layout()
        plt.savefig("static/images/age_distribution.png")
        plt.close()

    # Product Distribution
    if not product_counts.empty:
        plt.figure(figsize=(6,6))
        plt.pie(product_counts, labels=product_counts.index, autopct="%1.1f%%")
        plt.title("Product Distribution")
        plt.savefig("static/images/product_distribution.png")
        plt.close()


# Create charts on startup
create_charts(df)


# =========================
# HOME PAGE
# =========================
@app.route("/", methods=["GET", "POST"])
def home():

    filtered_data = df.copy()

    selected_city = "All"
    selected_product = "All"

    if request.method == "POST":

        selected_city = request.form.get("city", "All")
        selected_product = request.form.get("product", "All")

        if selected_city != "All":
            filtered_data = filtered_data[
                filtered_data["City"] == selected_city
            ]

        if selected_product != "All":
            filtered_data = filtered_data[
                filtered_data["Product"] == selected_product
            ]

    # Burası home() fonksiyonunun içinde olmalı
    if not filtered_data.empty:
        create_charts(filtered_data)

    total_customers = len(filtered_data)

    if total_customers > 0:
        average_age = round(filtered_data["Age"].mean(), 1)
        average_price = round(filtered_data["Price"].mean(), 2)
    else:
        average_age = 0
        average_price = 0

    cities = sorted(df["City"].unique())
    products = sorted(df["Product"].unique())

    return render_template(
        "index.html",
        total_customers=total_customers,
        average_age=average_age,
        average_price=average_price,
        cities=cities,
        products=products,
        selected_city=selected_city,
        selected_product=selected_product
    )


# =========================
# UPLOAD CSV
# =========================
@app.route("/upload", methods=["GET", "POST"])
def upload():

    if request.method == "POST":

        file = request.files.get("file")

        if file and file.filename != "":

            file_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                file.filename
            )

            file.save(file_path)

            uploaded_data = pd.read_csv(file_path)

            total_rows = len(uploaded_data)
            total_columns = len(uploaded_data.columns)

            table = uploaded_data.head(10).to_html(
                classes="table table-bordered table-striped",
                index=False
            )

            return render_template(
                "upload.html",
                total_rows=total_rows,
                total_columns=total_columns,
                table=table
            )

    return render_template("upload.html")


# =========================
# DOWNLOAD EXCEL
# =========================
@app.route("/download")
def download():

    excel_file = "dataset/Customer_Analytics.xlsx"

    df.to_excel(excel_file, index=False)

    return send_file(
        excel_file,
        as_attachment=True
    )


# =========================
# DOWNLOAD PDF REPORT
# =========================
@app.route("/pdf")
def pdf():

    pdf_report = canvas.Canvas("Customer_Analytics_Report.pdf")

    pdf_report.drawString(
        100,
        750,
        "E-Commerce Customer Analytics Report"
    )

    pdf_report.drawString(
        100,
        720,
        f"Total Customers: {len(df)}"
    )

    pdf_report.drawString(
        100,
        690,
        f"Average Age: {round(df['Age'].mean(),1)}"
    )

    pdf_report.drawString(
        100,
        660,
        f"Average Price: {round(df['Price'].mean(),2)}"
    )

    pdf_report.save()

    return send_file(
        "Customer_Analytics_Report.pdf",
        as_attachment=True
    )


# =========================
# RUN APPLICATION
# =========================
if __name__ == "__main__":
    app.run(debug=True)