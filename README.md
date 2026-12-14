# Blogging Website

A full-stack blogging platform built using **React.js** and **Django REST Framework**. The application allows users to create and manage blog posts, interact with other bloggers, follow users, receive notifications, and manage content through administrator and staff accounts.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Technologies Used](#technologies-used)
- [Main Features](#main-features)
- [User Roles](#user-roles)
- [Project Structure](#project-structure)
- [System Requirements](#system-requirements)
- [Installation and Setup](#installation-and-setup)
- [Running the Application](#running-the-application)
- [Creating Admin and Staff Accounts](#creating-admin-and-staff-accounts)
- [Testing](#testing)
- [Production Build](#production-build)
- [Security](#security)
- [Troubleshooting](#troubleshooting)

---

## Project Overview

The Blogging Website is a full-stack web application designed to provide a platform for users to publish, read, and interact with blog content.

It uses React.js for the frontend and Django REST Framework for backend API development. SQLite is used as the database.

The application supports three main access levels:

1. Normal User
2. Staff User
3. Administrator

The system provides authentication, authorization, blog management, social interactions, notifications, search, and administrative functionality.

---

## Technologies Used

### Frontend

| Technology | Purpose |
|---|---|
| React.js | Building the user interface |
| JavaScript | Frontend functionality |
| HTML5 | Web page structure |
| CSS3 | Styling and layouts |
| React Router DOM | Client-side navigation |
| Axios / HTTP API integration | Communicating with backend APIs |
| JWT | Authentication token handling |
| npm | Package management |

### Backend

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| Django | Backend web framework |
| Django REST Framework | REST API development |
| Django REST Framework Simple JWT | JWT authentication |
| SQLite | Database management |
| Pillow | Image processing and uploads |
| Django CORS Headers | Cross-origin request handling |

### Development Tools

- Visual Studio Code
- Git
- GitHub
- Command Prompt / PowerShell
- Python virtual environment
- Node.js and npm

---

## Main Features

### 1. User Authentication

- User registration
- User login and logout
- JWT-based authentication
- Access-token and refresh-token handling
- Protected pages
- User-specific profile information
- Password reset functionality

### 2. Blog Management

- Create new blog posts
- View published blog posts
- Edit existing posts
- Delete posts
- View individual post details
- Upload images with posts
- Display author information
- Manage personal blog content

### 3. Social Interaction

- Like blog posts
- Unlike blog posts
- Comment on blog posts
- Follow other users
- View user profiles
- Interact with other bloggers

### 4. Search and Filtering

- Search blog posts
- Filter posts by category
- Browse posts using pagination
- View available blog content

### 5. Notifications

- Receive notifications for relevant activities
- View notifications
- Track interactions through the notification system

### 6. User Profile Management

- View user profiles
- Display user information
- View user posts
- Follow and unfollow users

### 7. Admin Dashboard

- Access administrative functionality
- Manage users
- Manage blog content
- View administrative information
- Manage staff accounts and permissions

### 8. Staff Management

- Staff-level access
- Content moderation based on assigned permissions
- Access authorized management functionality

### 9. Django Administration

- Django admin panel
- Manage registered users
- Manage database records
- Manage staff permissions
- Manage application data

---

## User Roles

The application supports three main user access levels.

| Role | Description |
|---|---|
| Normal User | Creates and manages personal blog posts and interacts with other users. |
| Staff User | Performs authorized moderation and management activities. |
| Admin | Has superuser privileges and can manage the application. |

### Normal User

- Register and log in.
- Create blog posts.
- Edit and delete their own posts.
- Like and comment on posts.
- Follow other users.
- View notifications.
- Manage their profile.

### Staff User

- Log in with an authorized staff account.
- Access staff-level functionality.
- Moderate content according to assigned permissions.
- Manage authorized application resources.

### Administrator

- Access the Django admin panel.
- Manage users and posts.
- Create and manage staff accounts.
- Manage permissions.
- Access superuser functionality.

---

## Project Structure

The project is organized into frontend and backend directories.

```text
bloggingWebsite/
│
├── backend/
│   ├── manage.py
│   ├── requirements.txt
│   ├── db.sqlite3
│   ├── media/
│   ├── blog/
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── serializers.py
│   │   ├── urls.py
│   │   ├── admin.py
│   │   └── ...
│   │
│   └── ...
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── ...
│   │
│   ├── package.json
│   └── ...
│
├── .gitignore
└── README.md
```

*Note: This is a representative structure. Actual files and folders may differ slightly.*

---

## System Requirements

Install the following before running the application:

| Software | Requirement |
|---|---|
| Python | 3.10 or later recommended |
| Node.js | LTS version |
| npm | Installed with Node.js |
| Git | Latest stable version |
| Web Browser | Chrome, Edge, Firefox, etc. |
| Code Editor | Visual Studio Code recommended |

---

## Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/BloggingWebsite.git
```

Navigate to the project:

```bash
cd BloggingWebsite
```

### Step 2: Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate the environment on Windows:

```cmd
..\.venv\Scripts\activate
```

If your virtual environment is located inside the backend directory instead, use:

```cmd
.venv\Scripts\activate
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

### Step 3: Database Setup

Run database migrations:

```bash
python manage.py makemigrations
python manage.py migrate
```

Create an administrator account:

```bash
python manage.py createsuperuser
```

Enter the requested username, email address, and password.

### Step 4: Frontend Setup

Open a new terminal.

Navigate to the frontend directory:

```bash
cd frontend
```

Install the frontend dependencies:

```bash
npm install
```

---

## Running the Application

The frontend and backend must run simultaneously in separate terminals.

### Terminal 1: Start Django Backend

Navigate to the backend folder:

```cmd
cd backend
```

Activate the virtual environment if it is not already activated:

```cmd
.venv\Scripts\activate
```

Start the Django development server:

```bash
python manage.py runserver
```

Backend URL:

http://127.0.0.1:8000/

Django Admin URL:

http://127.0.0.1:8000/admin/

### Terminal 2: Start React Frontend

Navigate to the frontend directory:

```cmd
cd frontend
```

Start the React application:

```bash
npm start
```

Frontend URL:

http://localhost:3000/

### Application Access

| Component | URL |
|---|---|
| React Frontend | http://localhost:3000/ |
| Django Backend | http://127.0.0.1:8000/ |
| Django Admin | http://127.0.0.1:8000/admin/ |

Keep both terminals running while using the application.

---

## Creating Admin and Staff Accounts

### Create an Admin Account

Run:

```bash
python manage.py createsuperuser
```

Enter the requested account details.

The admin account has Django superuser privileges.

### Create a Staff Account

Open Django shell:

```bash
python manage.py shell
```

Execute:

```python
from django.contrib.auth import get_user_model

User = get_user_model()

User.objects.create_user(
    username="staff",
    email="staff@example.com",
    password="ChangeThisPassword123!",
    is_staff=True
)
```

Exit the shell:

```python
exit()
```

The staff account can access Django admin functionality according to its assigned permissions.

**Important:** Replace the example credentials with your own secure credentials. Do not publish real passwords.

---

## Testing

### Backend

Run Django system checks:

```bash
python manage.py check
```

Run backend tests:

```bash
python manage.py test
```

### Frontend

Navigate to the frontend directory:

```bash
npm test -- --watchAll=false --passWithNoTests
```

Build the frontend:

```bash
npm run build
```

---

## Production Build

To create an optimized React production build:

```bash
cd frontend
npm run build
```

The production files are generated inside:

```text
frontend/build/
```

The Django development server (`runserver`) is intended for local development, not production hosting.

For production, configure a production-grade Django server, static and media file hosting, environment variables, HTTPS, and an appropriate database.

---

## Security

The project includes authentication and access-control features.

Security recommendations:

- Never publish secret keys or passwords.
- Keep `.env` files out of GitHub.
- Do not commit virtual environments or `node_modules`.
- Use secure passwords for administrator accounts.
- Keep dependencies updated.
- Use HTTPS in production.
- Configure Django's `DEBUG=False` in production.
- Configure allowed hosts and CORS appropriately.
- Back up important database and media files.

---

## Troubleshooting

### Problem: Python is not recognized

Install Python and ensure it is added to the Windows PATH.

Check:

```bash
python --version
```

### Problem: npm is not recognized

Install Node.js and restart your terminal.

Check:

```bash
node --version
npm --version
```

### Problem: ModuleNotFoundError

Activate your virtual environment and install backend requirements:

```bash
pip install -r requirements.txt
```

### Problem: React dependencies missing

Navigate to the frontend directory and run:

```bash
npm install
```

### Problem: Database migration errors

Run:

```bash
python manage.py check
python manage.py makemigrations
python manage.py migrate
```

If errors continue, check the Django model and admin configurations.

### Problem: Frontend cannot connect to backend

- Make sure Django is running.
- Check the backend API base URL in the frontend configuration.
- Verify CORS settings.
- Check the browser console for errors.

---

## Future Enhancements

Possible future improvements include:

- Rich text blog editor
- Email verification
- Advanced analytics dashboard
- Real-time notifications
- Social sharing
- Cloud-based image storage
- Deployment with a production database
- Automated backend and frontend tests

---

## Contribution

Contributions and suggestions are welcome.

1. Fork the repository.
2. Create a new feature branch.
3. Make your changes.
4. Commit your changes.
5. Push the branch.
6. Open a Pull Request.

---

## License

This project is available for educational and development purposes. Add a license file if you intend to distribute it under a specific open-source license.

---

## Author

**Blogging Website Project**

Built using React.js, Django REST Framework, Python, and SQLite.

---

## Acknowledgements

Thanks to the open-source communities behind React, Django, Django REST Framework, Python, and SQLite for providing the technologies used in this project.
