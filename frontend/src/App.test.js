import { render, screen } from "@testing-library/react";
import App from "./App";

test("renders NexusAI branding on the landing page", () => {
  render(<App />);
  expect(screen.getAllByText(/NexusAI/i).length).toBeGreaterThan(0);
  expect(screen.getByText(/Open the assistant/i)).toBeInTheDocument();
});
