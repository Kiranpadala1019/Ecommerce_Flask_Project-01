# 🛒 Ecommerce Flask Project

A simple and user-friendly **Ecommerce Web Application** built using **Python Flask**.
The application allows users to browse products, register/login, manage their profile, and place orders. An admin section is included for managing products, users, categories, and orders.

## 🚀 Features

### 👤 User Features

* User registration
* User login and logout
* User profile management
* Browse products
* View products by category
* Product details
* Add products to cart
* Place orders
* View orders

### 🔐 Admin Features

* Admin login
* Admin dashboard
* Add products
* Edit products
* Delete/manage products
* Manage categories
* Manage users
* View and manage orders
* View user details

## 🛠️ Technologies Used

* **Python**
* **Flask**
* **MySQL**
* **HTML5**
* **CSS3**
* **Bootstrap**
* **Jinja2**
* **Git & GitHub**

## 📁 Project Structure

```text
Ecommerce_Flask_Project/
│
├── app.py
├── setup.py
├── requirements.txt
│
├── database/
│   ├── connection.py
│   ├── tables.py
│   ├── userUtility.py
│   └── utility.py
│
├── static/
│   ├── css/
│   ├── sample/
│   ├── uploads/
│   │   ├── products/
│   │   └── profile/
│
├── templates/
│   ├── admin/
│   ├── auth/
│   ├── user/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   └── products.html
│
└── README.md
```

## ⚙️ Installation

### 1. Clone the repository

```bash
git clone https://github.com/Kiranpadala1019/Ecommerce_Flask_Project-01.git
```

### 2. Open the project

```bash
cd Ecommerce_Flask_Project-01
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

**Windows:**

```powershell
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

## 🗄️ Database Setup

This project uses **MySQL**.

1. Install MySQL.
2. Create the required database.
3. Configure your database connection in the project's database configuration.
4. Make sure the MySQL server is running.

Do not upload passwords or other sensitive database credentials to GitHub.

## ▶️ Run the Application

After installing the dependencies and configuring the database, run:

```bash
python app.py
```

Then open:

```text
http://127.0.0.1:5006/
```

## 🔑 Main Pages

| Page        | Description                        |
| ----------- | ---------------------------------- |
| `/`         | Home page                          |
| `/login`    | User login                         |
| `/register` | User registration                  |
| `/products` | Product listing                    |
| Admin pages | Product, user and order management |

## 📦 Requirements

The required Python packages are listed in:

```text
requirements.txt
```

Install them using:

```bash
pip install -r requirements.txt
```

## 🔒 Security

For production deployment:

* Keep database passwords in environment variables.
* Do not commit `.env` files.
* Use strong passwords.
* Use secure session configuration.
* Enable HTTPS.

## 🔮 Future Improvements

* Online payment integration
* Product search and filtering
* Shopping cart improvements
* Order tracking
* Product reviews and ratings
* Email notifications
* REST API
* Deployment to a cloud platform

## 👨‍💻 Author

**Kiran Padala**

GitHub:
https://github.com/Kiranpadala1019

## 📄 License

This project is created for educational and development purposes.
