import frappe
from frappe import _
from raven.api.raven_notifications import notify_task_assigned, notify_task_status_changed


@frappe.whitelist(methods=["POST"])
def update_task_with_comment(task_name, status=None, comment=None, attachments=None):
	"""Update task status and add comment with attachments"""
	try:
		# Check if task exists first
		if not frappe.db.exists("Raven Task", task_name):
			frappe.throw(_("Task not found"))

		# Check permissions
		if not frappe.has_permission("Raven Task", "write", task_name):
			frappe.throw(_("Not permitted"))

		task = frappe.get_doc("Raven Task", task_name)

		# Update status if provided
		if status:
			old_status = task.status
			task.status = status
			task.save()

			# Send notification for status change
			if old_status != status:
				notify_task_status_changed(task_name, old_status, status, frappe.session.user)

		# Add comment if provided
		if comment and comment.strip():
			comment_data = {
				"doctype": "Raven Task Comment",
				"task": task_name,
				"comment": comment.strip(),
				"comment_by": frappe.session.user,
				"comment_date": frappe.utils.now_datetime()
			}

			# Handle attachments if provided
			if attachments and len(attachments) > 0:
				comment_data["attachments"] = attachments

			comment_doc = frappe.get_doc(comment_data)
			comment_doc.insert()

		# Reload task to get updated data
		task = frappe.get_doc("Raven Task", task_name)

		return {"success": True, "task": task.as_dict()}

	except Exception as e:
		frappe.log_error(f"Error updating task {task_name}: {str(e)}")
		frappe.throw(_("Failed to update task: {0}").format(str(e)))