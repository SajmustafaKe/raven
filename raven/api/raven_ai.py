import frappe
from frappe import _
import json
import re


@frappe.whitelist()
def suggest_task_estimate(task_title, description=None, priority="Medium", complexity="Medium"):
	"""AI-powered task time estimation"""
	try:
		# Get historical data for similar tasks
		similar_tasks = frappe.get_all(
			"Raven Task",
			filters={
				"status": "Completed",
				"actual_hours": [">", 0]
			},
			fields=["task_title", "description", "priority", "actual_hours", "estimated_hours"],
			limit=50
		)

		# Simple AI logic: calculate averages based on priority and similarity
		total_hours = 0
		count = 0
		priority_multiplier = {"Low": 0.8, "Medium": 1.0, "High": 1.3, "Critical": 1.6}
		complexity_multiplier = {"Simple": 0.7, "Medium": 1.0, "Complex": 1.5}

		base_multiplier = priority_multiplier.get(priority, 1.0) * complexity_multiplier.get(complexity, 1.0)

		for task in similar_tasks:
			# Simple text similarity check
			title_similarity = calculate_similarity(task_title.lower(), task.task_title.lower())
			if title_similarity > 0.3:  # 30% similarity threshold
				hours = task.actual_hours or task.estimated_hours or 0
				if hours > 0:
					total_hours += hours
					count += 1

		if count > 0:
			average_hours = total_hours / count
			suggested_hours = average_hours * base_multiplier
		else:
			# Default estimates based on priority
			default_estimates = {"Low": 2, "Medium": 4, "High": 8, "Critical": 16}
			suggested_hours = default_estimates.get(priority, 4) * complexity_multiplier.get(complexity, 1.0)

		# Round to nearest 0.5
		suggested_hours = round(suggested_hours * 2) / 2

		return {
			"estimated_hours": suggested_hours,
			"confidence": "Medium" if count >= 3 else "Low",
			"based_on_tasks": count,
			"factors": {
				"priority": priority,
				"complexity": complexity,
				"historical_data": count > 0
			}
		}

	except Exception as e:
		frappe.log_error("Error in task estimation: {}".format(str(e)))
		return {"estimated_hours": 4, "confidence": "Low", "error": str(e)}


def calculate_similarity(text1, text2):
	"""Simple text similarity calculation"""
	words1 = set(text1.split())
	words2 = set(text2.split())

	if not words1 or not words2:
		return 0

	intersection = words1.intersection(words2)
	union = words1.union(words2)

	return len(intersection) / len(union) if union else 0


@frappe.whitelist()
def suggest_task_assignment(task_title, description=None, project=None):
	"""AI-powered task assignment suggestions"""
	try:
		suggestions = []

		# Get team members for the project
		team_members = []
		if project:
			members = frappe.get_all(
				"Raven Project Member",
				filters={"parent": project, "parenttype": "Raven Project"},
				fields=["user"]
			)
			team_members = [member.user for member in members]

			# Also include project manager
			project_manager = frappe.get_value("Raven Project", project, "project_manager")
			if project_manager and project_manager not in team_members:
				team_members.append(project_manager)
		else:
			# Get all active users if no project specified
			users = frappe.get_all("User", filters={"enabled": 1}, fields=["name"])
			team_members = [user.name for user in users]

		# Analyze workload for each team member
		for user in team_members:
			# Count active tasks assigned to user
			active_tasks = frappe.get_all(
				"Raven Task",
				filters={
					"assigned_to": user,
					"status": ["in", ["Open", "In Progress", "In Review"]]
				},
				fields=["name"]
			)

			# Get user's recent task completion rate
			recent_completed = frappe.get_all(
				"Raven Task",
				filters={
					"assigned_to": user,
					"status": "Completed",
					"modified": [">", frappe.utils.add_days(frappe.utils.today(), -30)]
				},
				fields=["name"]
			)

			workload_score = len(active_tasks)
			experience_score = len(recent_completed)

			# Calculate suitability score (lower workload + higher experience = better)
			suitability_score = (10 - min(workload_score, 10)) + min(experience_score, 5)

			suggestions.append({
				"user": user,
				"full_name": frappe.get_value("User", user, "full_name") or user,
				"active_tasks": len(active_tasks),
				"recent_completed": len(recent_completed),
				"suitability_score": suitability_score
			})

		# Sort by suitability score (highest first)
		suggestions.sort(key=lambda x: x["suitability_score"], reverse=True)

		return {
			"suggestions": suggestions[:5],  # Top 5 suggestions
			"total_candidates": len(team_members)
		}

	except Exception as e:
		frappe.log_error("Error in task assignment suggestion: {}".format(str(e)))
		return {"suggestions": [], "error": str(e)}


