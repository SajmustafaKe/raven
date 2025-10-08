# Copyright (c) 2025, Frappe Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class RavenTask(Document):
	def validate(self):
		self.validate_assigned_user()
		self.validate_project()
		if self.project:
			self.update_project_progress()

	def validate_assigned_user(self):
		"""Validate that the assigned user is a member of the project's channel"""
		if self.assigned_to and self.project:
			# Get the project to find the channel
			project = frappe.get_doc("Raven Project", self.project)
			if project.channel:
				# Check if the assigned user is a member of the channel
				from raven.utils import is_channel_member
				if not is_channel_member(project.channel, self.assigned_to):
					frappe.throw(_("Assigned user '{0}' is not a member of the project's channel").format(self.assigned_to))

	def validate_project(self):
		if self.project and not frappe.db.exists("Raven Project", self.project):
			frappe.throw(_("Project '{0}' does not exist").format(self.project))

	def validate_project(self):
		if self.project and not frappe.db.exists("Raven Project", self.project):
			frappe.throw(_("Project '{0}' does not exist").format(self.project))

	def update_project_progress(self):
		if self.project:
			try:
				project = frappe.get_doc("Raven Project", self.project)
				project.update_progress()
				project.save()
			except Exception as e:
				# Log the error but don't fail task creation
				frappe.log_error(f"Failed to update project progress for {self.project}: {str(e)}")

	def get_task_summary(self):
		return {
			"name": self.name,
			"task_title": self.task_title,
			"status": self.status,
			"priority": self.priority,
			"assigned_to": self.assigned_to,
			"due_date": self.due_date,
			"project": self.project,
			"estimated_hours": self.estimated_hours,
			"actual_hours": self.actual_hours
		}

@frappe.whitelist()
def get_my_tasks():
	"""Get tasks assigned to current user"""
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