# K-Means Customer Segmentation (Django)

Unsupervised customer segmentation web app using K-Means clustering on `mall_customers.csv` with a Django dashboard.

## Structure

```text
KMeans_Django/
├── kmeans_project/
│   ├── clustering/
│   │   ├── migrations/
│   │   │   └── __init__.py
│   │   ├── templates/
│   │   │   └── clustering/
│   │   │       └── dashboard.html
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── models.py
│   │   ├── tests.py
│   │   ├── urls.py
│   │   └── views.py
│   ├── kmeans_project/
│   │   ├── __init__.py
│   │   ├── asgi.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   ├── sample_data/
│   │   └── mall_customers.csv
│   ├── db.sqlite3
│   └── manage.py
├── venv/
└── README.md
```

## Run

```powershell
cd D:\Internship\KMeans_Django\kmeans_project
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/`.