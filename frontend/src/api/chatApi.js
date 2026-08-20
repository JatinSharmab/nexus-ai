import client from "./client";

export const sendMessage = async (message, sessionId) => {
  const res = await client.post("/chat", {
    message,
    session_id: sessionId,
  });
  return res.data;
};

export const getHistory = async (sessionId) => {
  const res = await client.get(`/history/${sessionId}`);
  return res.data;
};

export const resetHistory = async (sessionId) => {
  await client.delete(`/history/${sessionId}`);
};

export const getSessions = async () => {
  const res = await client.get("/sessions");
  return res.data;
};
