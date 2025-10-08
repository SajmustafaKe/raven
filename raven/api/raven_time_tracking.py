import frappe
from frappe import _


@frappe.whitelist(methods=["POST"])
def log_task_time(task_name, hours, description=None, date=None):
	"""Log time spent on a task"""
	try:
		# Check if task exists
		if not frappe.db.exists("Raven Task", task_name):
			frappe.throw(_("Task not found"))

		# Check permissions
		if not frappe.has_permission("Raven Task", "write", task_name):
			frappe.throw(_("Not permitted"))

		task = frappe.get_doc("Raven Task", task_name)

		# Create time log entry
		time_log = frappe.get_doc({
			"doctype": "Raven Task Time Log",
			"task": task_name,
			"user": frappe.session.user,
			"hours": float(hours),
			"description": description or "",
			"date": date or frappe.utils.today(),
			"logged_date": frappe.utils.now_datetime()
		})
		time_log.insert()

		# Update actual hours on task
		current_actual = task.actual_hours or 0
		task.actual_hours = current_actual + float(hours)
		task.save()

		return {"success": True, "time_log": time_log.as_dict(), "task": task.as_dict()}

	except Exception as e:
		frappe.log_error("Error logging time for task {}: {}".format(task_name, str(e)))
		frappe.throw(_("Failed to log time: {0}").format(str(e)))


@frappe.whitelist()
def get_task_time_logs(task_name):
	"""Get time logs for a task"""
	try:
		time_logs = frappe.get_all(
			"Raven Task Time Log",
			filters={"task": task_name},
			fields=["name", "user", "hours", "description", "date", "logged_date"],
			order_by="date desc, logged_date desc"
		)

		# Add user details
		user_names = list(set([log.user for log in time_logs]))
		if user_names:
			users = frappe.get_all(
				"User",
				filters={"name": ["in", user_names]},
				fields=["name", "full_name", "user_image"]
			)
			user_map = {user.name: user for user in users}
		else:
			user_map = {}

		for log in time_logs:
			user = user_map.get(log.user, {})
			log.user_full_name = user.get("full_name", log.user)
			log.user_image = user.get("user_image")

		return time_logs

	except Exception as e:
		frappe.log_error("Error getting time logs for task {}: {}".format(task_name, str(e)))
		return []


@frappe.whitelist()
def get_user_time_summary(user=None, start_date=None, end_date=None):
	"""Get time summary for a user within date range"""
	try:
		filters = {}
		if user:
			filters["user"] = user
		else:
			filters["user"] = frappe.session.user

		if start_date:
			filters["date"] = [">=", start_date]
		if end_date:
			if "date" in filters:
				filters["date"].append("<=")
				filters["date"].append(end_date)
			else:
				filters["date"] = ["<=", end_date]

		time_logs = frappe.get_all(
			"Raven Task Time Log",
			filters=filters,
			fields=["task", "hours", "date", "project"]
		)

		# Group by project and task
		summary = {}
		total_hours = 0

		for log in time_logs:
			total_hours += log.hours

			project_key = log.get("project", "No Project")
			if project_key not in summary:
				summary[project_key] = {"total_hours": 0, "tasks": {}}

			summary[project_key]["total_hours"] += log.hours

			task_key = log.task
			if task_key not in summary[project_key]["tasks"]:
				summary[project_key]["tasks"][task_key] = 0
			summary[project_key]["tasks"][task_key] += log.hours

		return {
			"total_hours": total_hours,
			"summary_by_project": summary,
			"time_logs": time_logs
		}

	except Exception as e:
		frappe.log_error("Error getting time summary: {}".format(str(e)))
		return {"total_hours": 0, "summary_by_project": {}, "time_logs": []}