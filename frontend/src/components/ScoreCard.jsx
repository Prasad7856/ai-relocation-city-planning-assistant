import React from "react";

function ScoreCard({ title, score, icon, description }) {

    const getScoreLabel = () => {
        if (score >= 90) return "Excellent";
        if (score >= 75) return "Very Good";
        if (score >= 60) return "Good";
        if (score >= 40) return "Average";
        return "Low";
    };

    return (
        <div className="score-card">

            <div className="score-card-header">
                <div className="score-icon">
                    {icon}
                </div>

                <div>
                    <h4>{title}</h4>

                    {description && (
                        <span>{description}</span>
                    )}
                </div>
            </div>

            <div className="score-value">
                <strong>{score}</strong>
                <span>/100</span>
            </div>

            <div className="progress-bar">
                <div
                    className="progress-fill"
                    style={{
                        width: `${Math.min(score, 100)}%`,
                    }}
                ></div>
            </div>

            <div className="score-footer">
                <span>{getScoreLabel()}</span>
                <span>{score}%</span>
            </div>

        </div>
    );
}

export default ScoreCard;