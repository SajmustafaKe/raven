import { Box, Card, Flex, Text, Progress } from '@radix-ui/themes'
import { BiTrendingUp, BiBarChart, BiPieChart } from 'react-icons/bi'

interface DashboardChartsProps {
  stats: {
    totalProjects: number
    activeProjects: number
    frozenProjects: number
    completedProjects: number
    overdueProjects: number
    outstandingProjects: number
  }
  projectData?: Array<{
    name: string
    project_title: string
    status: string
    progress_percentage: number
    priority: string
  }>
}

export const DashboardCharts = ({ stats, projectData = [] }: DashboardChartsProps) => {
  // Calculate completion rate
  const completionRate = stats.totalProjects > 0
    ? Math.round((stats.completedProjects / stats.totalProjects) * 100)
    : 0

  // Calculate active project rate
  const activeRate = stats.totalProjects > 0
    ? Math.round((stats.activeProjects / stats.totalProjects) * 100)
    : 0

  // Group projects by priority
  const priorityStats = projectData.reduce((acc, project) => {
    acc[project.priority] = (acc[project.priority] || 0) + 1
    return acc
  }, {} as Record<string, number>)

  // Calculate average progress
  const avgProgress = projectData.length > 0
    ? Math.round(projectData.reduce((sum, p) => sum + p.progress_percentage, 0) / projectData.length)
    : 0

  return (
    <Box className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mt-6">
      {/* Completion Rate Chart */}
      <Card className="p-4">
        <Flex align="center" gap="3" mb="3">
          <BiTrendingUp size={24} className="text-green-600" />
          <Box>
            <Text size="3" weight="bold">Completion Rate</Text>
            <Text size="1" color="gray">Projects finished vs total</Text>
          </Box>
        </Flex>
        <Box>
          <Text size="5" weight="bold" className="text-green-600">{completionRate}%</Text>
          <Progress value={completionRate} className="mt-2" />
          <Text size="1" color="gray" className="mt-1">
            {stats.completedProjects} of {stats.totalProjects} completed
          </Text>
        </Box>
      </Card>

      {/* Active Projects Chart */}
      <Card className="p-4">
        <Flex align="center" gap="3" mb="3">
          <BiBarChart size={24} className="text-blue-600" />
          <Box>
            <Text size="3" weight="bold">Active Projects</Text>
            <Text size="1" color="gray">Currently in progress</Text>
          </Box>
        </Flex>
        <Box>
          <Text size="5" weight="bold" className="text-blue-600">{activeRate}%</Text>
          <Progress value={activeRate} className="mt-2" />
          <Text size="1" color="gray" className="mt-1">
            {stats.activeProjects} active projects
          </Text>
        </Box>
      </Card>

      {/* Average Progress Chart */}
      <Card className="p-4">
        <Flex align="center" gap="3" mb="3">
          <BiPieChart size={24} className="text-purple-600" />
          <Box>
            <Text size="3" weight="bold">Avg Progress</Text>
            <Text size="1" color="gray">Overall completion</Text>
          </Box>
        </Flex>
        <Box>
          <Text size="5" weight="bold" className="text-purple-600">{avgProgress}%</Text>
          <Progress value={avgProgress} className="mt-2" />
          <Text size="1" color="gray" className="mt-1">
            Across all projects
          </Text>
        </Box>
      </Card>

      {/* Priority Distribution */}
      <Card className="p-4">
        <Flex align="center" gap="3" mb="3">
          <BiBarChart size={24} className="text-orange-600" />
          <Box>
            <Text size="3" weight="bold">Priority Breakdown</Text>
            <Text size="1" color="gray">Project priorities</Text>
          </Box>
        </Flex>
        <Box>
          <Flex direction="column" gap="2">
            {Object.entries(priorityStats).map(([priority, count]) => {
              const percentage = Math.round((count / projectData.length) * 100)
              return (
                <Flex key={priority} align="center" justify="between">
                  <Text size="1">{priority}</Text>
                  <Flex align="center" gap="2">
                    <Progress value={percentage} size="1" style={{ width: '60px' }} />
                    <Text size="1" weight="bold">{count}</Text>
                  </Flex>
                </Flex>
              )
            })}
          </Flex>
        </Box>
      </Card>
    </Box>
  )
}