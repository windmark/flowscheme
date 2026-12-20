import { Background, ReactFlow } from '@xyflow/react'

export default function App() {
  return (
    <div className="app">
      <ReactFlow nodes={[]} edges={[]} fitView>
        <Background />
      </ReactFlow>
    </div>
  )
}
