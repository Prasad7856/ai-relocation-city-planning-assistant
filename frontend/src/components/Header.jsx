import React from "react";
import { NavLink } from "react-router-dom";

import "../App.css";

function Header() {
    return (
        <header className="header">

            {/* LOGO */}
            <div className="logo-section">

                <div className="brand-mark">
                    <span>✦</span>
                </div>

                <div className="brand-content">

                    <div className="brand-name">
                        Reloca<span>AI</span>
                    </div>

                    <div className="brand-tagline">
                        Intelligent Relocation
                    </div>

                </div>

            </div>


            {/* NAVIGATION */}
            <nav className="nav-links">

                <NavLink
                    to="/"
                    end
                    className={({ isActive }) =>
                        isActive ? "active" : ""
                    }
                >
                    Dashboard
                </NavLink>

                <NavLink
                    to="/history"
                    className={({ isActive }) =>
                        isActive ? "active" : ""
                    }
                >
                    History
                </NavLink>

            </nav>


            {/* STATUS */}
            <div className="header-status">

                <span className="status-dot"></span>

                <span>
                    AI Online
                </span>

            </div>

        </header>
    );
}

export default Header;