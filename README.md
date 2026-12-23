# Student Task Tracker

A simple web-based task management application built using Python Flask and SQLite, containerized using Docker.

## Features

- Create and manage tasks
- Set task priority: High, Medium, Low
- Add due dates to tasks
- Search tasks
- Filter tasks by status
- Mark tasks as complete or undo completion
- Delete tasks
- Persist task data using Docker volumes

## Technologies Used

- Python
- Flask
- SQLite
- Docker
- HTML and CSS

## Run Using Docker

### 1. Build the Docker image

```bash
docker build -t student-task-tracker:1.3 .
```

### 2. Create a Docker volume

```bash
docker volume create student-task-data
```

### 3. Run the container

```bash
docker run -d --name student-task-tracker-app -p 5000:5000 -v student-task-data:/app/data student-task-tracker:1.3
```

### 4. Open the application

Visit http://localhost:5000 in your browser.

## Data Persistence

The application stores its database in a Docker volume, allowing task data to persist when the container is stopped or removed, provided the volume is retained.

## Author

Muthu Anandh S
