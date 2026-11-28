import type { CSSProperties } from "react";
import "./mocks.css";

const schemes = [
  {
    name: "Warm Scholar",
    number: "01",
    description: "Balanced and traditional",
    red: "#704D50",
    redDeep: "#4B3436",
    pistachio: "#93C572",
    pistachioDeep: "#58764A",
    buff: "#DCCCA3",
    soft: "#F7F1E3",
    cream: "#FBF7ED",
    ink: "#342C2A",
  },
  {
    name: "Botanical Archive",
    number: "02",
    description: "Softer and more botanical",
    red: "#A45A52",
    redDeep: "#70403A",
    pistachio: "#AECB90",
    pistachioDeep: "#52684C",
    buff: "#D5B68A",
    soft: "#F1E9D5",
    cream: "#FAF8F1",
    ink: "#33372D",
  },
  {
    name: "Antique Game Table",
    number: "03",
    description: "Richest and most dramatic",
    red: "#6F3D46",
    redDeep: "#502932",
    pistachio: "#B7C99B",
    pistachioDeep: "#627050",
    buff: "#C79A63",
    soft: "#EFE1C6",
    cream: "#F4E9D3",
    ink: "#2F3028",
  },
  {
    name: "MTG Five-Color",
    number: "04",
    description: "The complete mana palette",
    red: "#FABA9F",
    redDeep: "#9B4D3A",
    pistachio: "#ABDDBD",
    pistachioDeep: "#4D735A",
    buff: "#BAE7FB",
    soft: "#FEFDDF",
    cream: "#FEFDDF",
    ink: "#3F3A38",
  },
] as const;

function PaletteMock({ scheme }: { scheme: (typeof schemes)[number] }) {
  const style = {
    "--mock-red": scheme.red,
    "--mock-red-deep": scheme.redDeep,
    "--mock-pistachio": scheme.pistachio,
    "--mock-pistachio-deep": scheme.pistachioDeep,
    "--mock-buff": scheme.buff,
    "--mock-soft": scheme.soft,
    "--mock-cream": scheme.cream,
    "--mock-ink": scheme.ink,
  } as CSSProperties;

  return (
    <article
      className={`palette-card ${scheme.number === "04" ? "five-color" : ""}`}
      style={style}
    >
      <header className="palette-heading">
        <div>
          <p className="palette-number">Scheme {scheme.number}</p>
          <h2>{scheme.name}</h2>
        </div>
        <span className="palette-description">{scheme.description}</span>
      </header>

      <div className="mock-app">
        <div className="mock-header">
          <div className="mock-brand">
            <span className="mock-mark" aria-hidden="true">A</span>
            <div>
              <strong>MTG Judge AI</strong>
              <small>Rules research</small>
            </div>
          </div>
          <span className="mock-status">
            <i aria-hidden="true" />
            Active
          </span>
        </div>

        <div className="mock-body">
          <p className="mock-eyebrow">Rules &amp; interactions</p>
          <h3>Rules Assistant</h3>
          <p className="mock-intro">Explore card interactions and in-game scenarios.</p>

          <section className="mock-conversation" aria-label="Conversation preview">
            <header>
              <strong>Conversation</strong>
              <span>New session</span>
            </header>
            <div className="mock-empty">
              <span aria-hidden="true">?</span>
              <div>
                <strong>No questions yet</strong>
                <p>Ask about a rule or game state.</p>
              </div>
            </div>
            <footer>
              <span>Your question</span>
              <div className="mock-question">Questions are not available yet</div>
              <button type="button" disabled>Send question</button>
            </footer>
          </section>
        </div>
      </div>

      {scheme.number === "04" ? (
        <div className="swatches" aria-label={`${scheme.name} color palette`}>
          <span style={{ background: "#FEFDDF" }}><b>W · White</b><small>#FEFDDF</small></span>
          <span style={{ background: "#BAE7FB" }}><b>U · Blue</b><small>#BAE7FB</small></span>
          <span style={{ background: "#D7D0CD" }}><b>B · Black</b><small>#D7D0CD</small></span>
          <span style={{ background: "#FABA9F" }}><b>R · Red</b><small>#FABA9F</small></span>
          <span style={{ background: "#ABDDBD" }}><b>G · Green</b><small>#ABDDBD</small></span>
        </div>
      ) : (
        <div className="swatches" aria-label={`${scheme.name} color palette`}>
          <span style={{ background: scheme.red }}><b>Etruscan Red</b><small>{scheme.red}</small></span>
          <span style={{ background: scheme.pistachio }}><b>Pistachio</b><small>{scheme.pistachio}</small></span>
          <span style={{ background: scheme.buff }}><b>Cinnamon Buff</b><small>{scheme.buff}</small></span>
        </div>
      )}
    </article>
  );
}

export default function MocksPage() {
  return (
    <main className="mock-page">
      <div className="mock-page-heading">
        <p>MTG Judge AI</p>
        <h1>Color scheme comparison</h1>
      </div>
      <div className="palette-grid">
        {schemes.map((scheme) => (
          <PaletteMock key={scheme.number} scheme={scheme} />
        ))}
      </div>
    </main>
  );
}
