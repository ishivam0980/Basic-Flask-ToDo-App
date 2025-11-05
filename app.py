from flask import Flask, render_template, request, redirect, url_for
from flask_pymongo import PyMongo
from bson.objectid import ObjectId
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Configure MongoDB
app.config["MONGO_URI"] = os.getenv("MONGO_URI")
mongo = PyMongo(app)

# Reference to the 'tasks' collection in the database
tasks_collection = mongo.db.tasks

@app.route('/')
def index():
    """
    Renders the main page, displaying all tasks.
    """
    # Fetch all tasks, sorted by creation date
    tasks = list(tasks_collection.find().sort("createdAt", -1))
    return render_template('index.html', tasks=tasks)


@app.route('/add', methods=['POST'])
def add_task():
    """
    Handles the creation of a new task from the form submission.
    """
    title = request.form.get('title')
    if title:
        now = datetime.utcnow()
        tasks_collection.insert_one({
            'title': title,
            'completed': False,
            'createdAt': now,
            'updatedAt': now
        })
    return redirect(url_for('index'))

@app.route('/toggle/<task_id>')
def toggle_task(task_id):
    """
    Toggles the 'completed' status of a task.
    """
    task = tasks_collection.find_one({'_id': ObjectId(task_id)})
    if task:
        new_status = not task.get('completed', False)
        tasks_collection.update_one(
            {'_id': ObjectId(task_id)},
            {'$set': {
                'completed': new_status,
                'updatedAt': datetime.utcnow()
            }}
        )
    return redirect(url_for('index'))

@app.route('/delete/<task_id>')
def delete_task(task_id):
    """
    Deletes a task from the database.
    """
    tasks_collection.delete_one({'_id': ObjectId(task_id)})
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)