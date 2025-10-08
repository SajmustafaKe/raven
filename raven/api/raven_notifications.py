import frappe
from frappe import _
from frappe.utils import now_datetime


@frappe.whitelist()
def create_notification(recipient, title, message, document_type=None, document_name=None, channel_id=None):
	"""Create a notification for a user"""
	try:
		notification = frappe.get_doc({
			"doctype": "Raven Notification",
			"recipient": recipient,
			"title": title,
			"message": message,
			"document_type": document_type,
			"document_name": document_name,
			"channel_id": channel_id,
			"read": 0,
			"creation": now_datetime()
		})
		notification.insert()

		# Send real-time notification if user is online
		frappe.publish_realtime(
			event="raven_notification",
			message={
				"recipient": recipient,
				"title": title,
				"message": message,
				"document_type": document_type,
				"document_name": document_name
			},
			user=recipient
		)

		return {"success": True}

	except Exception as e:
		frappe.log_error("Error creating notification: {}".format(str(e)))
		return {"success": False, "error": str(e)}


@frappe.whitelist()
def get_user_notifications(limit=20):
	"""Get notifications for current user"""
	try:
		notifications = frappe.get_all(
			"Raven Notification",
			filters={
				"recipient": frappe.session.user,
				"read": 0
			},
			fields=["name", "title", "message", "document_type", "document_name", "channel_id", "creation"],
			order_by="creation desc",
			limit=limit
		)

		return notifications

	except Exception as e:
		frappe.log_error("Error getting notifications: {}".format(str(e)))
		return []


@frappe.whitelist(methods=["POST"])
def mark_notification_read(notification_name):
	"""Mark a notification as read"""
	try:
		notification = frappe.get_doc("Raven Notification", notification_name)

		# Check if user owns this notification
		if notification.recipient != frappe.session.user:
			frappe.throw(_("Not permitted"))

		notification.read = 1
		notification.save()

		return {"success": True}

	except Exception as e:
		frappe.log_error("Error marking notification read: {}".format(str(e)))
		frappe.throw(_("Failed to mark notification as read"))


def notify_task_assigned(task_name, assigned_user):
	"""Send notification when task is assigned"""
	try:
		task = frappe.get_doc("Raven Task", task_name)
		project = frappe.get_doc("Raven Project", task.project) if task.project else None

		title = "Task Assigned"
		message = "You have been assigned to task: {}".format(task.task_title)
		if project:
			message += " in project: {}".format(project.project_title)

		create_notification(
			recipient=assigned_user,
			title=title,
			message=message,
			document_type="Raven Task",
			document_name=task_name
		)

	except Exception as e:
		frappe.log_error("Error sending task assignment notification: {}".format(str(e)))


def notify_task_status_changed(task_name, old_status, new_status, changed_by):
	"""Send notification when task status changes"""
	try:
		task = frappe.get_doc("Raven Task", task_name)
		project = frappe.get_doc("Raven Project", task.project) if task.project else None

		# Don't notify if user changed their own task
		if changed_by == task.assigned_to:
			return

		if task.assigned_to:
			title = "Task Status Updated"
			message = "Task '{}' status changed from {} to {}".format(
				task.task_title, old_status, new_status
			)
			if project:
				message += " in project: {}".format(project.project_title)

			create_notification(
				recipient=task.assigned_to,
				title=title,
				message=message,
				document_type="Raven Task",
				document_name=task_name
			)

	except Exception as e:
		frappe.log_error("Error sending task status notification: {}".format(str(e)))


def notify_project_status_changed(project_name, old_status, new_status, changed_by):
	"""Send notification when project status changes"""
	try:
		project = frappe.get_doc("Raven Project", project_name)

		# Notify project manager
		if project.project_manager and project.project_manager != changed_by:
			title = "Project Status Updated"
			message = "Project '{}' status changed from {} to {}".format(
				project.project_title, old_status, new_status
			)

			create_notification(
				recipient=project.project_manager,
				title=title,
				message=message,
				document_type="Raven Project",
				document_name=project_name
			)

		# Notify team members
		team_members = frappe.get_all(
			"Raven Project Member",
			filters={"parent": project_name, "parenttype": "Raven Project"},
			fields=["user"]
		)

		for member in team_members:
			if member.user != changed_by:
				create_notification(
					recipient=member.user,
					title=title,
					message=message,
					document_type="Raven Project",
					document_name=project_name
				)

	except Exception as e:
		frappe.log_error("Error sending project status notification: {}".format(str(e)))


def notify_task_overdue(task_name):
	"""Send notification for overdue tasks"""
	try:
		task = frappe.get_doc("Raven Task", task_name)
		project = frappe.get_doc("Raven Project", task.project) if task.project else None

		if task.assigned_to:
			title = "Task Overdue"
			message = "Task '{}' is overdue. Due date was {}".format(
				task.task_title, task.due_date
			)
			if project:
				message += " in project: {}".format(project.project_title)

			create_notification(
				recipient=task.assigned_to,
				title=title,
				message=message,
				document_type="Raven Task",
				document_name=task_name
			)

	except Exception as e:
		frappe.log_error("Error sending overdue task notification: {}".format(str(e)))


def notify_project_overdue(project_name):
	"""Send notification for overdue projects"""
	try:
		project = frappe.get_doc("Raven Project", project_name)

		# Notify project manager
		if project.project_manager:
			title = "Project Overdue"
			message = "Project '{}' is overdue. End date was {}".format(
				project.project_title, project.end_date
			)

			create_notification(
				recipient=project.project_manager,
				title=title,
				message=message,
				document_type="Raven Project",
				document_name=project_name
			)

		# Notify team members
		team_members = frappe.get_all(
			"Raven Project Member",
			filters={"parent": project_name, "parenttype": "Raven Project"},
			fields=["user"]
		)

		for member in team_members:
			create_notification(
				recipient=member.user,
				title=title,
				message=message,
				document_type="Raven Project",
				document_name=project_name
			)

	except Exception as e:
		frappe.log_error("Error sending overdue project notification: {}".format(str(e)))