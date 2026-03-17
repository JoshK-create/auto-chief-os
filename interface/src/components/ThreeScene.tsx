import React, { Suspense, useMemo } from "react";
import { Canvas } from "@react-three/fiber";
import { Html, OrbitControls } from "@react-three/drei";

export type AgentNode = {
  id: string;
  type: "crew" | "iot";
  healthScore: number; // 0.0 - 1.0, from Braintrust evals.
};

export interface ThreeSceneProps {
  agents: AgentNode[];
  currentAppId: string;
  onSelectApp: (id: string) => void;
  children?: React.ReactNode;
}

const AgentCrystal: React.FC<{
  node: AgentNode;
  index: number;
  total: number;
  isActive: boolean;
  onClick: () => void;
}> = ({ node, index, total, isActive, onClick }) => {
  const angle = (index / Math.max(total, 1)) * Math.PI * 2;
  const radius = node.type === "crew" ? 5 : 8;

  const position = useMemo<[number, number, number]>(
    () => [Math.cos(angle) * radius, node.type === "crew" ? 1.5 : 0.8, Math.sin(angle) * radius],
    [angle, radius, node.type],
  );

  const color = node.healthScore >= 0.9 ? "#4ade80" : node.healthScore >= 0.7 ? "#facc15" : "#9ca3af";
  const scale = isActive ? 1.1 : 1.0;

  return (
    <mesh position={position} scale={scale} onClick={onClick}>
      <octahedronGeometry args={[node.type === "crew" ? 0.7 : 0.4, 0]} />
      <meshStandardMaterial color={color} emissive={color} emissiveIntensity={0.8} />
    </mesh>
  );
};

export const ThreeScene: React.FC<ThreeSceneProps> = ({ agents, currentAppId, onSelectApp, children }) => {
  return (
    <Canvas camera={{ position: [0, 6, 12], fov: 50 }}>
      <color attach="background" args={["#020617"]} />
      <ambientLight intensity={0.2} />
      <spotLight position={[8, 16, 8]} angle={0.3} penumbra={0.5} intensity={2} />
      <Suspense fallback={null}>
        {agents.map((agent, idx) => (
          <AgentCrystal
            key={agent.id}
            node={agent}
            index={idx}
            total={agents.length}
            isActive={agent.id === currentAppId}
            onClick={() => onSelectApp(agent.id)}
          />
        ))}
        <Html center style={{ pointerEvents: "auto" }}>
          {children}
        </Html>
      </Suspense>
      <OrbitControls enablePan enableZoom enableRotate />
    </Canvas>
  );
};

export default ThreeScene;

