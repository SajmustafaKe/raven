import frappe
from frappe import _
from raven.api.raven_notifications import notify_project_status_changed


@frappe.whitelist(methods=["POST"])
def update_project_status(project_name, status=None):
	"""Update project status"""
	try:
		# Check if project exists first
		if not frappe.db.exists("Raven Project", project_name):
			frappe.throw(_("Project not found"))

		# Check permissions
		if not frappe.has_permission("Raven Project", "write", project_name):
			frappe.throw(_("Not permitted"))

		project = frappe.get_doc("Raven Project", project_name)

		# Update status if provided
		if status:
			old_status = project.status
			project.status = status
			project.save()

			# Send notification for status change
			if old_status != status:
				notify_project_status_changed(project_name, old_status, status, frappe.session.user)

		return {"success": True, "project": project.as_dict()}

	except Exception as e:
		frappe.log_error(f"Error updating project {project_name}: {str(e)}")
		frappe.throw(_("Failed to update project: {0}").format(str(e)))