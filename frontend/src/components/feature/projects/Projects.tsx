import { useFrappeGetCall } from 'frappe-react-sdk'
import { Box, Button, Card, Flex, Grid, Heading, Text, Badge, Progress, Separator } from '@radix-ui/themes'
import { BiTime, BiCheckCircle, BiUser, BiCalendar } from 'react-icons/bi'
import { ProjectCard } from './ProjectCard'
import { ProjectsHeader } from './ProjectsHeader'

const Projects = () => {
  const { data: dashboardData, isLoading, error } = useFrappeGetCall('raven.api.get_dashboard_data')

  console.log('Projects component:', { dashboardData, isLoading, error })

  if (isLoading) {
    return (
      <Box p="4">
        <Text>Loading projects...</Text>
      </Box>
    )
  }

  if (error) {
    console.error('Projects error:', error)
    return (
      <Box p="4">
        <Text color="red">Error loading projects: {error?.message || 'Unknown error'}</Text>
        <Text color="gray" size="2">Check console for details</Text>
      </Box>
    )
  }

  const { projects = [], my_tasks = [], overdue_tasks = [], outstanding_projects = [], total_projects = 0, total_tasks = 0, overdue_count = 0, outstanding_projects_count = 0 } = dashboardData?.message || {}

  const stats = {
    totalProjects: total_projects,
    activeProjects: projects.filter((p: any) => p.status === 'In Progress').length,
    frozenProjects: projects.filter((p: any) => p.status === 'On Hold').length,
    completedProjects: projects.filter((p: any) => p.status === 'Completed').length,
    overdueProjects: overdue_count,
    outstandingProjects: outstanding_projects_count
  }

  const handleRefresh = () => {
    // This will trigger a re-fetch of the data
    window.location.reload()
  }

  return (
    <Box p="4" className="h-full overflow-y-auto">
      <ProjectsHeader
        stats={stats}
        projectData={projects}
        onRefresh={handleRefresh}
      />

      {/* Projects Grid */}
      <Box mb="6">
        <Heading size="4" mb="4">My Projects</Heading>
        {projects.length === 0 ? (
          <Card>
            <Flex direction="column" align="center" gap="3" p="6">
              <Text size="3" color="gray">No projects yet</Text>
              <Text size="2" color="gray" align="center">
                Create your first project to start managing tasks and collaborating with your team.
              </Text>
            </Flex>
          </Card>
        ) : (
          <Grid columns={{ initial: '1', md: '2', lg: '3' }} gap="4">
            {projects.map((project: any) => (
              <ProjectCard key={project.name} project={project} />
            ))}
          </Grid>
        )}
      </Box>

      {/* My Tasks */}
      {my_tasks.length > 0 && (
        <Box>
          <Heading size="4" mb="4">My Tasks</Heading>
          <Grid columns={{ initial: '1', md: '2' }} gap="3">
            {my_tasks.slice(0, 6).map((task: any) => (
              <Card key={task.name}>
                <Flex direction="column" gap="2">
                  <Flex justify="between" align="start">
                    <Text size="3" weight="medium" className="line-clamp-2">
                      {task.task_title}
                    </Text>
                    <Badge
                      color={
                        task.priority === 'Critical' ? 'red' :
                        task.priority === 'High' ? 'orange' :
                        task.priority === 'Medium' ? 'yellow' : 'gray'
                      }
                      size="1"
                    >
                      {task.priority}
                    </Badge>
                  </Flex>

                  <Flex align="center" gap="2">
                    <Badge
                      color={
                        task.status === 'Completed' ? 'green' :
                        task.status === 'In Progress' ? 'blue' :
                        task.status === 'In Review' ? 'purple' : 'gray'
                      }
                      size="1"
                    >
                      {task.status}
                    </Badge>
                    {task.due_date && (
                      <Text size="1" color="gray">
                        Due: {new Date(task.due_date).toLocaleDateString()}
                      </Text>
                    )}
                  </Flex>

                  {task.project && (
                    <Text size="1" color="gray">
                      Project: {task.project}
                    </Text>
                  )}
                </Flex>
              </Card>
            ))}
          </Grid>
        </Box>
      )}

      {/* Outstanding Projects */}
      {outstanding_projects.length > 0 && (
        <Box>
          <Heading size="4" mb="4">Outstanding Projects</Heading>
          <Grid columns={{ initial: '1', md: '2', lg: '3' }} gap="4">
            {outstanding_projects.map((project: any) => (
              <Card key={project.name} className="border-orange-200 dark:border-orange-800">
                <Flex direction="column" gap="3">
                  <Flex justify="between" align="start">
                    <Box>
                      <Text size="4" weight="bold" className="line-clamp-1">
                        {project.project_title}
                      </Text>
                      <Text size="2" color="gray">
                        {project.overdue_tasks_count} overdue task{project.overdue_tasks_count !== 1 ? 's' : ''}
                        {project.is_behind_schedule && ' • Behind schedule'}
                      </Text>
                    </Box>
                    <Badge color="orange" size="1">
                      {project.status}
                    </Badge>
                  </Flex>

                  <Box>
                    <Flex justify="between" align="center" mb="2">
                      <Text size="2" color="gray">Progress</Text>
                      <Text size="2" weight="medium">{project.progress_percentage}%</Text>
                    </Flex>
                    <Progress value={project.progress_percentage} />
                  </Box>

                  {project.end_date && (
                    <Text size="1" color="gray">
                      Due: {new Date(project.end_date).toLocaleDateString()}
                    </Text>
                  )}
                </Flex>
              </Card>
            ))}
          </Grid>
        </Box>
      )}

      {/* Overdue Tasks Alert */}
      {overdue_tasks.length > 0 && (
        <Box mt="6">
          <Card className="border-red-200 dark:border-red-800">
            <Flex direction="column" gap="3">
              <Flex align="center" gap="2">
                <BiCalendar className="text-red-500" size={20} />
                <Heading size="4" color="red">Overdue Tasks</Heading>
                <Badge color="red">{overdue_tasks.length}</Badge>
              </Flex>

              <Flex direction="column" gap="2">
                {overdue_tasks.slice(0, 3).map((task: any) => (
                  <Flex key={task.name} justify="between" align="center">
                    <Box>
                      <Text size="2" weight="medium">{task.task_title}</Text>
                      <Text size="1" color="gray">
                        Due: {new Date(task.due_date).toLocaleDateString()}
                      </Text>
                    </Box>
                    <Badge color="red" size="1">{task.priority}</Badge>
                  </Flex>
                ))}
              </Flex>
            </Flex>
          </Card>
        </Box>
      )}
    </Box>
  )
}

export const Component = Projects