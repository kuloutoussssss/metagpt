import React, { useEffect, useRef } from 'react'
import { Spin, Empty, Space, Card } from 'antd'
import { NodeIndexOutlined } from '@ant-design/icons'

const RelationshipGraph = ({ memories, loading }) => {
  const canvasRef = useRef(null)

  const calculateSimilarity = (mem1, mem2) => {
    if (mem1.memory_type !== mem2.memory_type) return 0
    if (mem1.agent_name !== mem2.agent_name) return 0.3

    const key1 = (mem1.memory_key || '').toLowerCase()
    const key2 = (mem2.memory_key || '').toLowerCase()
    const commonChars = key1.split('').filter(c => key2.includes(c)).length
    const maxLen = Math.max(key1.length, key2.length)
    return commonChars / maxLen
  }

  const drawGraph = () => {
    const canvas = canvasRef.current
    if (!canvas || !memories?.length) return

    const ctx = canvas.getContext('2d')
    const width = canvas.width
    const height = canvas.height

    ctx.clearRect(0, 0, width, height)

    const typeGroups = {}
    memories.forEach(mem => {
      if (!typeGroups[mem.memory_type]) {
        typeGroups[mem.memory_type] = []
      }
      typeGroups[mem.memory_type].push(mem)
    })

    const typeColors = {
      context: '#1890ff',
      experience: '#52c41a',
      decision: '#faad14',
      preference: '#722ed1',
      communication: '#eb2f96'
    }

    const nodes = []
    const centerX = width / 2
    const centerY = height / 2
    const radius = Math.min(width, height) / 3

    Object.entries(typeGroups).forEach(([type, typeMemories], groupIndex) => {
      const angle = (2 * Math.PI * groupIndex) / Object.keys(typeGroups).length
      const groupX = centerX + radius * Math.cos(angle)
      const groupY = centerY + radius * Math.sin(angle)

      typeMemories.forEach((mem, memIndex) => {
        const memAngle = (2 * Math.PI * memIndex) / typeMemories.length
        const memRadius = 60
        const x = groupX + memRadius * Math.cos(memAngle)
        const y = groupY + memRadius * Math.sin(memAngle)

        nodes.push({
          ...mem,
          x,
          y,
          color: typeColors[mem.memory_type] || '#d9d9d9'
        })
      })
    })

    ctx.strokeStyle = '#d9d9d9'
    ctx.lineWidth = 1
    nodes.forEach((node, i) => {
      nodes.forEach((otherNode, j) => {
        if (i < j) {
          const similarity = calculateSimilarity(node, otherNode)
          if (similarity > 0.3) {
            ctx.beginPath()
            ctx.moveTo(node.x, node.y)
            ctx.lineTo(otherNode.x, otherNode.y)
            ctx.globalAlpha = similarity
            ctx.stroke()
            ctx.globalAlpha = 1
          }
        }
      })
    })

    nodes.forEach(node => {
      ctx.beginPath()
      ctx.arc(node.x, node.y, 8, 0, 2 * Math.PI)
      ctx.fillStyle = node.color
      ctx.fill()
      ctx.strokeStyle = '#fff'
      ctx.lineWidth = 2
      ctx.stroke()

      ctx.fillStyle = '#333'
      ctx.font = '10px Arial'
      ctx.textAlign = 'center'
      ctx.fillText((node.memory_key || '').substring(0, 10), node.x, node.y + 20)
    })
  }

  useEffect(() => {
    if (canvasRef.current && memories?.length) {
      const canvas = canvasRef.current
      canvas.width = canvas.offsetWidth
      canvas.height = 400
      drawGraph()
    }
  }, [memories])

  if (loading) {
    return <Spin spinning={true} />
  }

  if (!memories?.length) {
    return <Empty description="暂无记忆数据" />
  }

  return (
    <div style={{ textAlign: 'center' }}>
      <canvas
        ref={canvasRef}
        style={{
          border: '1px solid #d9d9d9',
          borderRadius: 4,
          background: '#fafafa',
          width: '100%'
        }}
      />
      <Card size="small" style={{ marginTop: 16 }}>
        <Space>
          <span style={{ fontSize: 12, color: '#999' }}>节点颜色：</span>
          <span style={{ fontSize: 12 }}>
            <span style={{ display: 'inline-block', width: 10, height: 10, borderRadius: '50%', background: '#1890ff', marginRight: 4 }}></span>
            上下文
          </span>
          <span style={{ fontSize: 12 }}>
            <span style={{ display: 'inline-block', width: 10, height: 10, borderRadius: '50%', background: '#52c41a', marginRight: 4 }}></span>
            经验
          </span>
          <span style={{ fontSize: 12 }}>
            <span style={{ display: 'inline-block', width: 10, height: 10, borderRadius: '50%', background: '#faad14', marginRight: 4 }}></span>
            决策
          </span>
          <span style={{ fontSize: 12 }}>
            <span style={{ display: 'inline-block', width: 10, height: 10, borderRadius: '50%', background: '#722ed1', marginRight: 4 }}></span>
            偏好
          </span>
          <span style={{ fontSize: 12 }}>
            <span style={{ display: 'inline-block', width: 10, height: 10, borderRadius: '50%', background: '#eb2f96', marginRight: 4 }}></span>
            通信
          </span>
        </Space>
      </Card>
    </div>
  )
}

export default RelationshipGraph
