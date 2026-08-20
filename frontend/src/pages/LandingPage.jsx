import { useNavigate } from "react-router-dom";
import "../styles/landing.css";

export default function LandingPage() {
  const navigate = useNavigate();

  return (
    <div className="landing-container">
      <video
        autoPlay
        loop
        muted
        playsInline
        className="background-video"
        src="/background2.mp4"
      />
      <section className="hero">
        <p className="eyebrow">Local RAG • Ollama • FAISS</p>
        <h1>
          Telecom support, grounded in your documents, powered by{" "}
          <span className="coloured-text">NexusAI</span>
        </h1>
        <p>
          Ask questions against your PDF knowledge base. NexusAI retrieves
          relevant passages, generates answers with a local Ollama model, and
          cites the source pages so you can verify every reply.
        </p>
        <div className="hero-actions">
          <button type="button" onClick={() => navigate("/chat")}>
            Open the assistant
          </button>
          <button
            type="button"
            className="secondary"
            onClick={() => navigate("/register")}
          >
            Create an account
          </button>
        </div>
      </section>
    </div>
  );
}
