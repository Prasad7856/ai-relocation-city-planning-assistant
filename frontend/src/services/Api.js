import axios from "axios";

const API = axios.create({
    baseURL: "http://127.0.0.1:8000/api",
    headers: {
        "Content-Type": "application/json",
    },
});

export const getRecommendation = async (data) => {
    const response = await API.post("/recommend", data);
    return response.data;
};

export const approveRecommendation = async (
    threadId,
    approved,
    feedback = ""
) => {

    const response = await API.post(
        "/approve",
        {
            thread_id: threadId,
            approved,
            feedback,
        }
    );

    return response.data;
};



// ============================================================
// HISTORY
// ============================================================

export const getHistory = async () => {

    const response = await API.get(
        "/history"
    );

    return response.data;
};


// ============================================================
// HISTORY DETAIL
// ============================================================

export const getHistoryById = async (
    historyId
) => {

    const response = await API.get(
        `/history/${historyId}`
    );

    return response.data;
};