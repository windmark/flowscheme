import { Background, ConnectionMode, Controls, ReactFlow, type OnNodesChange } from '@xyflow/react'
import { useEffect, useMemo, useState } from 'react'
import { Diagram } from './diagram/schema'
import example from './examples/heat-pump.json'
import { ArrowDefs, ComponentNode, PipeEdge, SelectionContext, type FsNode, type Selection } from './flow'
import { initialLang, LangContext, tr, UI, type Lang } from './i18n'
import { Panel } from './Panel'

const nodeTypes = { component: ComponentNode }
const edgeTypes = { pipe: PipeEdge }

export default function App() {
  const [doc, setDoc] = useState(() => Diagram.parse(example))
  const [lang, setLang] = useState<Lang>(initialLang)
  const [sel, select] = useState<Selection>(null)
  useEffect(() => {
    document.documentElement.lang = lang
  }, [lang])

  // Frames sit behind all other symbols.
  const nodes = useMemo(() => doc.nodes.map((n) => (n.data.symbol === 'frame' ? { ...n, zIndex: -1 } : n)), [doc.nodes])
  const onNodesChange: OnNodesChange<FsNode> = (changes) =>
    setDoc((d) => ({ ...d, nodes: changes.applyTo(d.nodes as FsNode[]) as Diagram['nodes'] }))

  return (
    <LangContext value={lang}>
      <SelectionContext value={{ sel, select }}>
        <div className="app">
          <header className="bar">
            <h1>{tr(doc.title, lang) || tr(UI.untitled, lang)}</h1>
            <button onClick={() => setLang(lang === 'de' ? 'en' : 'de')}>{lang === 'de' ? 'EN' : 'DE'}</button>
          </header>
          <main className="canvas">
            <ArrowDefs />
            <ReactFlow
              nodes={nodes}
              edges={doc.edges}
              nodeTypes={nodeTypes}
              edgeTypes={edgeTypes}
              onNodesChange={onNodesChange}
              onNodeClick={(_, n) => select({ kind: 'node', id: n.id })}
              onEdgeClick={(ev, e) => {
                // A tap on a fitting also reaches the pipe below it.
                if (!(ev.target as Element).closest('.fitting')) select({ kind: 'edge', id: e.id })
              }}
              onPaneClick={() => select(null)}
              connectionMode={ConnectionMode.Loose}
              nodesDraggable={false}
              nodesConnectable={false}
              minZoom={0.2}
              fitView
            >
              <Background />
              <Controls showInteractive={false} />
            </ReactFlow>
          </main>
          <Panel doc={doc} sel={sel} />
        </div>
      </SelectionContext>
    </LangContext>
  )
}
