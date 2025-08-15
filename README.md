# Task Manager API (Django + DRF + JWT)

## Features
- CRUD for tasks
- JWT auth (register, login, refresh)
- Ownership checks; admin role override
- Pagination (page size 10)
- Filtering by `completed`
- Swagger + ReDoc docs
- Unit tests

## Quick start
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt 
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
python manage.py test
