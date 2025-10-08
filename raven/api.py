# Copyright (c) 2025, Frappe Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe import _

@frappe.whitelist()
def get_projects():
	"""Get all projects accessible to current user"""
	try:
		user = frappe.session.user

		# Get all projects first
		projects = frappe.get_all(
			"Raven Project",
			fields=[
				"name", "project_title", "status", "priority", "progress_percentage",
				"start_date", "end_date", "project_manager"
			],
			order_by="modified desc"
		)

		# Get team members for all projects
		project_names = [p.name for p in projects]
		if project_names:
			team_members = frappe.get_all(
				"Raven Project Member",
				filters={"parent": ["in", project_names], "parenttype": "Raven Project"},
				fields=["parent", "user"]
			)

			# Group team members by project
			project_team_members = {}
			for member in team_members:
				if member.parent not in project_team_members:
					project_team_members[member.parent] = []
				project_team_members[member.parent].append(member.user)
		else:
			project_team_members = {}

		# Filter projects based on permissions
		accessible_projects = []
		for project in projects:
			team_members_list = project_team_members.get(project.name, [])
			if (project.project_manager == user or
				frappe.session.user == "Administrator" or
				user in team_members_list):
				project["team_members"] = team_members_list  # Add team members to the project data
				accessible_projects.append(project)

		return accessible_projects
	except Exception as e:
		frappe.log_error(f"Error in get_projects: {str(e)}")
		return []

@frappe.whitelist()
def get_my_tasks():
	"""Get tasks assigned to current user"""
	try:
		user = frappe.session.user
		tasks = frappe.get_all(
			"Raven Task",
			filters={"assigned_to": user},
			fields=[
				"name", "task_title", "status", "priority", "due_date",
				"project", "estimated_hours", "actual_hours"
			],
			order_by="due_date asc, priority desc"
		)
		return tasks
	except Exception as e:
		frappe.log_error(f"Error in get_my_tasks: {str(e)}")
		return []

@frappe.whitelist()
def get_project_tasks(project_name):
	"""Get all tasks for a project"""
	tasks = frappe.get_all(
		"Raven Task",
		filters={"project": project_name},
		fields=[
			"name", "task_title", "status", "priority", "assigned_to",
			"due_date", "estimated_hours", "actual_hours", "parent_task"
		],
		order_by="due_date asc"
	)
	return tasks

@frappe.whitelist()
def get_dashboard_data():
	"""Get dashboard data for projects and tasks"""
	try:
		user = frappe.session.user

		# Get user's projects
		projects = get_projects()

		# Get user's tasks
		tasks = get_my_tasks()

		# Get overdue tasks
		overdue_tasks = frappe.get_all(
			"Raven Task",
			filters={
				"assigned_to": user,
				"due_date": ["<", frappe.utils.today()],
				"status": ["!=", "Completed"]
			},
			fields=["name", "task_title", "due_date", "priority", "project"]
		)

		return {
			"projects": projects,
			"my_tasks": tasks,
			"overdue_tasks": overdue_tasks,
			"total_projects": len(projects),
			"total_tasks": len(tasks),
			"overdue_count": len(overdue_tasks)
		}
	except Exception as e:
		frappe.log_error(f"Error in get_dashboard_data: {str(e)}")
		frappe.throw(f"Error loading dashboard data: {str(e)}")

@frappe.whitelist()
def update_task_status(task_name, status):
	"""Update task status"""
	if not frappe.has_permission("Raven Task", "write", task_name):
		frappe.throw(_("Not permitted"))

	task = frappe.get_doc("Raven Task", task_name)
	task.status = status
	task.save()
	return {"success": True}

@frappe.whitelist()
def create_task(project=None, title=None, description=None, assigned_to=None, priority="Medium", due_date=None):
	"""Create a new task"""
	if not title:
		frappe.throw(_("Task title is required"))

	task = frappe.get_doc({
		"doctype": "Raven Task",
		"task_title": title,
		"description": description,
		"project": project,
		"assigned_to": assigned_to,
		"priority": priority,
		"due_date": due_date,
		"status": "Open"
	})

	task.insert()
	return {"name": task.name, "success": True}

@frappe.whitelist()
def get_task_details(task_name):
	"""Get detailed task information"""
	task = frappe.get_doc("Raven Task", task_name)
	return {
		"name": task.name,
		"task_title": task.task_title,
		"status": task.status,
		"priority": task.priority,
		"assigned_to": task.assigned_to,
		"due_date": task.due_date,
		"project": task.project,
		"estimated_hours": task.estimated_hours,
		"actual_hours": task.actual_hours,
		"description": task.description
	}