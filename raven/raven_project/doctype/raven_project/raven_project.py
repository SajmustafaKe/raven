# Copyright (c) 2025, Frappe Technologies and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class RavenProject(Document):
	# begin: auto-generated types
	# This code is auto-generated. Do not modify anything in this block.

	from typing import TYPE_CHECKING

	if TYPE_CHECKING:
		from frappe.types import DF
		from raven.raven.doctype.raven_project_member.raven_project_member import RavenProjectMember

		channel: DF.Link | None
		department: DF.Literal["Engineering", "Marketing", "Sales", "Human Resources", "Finance", "Operations", "Product", "Design", "Customer Support", "Research & Development"]
		description: DF.TextEditor | None
		end_date: DF.Date | None
		priority: DF.Literal["Low", "Medium", "High", "Critical"]
		progress_percentage: DF.Percent
		project_manager: DF.Link | None
		project_title: DF.Data
		start_date: DF.Date | None
		status: DF.Literal["Planning", "In Progress", "On Hold", "Completed", "Cancelled"]
		team_members: DF.Table[RavenProjectMember]
	# end: auto-generated types
	def validate(self):
		# Set default project manager if not provided
		if not self.project_manager:
			self.project_manager = frappe.session.user
		
		# Initialize team_members as empty list if not set
		if not hasattr(self, 'team_members') or self.team_members is None:
			self.team_members = []
		
		self.validate_dates()
		self.update_progress()

	def validate_dates(self):
		if self.start_date and self.end_date:
			if self.start_date > self.end_date:
				frappe.throw(_("End Date cannot be before Start Date"))

	def update_progress(self):
		# Progress is calculated based on tasks linked to this project
		try:
			tasks = frappe.get_all(
				"Raven Task",
				filters={"project": self.name},
				fields=["status"]
			)
			if tasks:
				total_tasks = len(tasks)
				completed_tasks = len([t for t in tasks if t.status == "Completed"])
				self.progress_percentage = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
			else:
				self.progress_percentage = 0
		except Exception:
			self.progress_percentage = 0

	def get_project_summary(self):
		try:
			tasks = frappe.get_all(
				"Raven Task", 
				filters={"project": self.name},
				fields=["status"]
			)
			total_tasks = len(tasks)
			completed_tasks = len([t for t in tasks if t.status == "Completed"])
		except Exception:
			total_tasks = 0
			completed_tasks = 0
			
		return {
			"name": self.name,
			"project_title": self.project_title,
			"status": self.status,
			"progress": self.progress_percentage,
			"total_tasks": total_tasks,
			"completed_tasks": completed_tasks,
			"team_members": [{"user": tm.user, "role": tm.role} for tm in self.team_members] if self.team_members else []
		}