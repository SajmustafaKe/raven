# Copyright (c) 2025, Frappe Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from .raven_channel import get_channels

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
				"start_date", "end_date", "project_manager", "channel"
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
		try:
			tasks = get_my_tasks()
		except Exception:
			tasks = []

		# Get overdue tasks
		try:
			overdue_tasks = frappe.get_all(
				"Raven Task",
				filters={
					"assigned_to": user,
					"due_date": ["<", frappe.utils.today()],
					"status": ["!=", "Completed"]
				},
				fields=["name", "task_title", "due_date", "priority", "project"]
			)
		except Exception:
			overdue_tasks = []

		# Get outstanding projects (projects with overdue tasks or behind schedule)
		try:
			outstanding_projects = []
			for project in projects:
				if project.status == "Completed":
					continue
					
				# Check for overdue tasks in this project
				project_overdue_tasks = frappe.get_all(
					"Raven Task",
					filters={
						"project": project.name,
						"due_date": ["<", frappe.utils.today()],
						"status": ["!=", "Completed"]
					},
					fields=["name"]
				)
				
				# Check if project is behind schedule (end date passed and not completed)
				is_behind_schedule = (
					project.end_date and 
					project.end_date < frappe.utils.today() and 
					project.status != "Completed"
				)
				
				if project_overdue_tasks or is_behind_schedule:
					outstanding_projects.append({
						"name": project.name,
						"project_title": project.project_title,
						"status": project.status,
						"progress_percentage": project.progress_percentage,
						"end_date": project.end_date,
						"overdue_tasks_count": len(project_overdue_tasks),
						"is_behind_schedule": is_behind_schedule
					})
		except Exception:
			outstanding_projects = []

		return {
			"projects": projects,
			"my_tasks": tasks,
			"overdue_tasks": overdue_tasks,
			"outstanding_projects": outstanding_projects,
			"total_projects": len(projects),
			"total_tasks": len(tasks),
			"overdue_count": len(overdue_tasks),
			"outstanding_projects_count": len(outstanding_projects)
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
def get_project_messages(project_name, limit=50):
	"""Get messages from the project's channel"""
	try:
		# Get the project's channel
		project = frappe.get_doc("Raven Project", project_name)
		if not project.channel:
			return []
			
		# Get messages from the channel
		messages = frappe.get_all(
			"Raven Message",
			filters={"channel_id": project.channel},
			fields=[
				"name", "text", "creation", "owner", "message_type",
				"is_reply", "linked_message", "is_edited", "file"
			],
			order_by="creation desc",
			limit=limit
		)
		
		# Get user details for message owners
		user_names = list(set([msg.owner for msg in messages]))
		if user_names:
			users = frappe.get_all(
				"User",
				filters={"name": ["in", user_names]},
				fields=["name", "full_name", "user_image"]
			)
			user_map = {user.name: user for user in users}
		else:
			user_map = {}
		
		# Add user details to messages
		for message in messages:
			user = user_map.get(message.owner, {})
			message.user_full_name = user.get("full_name", message.owner)
			message.user_image = user.get("user_image")
		
		return messages
	except Exception as e:
		frappe.log_error(f"Error in get_project_messages: {str(e)}")
		return []

@frappe.whitelist()
def create_project(project_title=None, description=None, department=None, channel=None, 
                  project_manager=None, team_members=None, start_date=None, end_date=None, 
                  priority="Medium", status="Planning"):
	"""Create a new project with team members"""
	if not project_title:
		frappe.throw(_("Project title is required"))

	# Create the project document
	project_data = {
		"doctype": "Raven Project",
		"project_title": project_title,
		"description": description,
		"department": department,
		"channel": channel,
		"project_manager": project_manager or frappe.session.user,  # Default to current user
		"start_date": start_date,
		"end_date": end_date,
		"priority": priority,
		"status": status
	}

	# Add team members if provided
	if team_members:
		project_data["team_members"] = []
		for member in team_members:
			if isinstance(member, dict) and member.get("user"):
				project_data["team_members"].append({
					"user": member["user"],
					"role": member.get("role", "Contributor"),
					"allocation_percentage": member.get("allocation_percentage", 100)
				})

	try:
		project = frappe.get_doc(project_data)
		project.insert()
		
		return {
			"name": project.name, 
			"success": True,
			"message": _("Project created successfully")
		}
	except Exception as e:
		frappe.log_error(f"Error creating project: {str(e)}")
		frappe.throw(f"Failed to create project: {str(e)}")