import React, { useState } from "react";

import Header from "./Header";
import SearchForm from "./SearchForm";
import AgentProgress from "./AgentProgress";
import Recommendation from "./Recommendation";

import {
    getRecommendation,
    approveRecommendation,
} from "../services/Api.js";



import "../App.css";


function Home() {

    const [loading, setLoading] = useState(false);

    const [agents, setAgents] = useState([]);

    const [result, setResult] = useState(null);

    const [error, setError] = useState("");

    const handleSearch = async (data) => {

        setLoading(true);

        setError("");

        setResult(null);

        setAgents([
            {
                name: "Supervisor Agent",
                description:
                    "Analyzing your relocation requirements",
                status: "running",
            },
        ]);

        try {

            const response =
                await getRecommendation(data);

            setAgents(
                response.selected_agents.map(
                    (agent) => ({
                        name: agent
                            .replaceAll("_", " ")
                            .replace(/\b\w/g, c =>
                                c.toUpperCase()
                            ),

                        description:
                            "Analysis completed",

                        status: "completed",
                    })
                )
            );

            setResult(response);

        } catch (err) {

            console.error(err);

            setError(
                err.response?.data?.detail ||
                "Unable to process your request."
            );

        } finally {

            setLoading(false);
        }
    };


    const handleApproval = async (
        approved,
        feedback = ""
    ) => {

        if (!result?.thread_id) {
            return;
        }

        setLoading(true);

        setError("");

        try {

            const response =
                await approveRecommendation(
                    result.thread_id,
                    approved,
                    feedback
                );

            setResult(response);

        } catch (err) {

            console.error(err);

            setError(
                err.response?.data?.detail ||
                "Unable to submit approval."
            );

        } finally {

            setLoading(false);
        }
    };


    return (
        <div className="app">

            <Header />

            <main className="main-container">

                <SearchForm
                    onSubmit={handleSearch}
                    loading={loading}
                />


                {loading && (
                    <AgentProgress
                        agents={agents}
                        loading={loading}
                    />
                )}


                {error && (
                    <div className="error-card">
                        {error}
                    </div>
                )}


                {result && (
                    <Recommendation
                        data={result}
                        onApproval={handleApproval}
                        loading={loading}
                    />
                )}

            </main>

        </div>
    );
}


export default Home;