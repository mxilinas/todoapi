# Backend Development Project

## Quick start

Clone the repository

```bash
git clone https://github.com/mxilinas/todoapi
cd todoapi
```

Create a virtual environment and install dependencies

```bash
python3 -m venv venv
source venv/bin/activate      # On Linux/Mac
venv\Scripts\activate         # On Windows
pip install -r requirements.txt
```

Export your secret key (optional)

```bash
export SECRET_KEY="your-secret-key"
```

Run

```bash
python3 -m flask --app src/todoapi:create_app run
```

Run the tests

```bash
cd src
pytest
```

### Test the API

Register a new user

```bash
curl -X POST http://127.0.0.1:5000/api/auth/register \
     -H "Content-Type: application/json" \
     -d '{"username": "michael", "password": "mypass12345"}'
```

Login and save authentication token

```bash
curl -X POST http://127.0.0.1:5000/api/auth/login \
     -H "Content-Type: application/json" \
     -d '{"username": "michael", "password": "mypass12345"}'
```

Add a task

```bash
curl -X POST http://127.0.0.1:5000/api/tasks/me \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer <access_token>" \
     -d '{"title": "Buy milk"}'
```

Mark it as complete

```bash
curl -X PUT http://127.0.0.1:5000/api/tasks/me \
     -H "Content-Type: application/json" \
     -H "Authorization: Bearer <access_token>" \
     -d '{"task_id": 1}'
```

Get user info

```bash
curl -X GET http://127.0.0.1:5000/api/users/me \
     -H "Authorization: Bearer <access_token>"
```

Check the test cases for examples on how to 
- Delete todo items
- Delete users

## Problem Statement

1. Create a Flask application to create an API that has endpoints that use GET, POST, PUT, and DELETE.
2. Use and in-memory database/data-store as a python variable that is wiped when the server refreshes.
3. Use flask blueprints to segment the API.
4. Connect to a database using SQLAlchemy. Implement models and migrations.

### Bonus Tasks
- Authentication with JSON tokens.
- Implement error handlers for specific failure types in the web app.
- Deploy CI/CD with github actions.

---

## Todo

- [x] Initialize a flask app

- [x] Setup database

- [x] Define Database Models
    - [x] User
    - [x] Task

- [x] Define user API endpoints
    - [x] register (POST)
    - [x] delete (DELETE)

- [x] Define task API endpoints
    - [x] get tasks for user (GET)
    - [x] create (POST)
    - [x] complete (PUT)
    - [x] delete (DELETE)

- [x] Split into blueprints

- [x] Authentication

- [x] Database Migrations

- [] Error Handlers

- [] Deploy CI/CD

---

## My App

I need to come up with an app idea that utilizes all this functionality.

After some thinking, I decided on a simple to-do list app since I'm on a time crunch. I chose this idea because it is the simplest app that uses all the functionality specified in the problem statement.

### What is the client doing?

The client sends requests to the server:

- Register and log in
- Create, update, view, and delete tasks.

What temporary info is stored the on the server?

- active_tokens = {}
- request_count = 0

What information is stored in the database?

1. User
    - id
    - username
    - password_hash

2. Task
    - id
    - title
    - completed?
    - user_id
    - created_at

### Authentication

When the user logs in they receive a JSON token from the server. After that they need to provide that token to authenticate requests.

### Errors

- 400 Bad requests
- 200/201 Ok
- 401 Unauthorized
- 404 no tasks found

### API

1. GET
    - [x] get all user's tasks
2. POST
    - [x] create/register user
    - [x] create tasks
3. PUT
    - [x] complete task
4. DELETE
    - [x] delete task
    - [x] delete users

---

## Research

### Authentication
https://flask-jwt.readthedocs.io/en/latest/
Use Json tokens to authenticate users.

### CRUD and Endpoints

Q: What is an API endpoint?
A: A specific URL available to the user that provides some functionality. Requests or information from the user -> endpoint -> server
Defines a route where the requests are sent to.
HTTP protocol: GET, POST, PUT (modify resources), DELETE
A specific route for each operation (I can use one blueprint each)
The user sends requests and parameters
The server provides a response and status code.

### Blueprints

an app: Initialize an application object and load blueprints.

blueprints are just sub-modules for the app.

### SQL Alchemy

https://flask-identity.readthedocs.io/en/stable/quickstart.html#basic-sqlalchemy-application

#### Models

Defines a python object and database metadata about tables in the database.

#### Migrations

Allows you to change your database schema without losing data.

#### CD/CI

Deployment and implementation with Github actions.
