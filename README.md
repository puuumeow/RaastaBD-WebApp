# RaastaBD WebApp

RaastaBD is a road reporting and route planning web application designed for Bangladesh. The system allows users to report road problems, traffic jams, damaged roads, and unsafe areas. It also includes route planning, community reports, user profiles, admin moderation, and Bangla/English language support.

## Project Overview

RaastaBD helps people share real-time road condition information so others can travel more safely and efficiently. Users can submit reports with location details, view community reports, plan routes, and switch between Bangla and English language modes.

## Features

* User registration and login system
* Admin login and dashboard
* Road damage report submission
* Traffic jam report submission
* Community road reports
* Route planner
* Saved routes
* User profile management
* Report status tracking
* Admin report moderation
* Badge and leaderboard system
* Notification system
* Bangla and English language toggle
* Dark/light theme support
* Responsive web interface

## Technologies Used

### Frontend

* HTML
* CSS
* JavaScript
* Bootstrap
* Jinja Templates

### Backend

* Python
* Flask

### Database

* SQLite

### Other Tools

* OpenStreetMap
* Leaflet.js
* Font Awesome
* GitHub

## Project Structure

```text
RaastaBD/
│
├── app.py
├── requirements.txt
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── templates/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── reports.html
│   ├── route_planner.html
│   └── admin/
│
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/your-username/RaastaBD-WebApp.git
```

### 2. Open the project folder

```bash
cd RaastaBD-WebApp
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

For Windows:

```bash
venv\Scripts\activate
```

For Mac/Linux:

```bash
source venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

### 7. Open in browser

```text
http://127.0.0.1:5000
```

## Admin Login

```text
Email: admin@raastabd.com
Password: admin123
```

## User Guide

1. Register a new account.
2. Login using your email and password.
3. Submit road reports with location and details.
4. View community reports from other users.
5. Use the route planner to check routes.
6. Switch language between Bangla and English.
7. Admin can login to review and manage reports.

## Purpose of the Project

The main goal of RaastaBD is to create a community-based road safety and route planning platform for Bangladesh. It helps users identify road problems, avoid traffic issues, and make better travel decisions.

## Future Improvements

* Mobile app integration
* Real-time GPS tracking
* Live traffic data
* Advanced route suggestions
* Push notifications
* More detailed admin analytics
* Image-based road damage detection

## Author

Developed by Laiba Sumaiya Nazim

## License

This project is for academic and educational purposes.
