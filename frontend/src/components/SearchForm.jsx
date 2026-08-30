import React, { useState } from "react";

function SearchForm({ onSubmit, loading }) {
    const [query, setQuery] = useState("");

    const handleSubmit = (e) => {
        e.preventDefault();

        if (!query.trim()) {
            return;
        }

        onSubmit({
            user_query: query.trim(),
            user_id: `web-${Date.now()}`,
        });
    };

    return (
        <section className="search-section">

            <div className="section-heading">
                <div>
                    <span className="eyebrow">
                        AI-POWERED PLANNING
                    </span>

                    <h1>
                        Find the best city
                        <br />
                        <span>for your next move.</span>
                    </h1>

                    <p>
                        Tell our AI agents what you need.
                        They'll analyze the relevant information
                        and build a personalized recommendation.
                    </p>
                </div>
            </div>


            <form
                className="search-form"
                onSubmit={handleSubmit}
            >

                <div className="form-group query-group">

                    <label>
                        What would you like to know?
                    </label>

                    <div className="input-wrapper query-input-wrapper">

                        <span className="query-icon">
                            ✦
                        </span>

                        <input
                            type="text"
                            name="user_query"
                            value={query}
                            onChange={(e) =>
                                setQuery(e.target.value)
                            }
                            placeholder="e.g. What's the current weather and forecast in Pune?"
                            required
                            autoComplete="off"
                        />

                    </div>

                    <small>
                        Ask anything about relocation, weather,
                        housing, cost, commute or lifestyle.
                    </small>

                </div>


                <button
                    type="submit"
                    className="recommend-button"
                    disabled={loading || !query.trim()}
                >

                    {loading ? (
                        <>
                            <span className="button-spinner"></span>
                            AI Agents Working...
                        </>
                    ) : (
                        <>
                            ✦ Ask AI
                            <span>→</span>
                        </>
                    )}

                </button>

            </form>

        </section>
    );
}

export default SearchForm;