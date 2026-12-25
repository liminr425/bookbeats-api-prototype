import { useEffect, useState } from "react";
import { call } from "./api.js";
import Space from "./Space.jsx";

const COLORS = {
  dark: "#2d2a3e", tense: "#a3263a", dreamy: "#6d5bd0", nostalgic: "#b0632b", calm: "#1f7a72",
  uplifting: "#c28a00", romantic: "#c0437a", mysterious: "#24508f", energetic: "#d2491e",
};
const colorOf = (mood) => COLORS[mood] ?? "#6d5bd0";
const spotify = (s) => s.url || `https://open.spotify.com/search/${encodeURIComponent(`${s.title} ${s.artist}`)}`;

export default function App() {
  // Who is logged in and which screen is open
  const [token, setToken] = useState(localStorage.getItem("bb_token") || "");
  const [user, setUser] = useState(null);
  const [tab, setTab] = useState("create");
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState(false);
  // Login form
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  // Create screen
  const [query, setQuery] = useState("");
  const [books, setBooks] = useState([]);
  const [book, setBook] = useState(null);
  const [description, setDescription] = useState("");
  const [intensity, setIntensity] = useState(55);
  const [selectedMood, setSelectedMood] = useState("dreamy");
  const [result, setResult] = useState(null);
  // Library screen
  const [saved, setSaved] = useState([]);
  const [opened, setOpened] = useState(null);

  const mood = result?.mood ?? opened?.mood ?? selectedMood;
  const notify = (text) => { setNotice(text); setTimeout(() => setNotice(""), 4000); };

  // Run an API action with the busy flag and error message handled in one place
  async function run(action) {
    setBusy(true);
    try { await action(); } catch (e) { notify(e.message); } finally { setBusy(false); }
  }

  useEffect(() => {
    if (!token) return;
    call("/auth/me", { token }).then(setUser).catch(logout);
  }, [token]);

  useEffect(() => {
    if (user && tab === "library") run(async () => setSaved(await call("/playlists?perPage=50", { token })));
  }, [tab, user]);

  // Leyla's backend returns the token as data.access_token
  const authenticate = (e) => {
    e.preventDefault();
    run(async () => {
      const data = await call(`/auth/${mode}`, { method: "POST", body: { email, password } });
      localStorage.setItem("bb_token", data.access_token);
      setToken(data.access_token);
      setUser(data.user);
    });
  };

  function logout() {
    localStorage.removeItem("bb_token");
    setToken(""); setUser(null); setResult(null); setTab("create");
  }

  const searchBooks = (e) => {
    e.preventDefault();
    run(async () => {
      const found = await call(`/books/search?q=${encodeURIComponent(query)}`, {
  token,
});
  const results = found.books || [];
      setBooks(results);
      if (!results.length) notify("No book found. Paste its description instead.");
    });
  };

  const generate = () => run(async () => {
    const bookTitle = book?.title || query.trim();
    const playlistTitle = `${bookTitle} soundtrack`;
    const data = await call("/playlists/generate", {
      method: "POST",
      token,
      body: {
        title: playlistTitle,
        bookTitle,
        bookAuthor: book?.authors?.[0] || null,
        bookDescription: description || book?.description || null,
        mood: selectedMood,
        intensity
      }
    });
    // The API creates and saves the playlist during generation.
    setResult({ ...data, rationale: data.aiExplanation });
    notify("Your soundtrack was generated and saved to your library.");
  });

  const removeSong = (i) => run(async () => {
    const songs = result.songs.filter((_, n) => n !== i);
    const updated = await call(`/playlists/${result.id}`, {
      method: "PUT",
      token,
      body: {
        title: result.title,
        bookTitle: result.bookTitle,
        bookAuthor: result.bookAuthor || null,
        mood: result.mood,
        intensity: result.intensity,
        songs
      }
    });
    setResult({ ...result, ...updated });
    notify("Playlist updated.");
  });

  const remove = (id) => run(async () => {
    await call(`/playlists/${id}`, { method: "DELETE", token });
    setSaved(saved.filter((p) => p.id !== id));
    setOpened(null);
  });



  const songRows = (songs, editable) => songs.map((s, i) => (
    <li key={i} className="song">
      <span className="num">{i + 1}</span>
      <span className="grow"><b>{s.title}</b><small>{s.artist}</small></span>
      <a href={spotify(s)} target="_blank" rel="noreferrer">Spotify</a>
      {editable && result.songs.length > 1 && <button aria-label={`Remove ${s.title}`} onClick={() => removeSong(i)}>✕</button>}
    </li>
  ));

  return (
    <div className="app" style={{ "--mood": colorOf(mood) }}>
      <Space />
      <header className="nav">
        <b className="logo">BookBeats</b>
        <nav>
          <button className={tab === "create" ? "on" : ""} onClick={() => setTab("create")}>Create</button>
          {user && <button className={tab === "library" ? "on" : ""} onClick={() => setTab("library")}>Library</button>}
          {user && <button onClick={logout}>Log out</button>}
        </nav>
      </header>

      <main>
        {tab === "create" && (<>
          <section className="hero">
            <h1>A soundtrack<br />for every book</h1>
            <div className="deck"><div className="vinyl"><span>{result?.bookTitle ?? "BookBeats"}</span></div></div>
            <p>Scroll to begin.</p>
          </section>

          {!user ? (
            <form className="panel narrow" onSubmit={authenticate}>
              <h2>{mode === "login" ? "Log in" : "Create an account"}</h2>
              <input type="email" required placeholder="Email" aria-label="Email" value={email} onChange={(e) => setEmail(e.target.value)} />
              <input type="password" required minLength={mode === "register" ? 8 : 1} placeholder="Password (8+ characters)" aria-label="Password" value={password} onChange={(e) => setPassword(e.target.value)} />
              <button className="btn" disabled={busy}>{mode === "login" ? "Log in" : "Register"}</button>
              <button type="button" className="link" onClick={() => setMode(mode === "login" ? "register" : "login")}>
                {mode === "login" ? "No account yet? Register" : "Have an account? Log in"}
              </button>
            </form>
          ) : (
            <section className="panel">
              <h2>Find your book</h2>
              <form className="row" onSubmit={searchBooks}>
                <input required minLength={2} placeholder="The Night Circus" aria-label="Book title" value={query} onChange={(e) => { setQuery(e.target.value); setBook(null); }} />
                <button className="btn" disabled={busy}>Search</button>
              </form>
              <div className="books">
                {books.map((b) => (
                  <button key={b.id} className={`book ${book?.id === b.id ? "on" : ""}`} onClick={() => { setBook(b); setDescription(b.description || ""); }}>
                    {b.thumbnail ? <img src={b.thumbnail} alt="" /> : <span className="noimg" />}
                    <small>{b.title}</small>
                  </button>
                ))}
              </div>
              <label className="field">Description (optional, or paste your own if the book was not found)
                <textarea rows={3} value={description} onChange={(e) => setDescription(e.target.value)} />
              </label>
              <label className="field">
                Soundtrack mood

                <select
                  value={selectedMood}
                  onChange={(e) => setSelectedMood(e.target.value)}>
                  <option value="dark">Dark</option>
                  <option value="tense">Tense</option>
                  <option value="dreamy">Dreamy</option>
                  <option value="nostalgic">Nostalgic</option>
                  <option value="calm">Calm</option>
                  <option value="uplifting">Uplifting</option>
                  <option value="romantic">Romantic</option>
                  <option value="mysterious">Mysterious</option>
                  <option value="energetic">Energetic</option>
               </select>
             </label>
              <label className="field">Intensity: {intensity}
                <input type="range" min="0" max="100" value={intensity} onChange={(e) => setIntensity(Number(e.target.value))} />
              </label>
              <button className="btn wide" disabled={busy || (!book && query.trim().length < 2)} onClick={generate}>
                {busy ? "Working…" : "Generate soundtrack"}
              </button>
            </section>
          )}

          {result && (
            <section className="panel">
              <h2>{result.bookTitle}</h2>
              <p className="muted">{result.mood} · intensity {result.intensity}/100</p>
              <p>{result.aiExplanation || result.rationale}</p>
              <ul className="songs">{songRows(result.songs, true)}</ul>
              <p className="muted">Saved to your library as “{result.title}”.</p>
            </section>
          )}
        </>)}

        {tab === "library" && (
          <section className="page">
            <h1>Your library</h1>
            {!saved.length && <p className="muted">Nothing saved yet. Create a soundtrack first.</p>}
            <div className="grid">
              {saved.map((p) => (
                <button key={p.id} className="card" style={{ "--tile": colorOf(p.mood) }} onClick={() => setOpened(p)}>
                  <b>{p.bookTitle}</b><small>{p.title} · {p.mood}</small>
                </button>
              ))}
            </div>
            {opened && (
              <div className="panel">
                <h2>{opened.title}</h2>
                <ul className="songs">{songRows(opened.songs, false)}</ul>
                <button className="btn" disabled={busy} onClick={() => remove(opened.id)}>Delete playlist</button>
              </div>
            )}
          </section>
        )}


      </main>
      {notice && <div className="toast" role="status">{notice}</div>}
    </div>
  );
}