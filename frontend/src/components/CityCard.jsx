import React from "react";

function CityCard({ city, score, description, rank = 1 }) {
    return (
        <div className="city-card">

            <div className="city-rank">
                #{rank}
            </div>

            <div className="city-content">
                <div className="city-top">
                    <div>
                        <span className="recommended-label">
                            TOP RECOMMENDATION
                        </span>

                        <h2>{city}</h2>
                    </div>

                    <div className="match-score">
                        <strong>{score}%</strong>
                        <span>Match</span>
                    </div>
                </div>

                <p className="city-description">
                    {description}
                </p>

                <div className="city-footer">
                    <span>✦ AI Recommended</span>

                    <button>
                        View Details →
                    </button>
                </div>
            </div>
        </div>
    );
}

export default CityCard;