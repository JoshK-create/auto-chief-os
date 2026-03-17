import React, { useMemo, useState } from "react";
import { ThreeScene } from "./components/ThreeScene";
import { ChiefBoardView } from "./components/ChiefBoardView";

type AppDescriptor = {
  id: string;
  name: string;
  type: "crew" | "iot";
};

const APPS: AppDescriptor[] = [
  { id: "chiefboard", name: "ChiefBoard", type: "crew" },
  { id: "sensor_hub", name: "Sensor Hub", type: "iot" },
  { id: "data_logger", name: "Time-Series Logger", type: "iot" },
  { id: "vision_watchtower", name: "Vision Watchtower", type: "crew" },
  { id: "media_orchestrator", name: "Media Orchestrator", type: "crew" },
  { id: "audio_console", name: "Audio Console", type: "crew" },
  { id: "mesh_manager", name: "Mesh Manager", type: "iot" },
  { id: "homebrain", name: "HomeBrain", type: "iot" },
  { id: "building_console", name: "Building Console", type: "crew" },
  { id: "industrial_control", name: "Industrial Control", type: "crew" },
  { id: "farm_architect", name: "Farm Architect", type: "iot" },
  { id: "care_monitor", name: "Care Monitor", type: "crew" },
  { id: "wearables_studio", name: "Wearables Studio", type: "iot" },
  { id: "retail_ops", name: "Retail Ops", type: "crew" },
  { id: "automation_maturity_coach", name: "Automation Coach", type: "crew" },
  { id: "network_automation", name: "Network Automation", type: "crew" },
  { id: "app_delivery", name: "Application Delivery", type: "crew" },
  { id: "virtualization_ops", name: "Virtualization & HPC", type: "crew" },
  { id: "aiops_console", name: "AIOps Console", type: "crew" },
];

export const App: React.FC = () => {
  const [currentAppId, setCurrentAppId] = useState<string>("chiefboard");

  const agents = useMemo(
    () =>
      APPS.map((app) => ({
        id: app.id,
        type: app.type,
        healthScore: 0.95,
      })),
    [],
  );

  return (
    <div style={{ width: "100vw", height: "100vh", background: "#020617", color: "#e5e7eb" }}>
      <ThreeScene agents={agents} currentAppId={currentAppId} onSelectApp={setCurrentAppId}>
        {currentAppId === "chiefboard" && (
          <div style={{ width: 720, height: 420, borderRadius: 16, overflow: "hidden" }}>
            <ChiefBoardView />
          </div>
        )}
        {/* Other apps can render their own panels here over time */}
      </ThreeScene>
    </div>
  );
};

export default App;