@frappe.whitelist()
def suggest_project_improvements(project_name):
	"""AI-powered project improvement suggestions"""
	try:
		project = frappe.get_doc("Raven Project", project_name)

		suggestions = []

		# Check overdue tasks
		overdue_tasks = frappe.get_all(
			"Raven Task",
			filters={
				"project": project_name,
				"due_date": ["<", frappe.utils.today()],
				"status": ["!=", "Completed"]
			},
			fields=["name", "task_title", "due_date"]
		)

		if overdue_tasks:
			suggestions.append({
				"type": "overdue_tasks",
				"priority": "High",
				"title": "Address Overdue Tasks",
				"description": "You have {} overdue tasks. Consider reprioritizing or extending deadlines.".format(len(overdue_tasks)),
				"action_items": ["Review task priorities", "Reassign if needed", "Update deadlines"]
			})

		# Check unassigned tasks
		unassigned_tasks = frappe.get_all(
			"Raven Task",
			filters={
				"project": project_name,
				"assigned_to": ["in", ["", None]],
				"status": ["!=", "Completed"]
			},
			fields=["name"]
		)

		if unassigned_tasks:
			suggestions.append({
				"type": "unassigned_tasks",
				"priority": "Medium",
				"title": "Assign Unassigned Tasks",
				"description": "You have {} unassigned tasks. Clear assignment improves accountability.".format(len(unassigned_tasks)),
				"action_items": ["Review task requirements", "Assign to appropriate team members"]
			})

		# Check progress vs time
		if project.end_date and project.start_date:
			total_days = (frappe.utils.getdate(project.end_date) - frappe.utils.getdate(project.start_date)).days
			days_elapsed = (frappe.utils.getdate(frappe.utils.today()) - frappe.utils.getdate(project.start_date)).days

			if days_elapsed > 0:
				expected_progress = min((days_elapsed / total_days) * 100, 100)
				actual_progress = project.progress_percentage or 0

				if actual_progress < expected_progress * 0.8:  # More than 20% behind
					suggestions.append({
						"type": "behind_schedule",
						"priority": "High",
						"title": "Project Behind Schedule",
						"description": "Expected progress: {:.1f}%, Actual progress: {:.1f}%".format(expected_progress, actual_progress),
						"action_items": ["Review remaining tasks", "Consider adding resources", "Update timeline"]
					})

		# Check team utilization
		team_members = frappe.get_all(
			"Raven Project Member",
			filters={"parent": project_name, "parenttype": "Raven Project"},
			fields=["user"]
		)

		if team_members:
			overloaded_members = []
			for member in team_members:
				task_count = frappe.get_all(
					"Raven Task",
					filters={
						"assigned_to": member.user,
						"status": ["in", ["Open", "In Progress", "In Review"]]
					},
					fields=["name"]
				)

				if len(task_count) > 5:  # Arbitrary threshold
					overloaded_members.append(member.user)

			if overloaded_members:
				suggestions.append({
					"type": "team_utilization",
					"priority": "Medium",
					"title": "Team Member Overload",
					"description": "Some team members have high task loads. Consider redistributing work.",
					"action_items": ["Review team workloads", "Reassign tasks if needed"]
				})

		return {
			"suggestions": suggestions,
			"project_health": calculate_project_health(project, suggestions)
		}

	except Exception as e:
		frappe.log_error("Error in project improvement suggestions: {}".format(str(e)))
		return {"suggestions": [], "error": str(e)}


def calculate_project_health(project, suggestions):
	"""Calculate overall project health score"""
	base_score = 100

	# Deduct points for each suggestion based on priority
	for suggestion in suggestions:
		if suggestion["priority"] == "High":
			base_score -= 20
		elif suggestion["priority"] == "Medium":
			base_score -= 10
		else:
			base_score -= 5

	# Factor in progress
	if project.progress_percentage:
		if project.progress_percentage >= 80:
			base_score += 10
		elif project.progress_percentage < 50:
			base_score -= 10

	return max(0, min(100, base_score))


@frappe.whitelist()
def generate_task_description(task_title, category="general"):
	"""AI-powered task description generation"""
	try:
		# Simple template-based generation
		templates = {
			"development": "Implement {} functionality including code development, testing, and documentation.",
			"design": "Create design specifications and mockups for {} feature.",
			"testing": "Develop and execute test cases for {} functionality.",
			"documentation": "Write comprehensive documentation for {}.",
			"general": "Complete the {} task according to project requirements."
		}

		template = templates.get(category, templates["general"])
		description = template.format(task_title.lower())

		return {
			"description": description,
			"category": category,
			"confidence": "Medium"
		}

	except Exception as e:
		frappe.log_error("Error generating task description: {}".format(str(e)))
		return {"description": "", "error": str(e)}