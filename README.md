Fashion Store E-commerce Website

A web-based fashion e-commerce application developed using Python, Django, HTML, CSS, JavaScript and MySQL.

Project Overview

Fashion Store is an online shopping website where customers can explore fashion products, view product details, add items to their cart and wishlist, and place orders.

The application provides a simple and user-friendly shopping experience with a responsive design.

Technologies Used

- Backend: Python, Django
- Frontend: HTML, CSS, JavaScript
- Database: MySQL
- Version Control: Git and GitHub

Features

- User registration and login
- Product browsing by category
- Product search
- Product details
- Shopping cart management
- Wishlist management
- Checkout and order placement
- Order history
- Customer profile
- Product reviews
- Stock and quantity management
- Django administration panel

Project Structure

fashion_store/
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   └── ...
│
├── store/
│   ├── migrations/
│   ├── templates/
│   ├── static/
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── admin.py
│
├── manage.py
└── .gitignore

Installation and Setup

1. Clone the repository

git clone https://github.com/deepika-nr/fashion-store-ecommerce.git

2. Open the project folder

cd fashion-store-ecommerce

3. Install dependencies

python -m pip install django pymysql pillow

4. Create the MySQL database

Open MySQL Workbench and execute:

CREATE DATABASE fashion_store;

Configure your MySQL database credentials in Django's "settings.py".

5. Apply migrations

python manage.py makemigrations
python manage.py migrate

6. Create an admin account

python manage.py createsuperuser

7. Run the development server

python manage.py runserver

Open the following URL in your browser:

http://127.0.0.1:8000/

Author

Deepika N R

Python Full Stack Developer

GitHub: https://github.com/deepika-nr

---

This project was developed as a practical learning project to build skills in Python full-stack web development.
