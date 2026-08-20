import { render, screen } from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import ChatSidebar from "./components/ChatSidebar";

test("shows empty history state and new chat action", () => {
  render(
    <MemoryRouter>
      <ChatSidebar
        sessions={[]}
        activeSession={null}
        onSelect={() => {}}
        onNewChat={() => {}}
        onDelete={() => {}}
        open
      />
    </MemoryRouter>
  );

  expect(screen.getByText(/No saved conversations yet/i)).toBeInTheDocument();
  expect(screen.getByText(/\+ New Chat/i)).toBeInTheDocument();
});
