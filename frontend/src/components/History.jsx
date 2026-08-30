import React, { useEffect, useState } from "react";

import {
    getHistory,
    getHistoryById,
} from "../services/Api.js";

import "../App.css";
import Header from "./Header.jsx";


// ============================================================
// FORMAT AGENT NAME
// ============================================================

const formatAgentName = (agent) => {

    return agent
        .replace("_agent", "")
        .replaceAll("_", " ")
        .replace(/\b\w/g, (char) =>
            char.toUpperCase()
        );
};


// ============================================================
// STRUCTURED AI RESPONSE
// ============================================================

function StructuredHistoryResponse({ data }) {

    if (!data) {
        return null;
    }

    return (
        <div className="history-ai-response">

            {/* OVERALL ASSESSMENT */}

            {data.overall_assessment && (

                <div className="history-main-card">

                    <span className="history-card-label">
                        OVERALL ASSESSMENT
                    </span>

                    <p>
                        {data.overall_assessment}
                    </p>

                </div>
            )}


            {/* TOP AREAS */}

            {Array.isArray(data.top_areas) &&
                data.top_areas.length > 0 && (

                    <div className="history-response-block">

                        <div className="history-block-header">
                            <span>⌂</span>
                            <h3>Top Areas</h3>
                        </div>

                        <div className="history-area-grid">

                            {data.top_areas.map(
                                (area, index) => (

                                    <div
                                        className="history-area-card"
                                        key={index}
                                    >

                                        <div className="history-area-number">
                                            0{index + 1}
                                        </div>

                                        <div>

                                            <h4>
                                                {area.name}
                                            </h4>

                                            <p>
                                                {area.reason}
                                            </p>

                                        </div>

                                    </div>
                                )
                            )}

                        </div>

                    </div>
                )
            }


            {/* MONTHLY BUDGET */}

            {data.monthly_budget && (

                <div className="history-response-block">

                    <div className="history-block-header">
                        <span>₹</span>
                        <h3>Monthly Budget</h3>
                    </div>

                    <div className="history-info-grid">

                        {data.monthly_budget.estimated_range && (

                            <div className="history-info-card">

                                <span>
                                    Estimated Range
                                </span>

                                <strong>
                                    {
                                        data.monthly_budget
                                            .estimated_range
                                    }
                                </strong>

                            </div>
                        )}

                        {data.monthly_budget.budget_status && (

                            <div className="history-info-card">

                                <span>
                                    Budget Status
                                </span>

                                <strong>
                                    {
                                        data.monthly_budget
                                            .budget_status
                                    }
                                </strong>

                            </div>
                        )}

                    </div>

                </div>
            )}


            {/* COMMUTE */}

            {data.commute && (

                <div className="history-response-block">

                    <div className="history-block-header">
                        <span>↗</span>
                        <h3>Commute</h3>
                    </div>

                    <div className="history-detail-card">

                        {data.commute.best_option && (

                            <div className="history-detail-row">

                                <span>
                                    Best Option
                                </span>

                                <strong>
                                    {data.commute.best_option}
                                </strong>

                            </div>
                        )}

                        {data.commute.summary && (

                            <p>
                                {data.commute.summary}
                            </p>
                        )}

                    </div>

                </div>
            )}


            {/* LIFESTYLE */}

            {data.lifestyle && (

                <div className="history-response-block">

                    <div className="history-block-header">
                        <span>✦</span>
                        <h3>Lifestyle</h3>
                    </div>

                    <div className="history-detail-card">

                        {data.lifestyle.best_fit && (

                            <div className="history-detail-row">

                                <span>
                                    Best Fit
                                </span>

                                <strong>
                                    {data.lifestyle.best_fit}
                                </strong>

                            </div>
                        )}

                        {data.lifestyle.summary && (

                            <p>
                                {data.lifestyle.summary}
                            </p>
                        )}

                    </div>

                </div>
            )}


            {/* WEATHER */}

            {data.weather && (

                <div className="history-response-block">

                    <div className="history-block-header">
                        <span>☁</span>
                        <h3>Weather</h3>
                    </div>

                    <div className="history-detail-card">

                        {data.weather.current_weather && (

                            <div className="history-detail-row">

                                <span>
                                    Current Weather
                                </span>

                                <strong>
                                    {data.weather.current_weather}
                                </strong>

                            </div>
                        )}

                        {data.weather.forecast && (

                            <div className="history-detail-row">

                                <span>
                                    Forecast
                                </span>

                                <strong>
                                    {data.weather.forecast}
                                </strong>

                            </div>
                        )}

                        {data.weather.summary && (

                            <p>
                                {data.weather.summary}
                            </p>
                        )}

                    </div>

                </div>
            )}


            {/* KEY RISKS */}

            {Array.isArray(data.key_risks) &&
                data.key_risks.length > 0 && (

                    <div className="history-response-block">

                        <div className="history-block-header">
                            <span>!</span>
                            <h3>Key Risks</h3>
                        </div>

                        <div className="history-risk-list">

                            {data.key_risks.map(
                                (risk, index) => (

                                    <div
                                        className="history-risk-item"
                                        key={index}
                                    >

                                        <span>•</span>

                                        <p>
                                            {risk}
                                        </p>

                                    </div>
                                )
                            )}

                        </div>

                    </div>
                )
            }


            {/* FINAL RECOMMENDATION */}

            {data.recommendation && (

                <div className="history-recommendation-card">

                    <div className="history-recommendation-header">

                        <span>✦</span>

                        <div>

                            <span>
                                AI RECOMMENDATION
                            </span>

                            <h3>
                                Recommended next step
                            </h3>

                        </div>

                    </div>

                    <p>
                        {data.recommendation}
                    </p>

                </div>
            )}

        </div>
    );
}


