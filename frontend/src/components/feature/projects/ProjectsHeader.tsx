import { Box, Button, Flex, Text, Badge, Dialog } from '@radix-ui/themes'
import { BiPlus, BiBriefcase, BiCheckCircle, BiLock, BiShapeTriangle } from 'react-icons/bi'
import { useState } from 'react'
import { CreateProjectDialog } from './CreateProjectDialog'
import { DashboardCharts } from './DashboardCharts'

interface ProjectsHeaderProps {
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
  onRefresh: () => void
}

export const ProjectsHeader = ({ stats, projectData = [], onRefresh }: ProjectsHeaderProps) => {
  const [showCreateDialog, setShowCreateDialog] = useState(false)

  return (
    <>
      <Box className="border-b border-gray-200 pb-6">
        <Flex justify="between" align="center" mb="4">
          <Flex align="center" gap="3">
            <BiBriefcase size={24} className="text-blue-600" />
            <Box>
              <Text size="6" weight="bold">Projects</Text>
              <Text size="2" color="gray">
                Manage your projects and tasks
              </Text>
            </Box>
          </Flex>

          <Flex gap="2">
            <Button variant="outline" size="2" onClick={onRefresh}>
              Refresh
            </Button>
            <Button size="2" onClick={() => setShowCreateDialog(true)}>
              <BiPlus size={16} />
              New Project
            </Button>
          </Flex>
        </Flex>

        {/* Stats Cards */}
        <Flex gap="4" wrap="wrap">
          <Box className="bg-blue-50 border border-blue-200 rounded-lg p-4 min-w-[120px]">
            <Flex align="center" gap="2" mb="1">
              <BiBriefcase size={20} className="text-blue-600" />
              <Text size="3" weight="bold" color="blue">Total</Text>
            </Flex>
            <Text size="5" weight="bold">{stats.totalProjects}</Text>
          </Box>

          <Box className="bg-green-50 border border-green-200 rounded-lg p-4 min-w-[120px]">
            <Flex align="center" gap="2" mb="1">
              <BiCheckCircle size={20} className="text-green-600" />
              <Text size="3" weight="bold" color="green">Active</Text>
            </Flex>
            <Text size="5" weight="bold">{stats.activeProjects}</Text>
          </Box>

          <Box className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 min-w-[120px]">
            <Flex align="center" gap="2" mb="1">
              <BiLock size={20} className="text-yellow-600" />
              <Text size="3" weight="bold" color="yellow">Frozen</Text>
            </Flex>
            <Text size="5" weight="bold">{stats.frozenProjects}</Text>
          </Box>

          <Box className="bg-purple-50 border border-purple-200 rounded-lg p-4 min-w-[120px]">
            <Flex align="center" gap="2" mb="1">
              <BiLock size={20} className="text-purple-600" />
              <Text size="3" weight="bold" color="purple">Completed</Text>
            </Flex>
            <Text size="5" weight="bold">{stats.completedProjects}</Text>
          </Box>

          {stats.outstandingProjects > 0 && (
            <Box className="bg-orange-50 border border-orange-200 rounded-lg p-4 min-w-[120px]">
              <Flex align="center" gap="2" mb="1">
                <BiShapeTriangle size={20} className="text-orange-600" />
                <Text size="3" weight="bold" color="orange">Outstanding</Text>
              </Flex>
              <Text size="5" weight="bold">{stats.outstandingProjects}</Text>
            </Box>
          )}

          {stats.overdueProjects > 0 && (
            <Box className="bg-red-50 border border-red-200 rounded-lg p-4 min-w-[120px]">
              <Flex align="center" gap="2" mb="1">
                <BiShapeTriangle size={20} className="text-red-600" />
                <Text size="3" weight="bold" color="red">Overdue</Text>
              </Flex>
              <Text size="5" weight="bold">{stats.overdueProjects}</Text>
            </Box>
          )}
        </Flex>
      </Box>

      <DashboardCharts stats={stats} projectData={projectData} />

      <CreateProjectDialog
        open={showCreateDialog}
        onOpenChange={(open) => {
          setShowCreateDialog(open)
          if (!open) {
            onRefresh()
          }
        }}
      />
    </>
  )
}