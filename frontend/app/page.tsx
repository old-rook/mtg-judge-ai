export default function Home() {
  return (
    <div className="app-shell">
      <header className="site-header">
        <div className="header-inner">
          <div className="brand">
            <span className="brand-mark" aria-hidden="true">
              <svg viewBox="0 0 24 24" role="presentation">
                <path d="M12 2.5 20 7v10l-8 4.5L4 17V7l8-4.5Z" />
                <path d="m8.5 14.5 3.5-7 3.5 7M9.8 12h4.4" />
              </svg>
            </span>
            <div>
              <p className="brand-name">MTG Judge AI</p>
              <p className="brand-subtitle">Unofficial rules research assistant</p>
            </div>
          </div>
          <span className="status-badge">
            <span className="status-dot" aria-hidden="true" />
            In development
          </span>
        </div>
      </header>

      <main className="main-content">
        <div className="intro">
          <p className="eyebrow">Rules &amp; interactions</p>
          <h1>Rules Assistant</h1>
          <p className="intro-copy">
            A space for exploring Magic: The Gathering rules and card
            interactions.
          </p>
        </div>

        <section
          aria-labelledby="conversation-title"
          className="conversation"
        >
          <div className="conversation-header">
            <h2 id="conversation-title">
              Conversation
            </h2>
            <span className="session-label">New session</span>
          </div>
          <div className="empty-state">
            <span className="empty-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" role="presentation">
                <path d="M5 4.5h14v11H9l-4 4v-15Z" />
                <path d="M8.5 8.5h7M8.5 12h4.5" />
              </svg>
            </span>
            <div>
              <p className="empty-title">No questions yet</p>
              <p className="empty-copy">
                Ask about a rule, a card interaction, or an in-game scenario.
              </p>
            </div>
          </div>
          <form
            className="question-form"
            aria-labelledby="question-label"
            method="POST"
            action="#"
          >
            <div className="field">
              <label id="question-label" htmlFor="question">
                Your question
              </label>
              <textarea
                id="question"
                name="question"
                disabled
                rows={3}
                enterKeyHint="send"
                placeholder="Questions are not available yet"
              />
              <div className="form-footer">
                <p className="form-note" aria-live="polite">
                  Chat functionality is coming soon.
                </p>
                <button type="button" disabled>
                  Send question
                  <svg viewBox="0 0 20 20" aria-hidden="true">
                    <path d="m4 10 12-6-4.5 12-2.1-4.2L4 10Z" />
                  </svg>
                </button>
              </div>
            </div>
          </form>
        </section>
      </main>
      <footer className="site-footer">
        Unofficial and not affiliated with Wizards of the Coast.
      </footer>
    </div>
  );
}
