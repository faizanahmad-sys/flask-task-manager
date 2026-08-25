from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.models import Task

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return redirect(url_for("main.dashboard"))


@main_bp.route("/dashboard")
@login_required
def dashboard():
    status_filter = request.args.get("status", "all")
    priority_filter = request.args.get("priority", "all")

    query = Task.query.filter_by(user_id=current_user.id)

    if status_filter != "all":
        query = query.filter_by(status=status_filter)
    if priority_filter != "all":
        query = query.filter_by(priority=priority_filter)

    tasks = query.order_by(Task.due_date.asc().nullslast()).all()

    return render_template(
        "dashboard.html",
        tasks=tasks,
        status_filter=status_filter,
        priority_filter=priority_filter,
    )


@main_bp.route("/task/new", methods=["GET", "POST"])
@login_required
def new_task():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        priority = request.form.get("priority", "medium")
        due_date_str = request.form.get("due_date", "")

        if not title:
            flash("Title is required.", "danger")
            return redirect(url_for("main.new_task"))

        due_date = None
        if due_date_str:
            due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()

        task = Task(
            title=title,
            description=description,
            priority=priority,
            due_date=due_date,
            user_id=current_user.id,
        )
        db.session.add(task)
        db.session.commit()

        flash("Task created successfully!", "success")
        return redirect(url_for("main.dashboard"))

    return render_template("task_form.html", task=None)


@main_bp.route("/task/<int:task_id>/edit", methods=["GET", "POST"])
@login_required
def edit_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()

    if request.method == "POST":
        task.title = request.form.get("title", "").strip()
        task.description = request.form.get("description", "").strip()
        task.status = request.form.get("status", task.status)
        task.priority = request.form.get("priority", task.priority)

        due_date_str = request.form.get("due_date", "")
        task.due_date = (
            datetime.strptime(due_date_str, "%Y-%m-%d").date() if due_date_str else None
        )

        db.session.commit()
        flash("Task updated!", "success")
        return redirect(url_for("main.dashboard"))

    return render_template("task_form.html", task=task)


@main_bp.route("/task/<int:task_id>/delete", methods=["POST"])
@login_required
def delete_task(task_id):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    db.session.delete(task)
    db.session.commit()
    flash("Task deleted.", "info")
    return redirect(url_for("main.dashboard"))


@main_bp.route("/task/<int:task_id>/status/<string:new_status>", methods=["POST"])
@login_required
def update_status(task_id, new_status):
    task = Task.query.filter_by(id=task_id, user_id=current_user.id).first_or_404()
    if new_status in ["pending", "in_progress", "done"]:
        task.status = new_status
        db.session.commit()
    return redirect(url_for("main.dashboard"))