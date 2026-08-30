import React from "react";

function AgentProgress({ agents = [], loading }) {
    const defaultAgents = [
        {
            name: "Supervisor Agent",
            description: "Analyzing your requirements",
            status: "waiting",
        },
        {
            name: "Cost of Living Agent",
            description: "Comparing city expenses",
            status: "waiting",
        },
        {
            name: "Housing Agent",
            description: "Analyzing housing options",
            status: "waiting",
        },
        {
            name: "Job Market Agent",
            description: "Analyzing employment opportunities",
            status: "waiting",
        },
        {
            name: "Transportation Agent",
            description: "Evaluating connectivity",
            status: "waiting",
        },
        {
            name: "Recommendation Agent",
            description: "Generating final recommendation",
            status: "waiting",
        },
    ];

    const agentList =
        agents.length > 0 ? agents : defaultAgents;

    const getIcon = (status) => {
        if (status === "completed") return "✓";
        if (status === "running") return "⟳";
        return "○";
    };

    return (
        <section className="agent-section">

            <div className="agent-header">
                <div>
                    <span className="eyebrow">
                        MULTI-AGENT ANALYSIS
                    </span>

                    <h2>AI Agent Activity</h2>
                </div>

                {loading && (
                    <span className="processing">
                        Processing...
                    </span>
                )}
            </div>

            <div className="agent-list">
                {agentList.map((agent, index) => (
                    <div
                        className={`agent-item ${agent.status}`}
                        key={index}
                    >
                        <div className="agent-icon">
                            {getIcon(agent.status)}
                        </div>

                        <div className="agent-info">
                            <strong>{agent.name}</strong>
                            <span>{agent.description}</span>
                        </div>

                        <div className="agent-status">
                            {agent.status === "completed" &&
                                "Completed"}

                            {agent.status === "running" &&
                                "Analyzing..."}

                            {agent.status === "waiting" &&
                                "Waiting"}
                        </div>
                    </div>
                ))}
            </div>
        </section>
    );
}

export default AgentProgress;