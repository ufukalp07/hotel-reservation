# Grand Horizon Hotel — Reservation System

A full-stack hotel room reservation and management web application built with **Flask**, **SQLite**, **Bootstrap 5**, and **Gunicorn**.

## Live Demo
- **Deployed URL:** https://hotel-reservation-jd4l.onrender.com
- **Repository:** https://github.com/ufukalp07/hotel-reservation

## Key Features
- **Room Browsing & Filtering:** Filter rooms by guest capacity and maximum nightly price.
- **Online Reservations:** Book available rooms with automatic date-conflict checking.
- **Reservation Management:** View and manage existing bookings (`Reservations` page).
- **Admin Panel:** Overview and management interface for hotel staff.
- **CI/CD Pipeline:** Automated Python CI build and check workflow via GitHub Actions.
- **Containerized Deployment:** Configured with `Dockerfile` and deployed on Render.com.

## Tech Stack
- **Backend:** Python, Flask, Gunicorn
- **Database:** SQLite (`instance/hotel.db`)
- **Frontend:** HTML, CSS, Bootstrap 5
- **DevOps & Project Management:** GitHub Actions (CI), Docker, Render.com, GitHub Projects (Kanban)

## Run Locally
```bash
git clone [https://github.com/ufukalp07/hotel-reservation.git](https://github.com/ufukalp07/hotel-reservation.git)
cd hotel-reservation
pip install -r requirements.txt
python app.py
