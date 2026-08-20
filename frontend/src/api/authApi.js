import client from "./client";

export const registerRequest = async (name, email, password) => {
  const res = await client.post("/auth/register", { name, email, password });
  return res.data;
};

export const loginRequest = async (email, password) => {
  const res = await client.post("/auth/login", { email, password });
  return res.data;
};

export const getMe = async () => {
  const res = await client.get("/auth/me");
  return res.data;
};