// ============================================================
// HISTORY PAGE
// ============================================================

function History() {

    const [history, setHistory] = useState([]);

    const [selectedConversation, setSelectedConversation] =
        useState(null);

    const [loading, setLoading] = useState(true);

    const [detailLoading, setDetailLoading] =
        useState(false);


    // ========================================================
    // LOAD HISTORY
    // ========================================================

    useEffect(() => {

        loadHistory();

    }, []);


    const loadHistory = async () => {

        try {

            setLoading(true);

            const data = await getHistory();

            setHistory(data);

        } catch (error) {

            console.error(
                "Failed to load history:",
                error
            );

        } finally {

            setLoading(false);

        }
    };


    // ========================================================
    // OPEN CONVERSATION
    // ========================================================

    const openConversation = async (historyId) => {

        try {

            setDetailLoading(true);

            const data =
                await getHistoryById(historyId);

            setSelectedConversation(data);

        } catch (error) {

            console.error(
                "Failed to load conversation:",
                error
            );

        } finally {

            setDetailLoading(false);

        }
    };


    // ========================================================
    // FORMAT DATE
    // ========================================================

    const formatDate = (date) => {

        if (!date) {
            return "";
        }

        return new Date(date).toLocaleString(
            "en-IN",
            {
                day: "2-digit",
                month: "short",
                year: "numeric",
                hour: "2-digit",
                minute: "2-digit",
            }
        );
    };


    // ========================================================
    // LOADING
    // ========================================================

    if (loading) {

        return (
            <>
                <Header />

                <section className="history-section">

                    <div className="history-loading">

                        <div className="history-spinner"></div>

                        <p>
                            Loading your conversations...
                        </p>

                    </div>

                </section>
            </>
        );
    }


    // ========================================================
    // UI
    // ========================================================

    return (
        <>

            <Header />

            <section className="history-section">

                {/* ==================================================
                    PAGE HEADER
                ================================================== */}

                <div className="history-heading">

                    <div>

                        <span className="eyebrow">
                            CONVERSATION HISTORY
                        </span>

                        <h1>
                            Your previous AI sessions
                        </h1>

                        <p>
                            View your previous relocation
                            questions and recommendations.
                        </p>

                    </div>


                    <div className="history-count">

                        <strong>
                            {history.length}
                        </strong>

                        <span>
                            Sessions
                        </span>

                    </div>

                </div>


                {/* ==================================================
                    EMPTY STATE
                ================================================== */}

                {history.length === 0 && (

                    <div className="history-empty">

                        <div className="history-empty-icon">
                            ✦
                        </div>

                        <h3>
                            No conversations yet
                        </h3>

                        <p>
                            Your completed AI relocation
                            sessions will appear here.
                        </p>

                    </div>
                )}


                {/* ==================================================
                    HISTORY CONTENT
                ================================================== */}

                {history.length > 0 && (

                    <div className="history-layout">


                        {/* ==================================================
                            LEFT — CONVERSATION LIST
                        ================================================== */}

                        <div className="history-list">

                            {history.map((item) => (

                                <button
                                    key={item.id}
                                    className={
                                        `history-card ${
                                            selectedConversation?.id === item.id
                                                ? "selected"
                                                : ""
                                        }`
                                    }
                                    onClick={() =>
                                        openConversation(
                                            item.id
                                        )
                                    }
                                >

                                    <div className="history-card-top">

                                        <div className="history-card-icon">
                                            ✦
                                        </div>

                                        <span className="history-date">
                                            {formatDate(
                                                item.created_at
                                            )}
                                        </span>

                                    </div>


                                    <h3>
                                        {item.user_query}
                                    </h3>


                                    <div className="history-card-bottom">

                                        <span className="history-agent-count">

                                            {item.selected_agents?.length || 0}

                                            {" "}
                                            agents

                                        </span>

                                        <span className="history-status">
                                            ✓ Completed
                                        </span>

                                    </div>

                                </button>

                            ))}

                        </div>


                        {/* ==================================================
                            RIGHT — DETAIL
                        ================================================== */}

                        <div className="history-detail">

                            {detailLoading && (

                                <div className="history-loading">

                                    <div className="history-spinner"></div>

                                    <p>
                                        Loading conversation...
                                    </p>

                                </div>
                            )}


                            {!detailLoading &&
                                !selectedConversation && (

                                    <div className="history-detail-empty">

                                        <div className="history-detail-empty-icon">
                                            ✦
                                        </div>

                                        <h3>
                                            Select a conversation
                                        </h3>

                                        <p>
                                            Choose a previous session
                                            to view the complete
                                            recommendation.
                                        </p>

                                    </div>
                                )
                            }


                            {!detailLoading &&
                                selectedConversation && (

                                    <div className="conversation-detail">


                                        {/* ==================================================
                                            USER QUESTION
                                        ================================================== */}

                                        <div className="conversation-query">

                                            <span className="eyebrow">
                                                USER QUESTION
                                            </span>

                                            <div className="user-query-card">

                                                <div className="query-icon">
                                                    ?
                                                </div>

                                                <p>
                                                    {
                                                        selectedConversation.user_query
                                                    }
                                                </p>

                                            </div>

                                        </div>


                                        {/* ==================================================
                                            AGENTS
                                        ================================================== */}

                                        <div className="detail-section">

                                            <div className="detail-section-heading">

                                                <h3>
                                                    Agents used
                                                </h3>

                                                <span>
                                                    {
                                                        selectedConversation
                                                            .selected_agents
                                                            ?.length || 0
                                                    }
                                                </span>

                                            </div>


                                            <div className="agent-tags">

                                                {selectedConversation.selected_agents?.map(
                                                    (
                                                        agent,
                                                        index
                                                    ) => (

                                                        <span
                                                            key={index}
                                                            className="agent-tag"
                                                        >
                                                            <span>
                                                                ✦
                                                            </span>

                                                            {
                                                                formatAgentName(
                                                                    agent
                                                                )
                                                            }

                                                        </span>

                                                    )
                                                )}

                                            </div>

                                        </div>


                                        {/* ==================================================
                                            AI RESPONSE
                                        ================================================== */}

                                        {selectedConversation.final_response && (

                                            <div className="detail-section">

                                                <div className="detail-section-heading">

                                                    <h3>
                                                        AI Recommendation
                                                    </h3>

                                                    <span className="approved-badge">
                                                        ✓ Completed
                                                    </span>

                                                </div>


                                                <StructuredHistoryResponse
                                                    data={
                                                        selectedConversation
                                                            .final_response
                                                    }
                                                />

                                            </div>
                                        )}


                                        {/* ==================================================
                                            CREATED
                                        ================================================== */}

                                        <div className="conversation-meta">

                                            <span>
                                                Created
                                            </span>

                                            <strong>
                                                {
                                                    formatDate(
                                                        selectedConversation.created_at
                                                    )
                                                }
                                            </strong>

                                        </div>

                                    </div>
                                )
                            }

                        </div>

                    </div>
                )}

            </section>

        </>
    );
}


export default History;