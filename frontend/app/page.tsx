"use client";

import { useEffect, useState } from "react";

type Profile = Record<string, any>;
type Recommendation = { scheme: Profile; evaluation: any };

async function api(path: string, options: RequestInit = {}) {
  const token = localStorage.getItem("agri_token");
  const headers: Record<string, string> = { "Content-Type": "application/json", ...(options.headers as any) };
  if (token) headers.Authorization = `Bearer ${token}`;
  const response = await fetch(`/api${path}`, { ...options, headers });
  const data = await response.json();
  if (!response.ok) throw new Error(data.detail || "Request failed");
  return data;
}

export default function Home() {
  const [token, setToken] = useState("");
  const [mode, setMode] = useState<"login" | "register">("login");
  const [tab, setTab] = useState("overview");
  const [profile, setProfile] = useState<Profile | null>(null);
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [schemes, setSchemes] = useState<Profile[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    const saved = localStorage.getItem("agri_token");
    if (saved) {
      setToken(saved);
      api("/profile").then(setProfile).catch(() => {
        localStorage.removeItem("agri_token");
        setToken("");
      });
    }
  }, []);

  async function submitAuth(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    const form = new FormData(event.currentTarget);
    const payload: Profile = {
      email: form.get("email"),
      password: form.get("password"),
    };
    if (mode === "register") payload.full_name = form.get("full_name");
    try {
      const data = await api(`/auth/${mode}`, { method: "POST", body: JSON.stringify(payload) });
      localStorage.setItem("agri_token", data.token);
      setToken(data.token);
      setProfile(data.user);
    } catch (e: any) { setError(e.message); }
  }

  async function logout() {
    await api("/auth/logout", { method: "POST" }).catch(() => null);
    localStorage.removeItem("agri_token");
    setToken("");
    setProfile(null);
  }

  async function loadRecommendations() {
    setError("");
    try { setRecommendations(await api("/recommendations/run", { method: "POST" })); }
    catch (e: any) { setError(e.message); }
  }

  async function loadSchemes() {
    try { setSchemes(await api("/schemes")); }
    catch (e: any) { setError(e.message); }
  }

  async function saveProfile(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    const form = new FormData(event.currentTarget);
    const payload: Profile = {};
    for (const key of ["full_name","state","district","village","preferred_language","farming_category","irrigation","landholding_acres","crops"]) {
      const value = form.get(key);
      if (value !== null && value !== "") payload[key] = key === "landholding_acres" ? Number(value) : key === "crops" ? String(value).split(",").map(v => v.trim()).filter(Boolean) : value;
    }
    try { setProfile(await api("/profile", { method: "PUT", body: JSON.stringify(payload) })); }
    catch (e: any) { setError(e.message); }
  }

  useEffect(() => {
    if (token && tab === "schemes") loadSchemes();
  }, [tab, token]);

  if (!token) {
    return <main className="shell"><nav className="nav"><div className="brand">Agri<span>Ready</span></div></nav>
      <section className="card auth">
        <h1>{mode === "login" ? "Welcome back" : "Create your farmer account"}</h1>
        <p className="muted">Check potential agricultural scheme matches using your profile.</p>
        <form onSubmit={submitAuth}>
          {mode === "register" && <label className="field">Full name<input name="full_name" required /></label>}
          <label className="field">Email<input name="email" type="email" required /></label>
          <label className="field">Password<input name="password" type="password" minLength={8} required /></label>
          {error && <p className="auth-error">{error}</p>}
          <button className="btn secondary" type="submit">{mode === "login" ? "Log in" : "Register"}</button>
        </form>
        <p><button className="btn" type="button" onClick={() => setMode(mode === "login" ? "register" : "login")}>
          {mode === "login" ? "New here? Register" : "Already registered? Log in"}
        </button></p>
      </section>
    </main>;
  }

  return (
    <main className="shell">
      <nav className="nav">
        <div className="brand">Agri<span>Ready</span></div>
        <div className="nav-actions"><button onClick={() => setTab("profile")}>My profile</button><button onClick={logout}>Log out</button></div>
      </nav>
      <section className="hero">
        <h1>Find agricultural schemes that fit your needs.</h1>
        <p>Compare your profile against structured, administrator-managed scheme information with transparent condition-level results.</p>
        <div className="tabs">
          {["overview","profile","schemes","recommendations"].map((item) => <button key={item} className={tab === item ? "active" : ""} onClick={() => setTab(item)}>{item[0].toUpperCase()+item.slice(1)}</button>)}
        </div>
        {error && <p className="auth-error">{error}</p>}
        {tab === "overview" && <div className="grid">
          <div className="card"><h3>Build your profile</h3><p className="muted">Add location, farming category, landholding and crops for more useful matching.</p><button className="btn secondary" onClick={() => setTab("profile")}>Open profile</button></div>
          <div className="card"><h3>Explore schemes</h3><p className="muted">Review categories, requirements, documents and official sources.</p><button className="btn secondary" onClick={() => setTab("schemes")}>Browse schemes</button></div>
          <div className="card"><h3>Run eligibility check</h3><p className="muted">Receive explainable outcomes for every applicable scheme.</p><button className="btn primary" onClick={() => { setTab("recommendations"); loadRecommendations(); }}>Check eligibility</button></div>
        </div>}
        {tab === "profile" && profile && <form className="card" onSubmit={saveProfile}>
          <h2>Farmer profile</h2>
          <div className="form-grid">
            {[
              ["full_name","Full name","text",profile.full_name],["state","State","text",profile.state],["district","District","text",profile.district],
              ["village","Village","text",profile.village],["preferred_language","Preferred language","text",profile.preferred_language],
              ["farming_category","Farming category","text",profile.farming_category],["landholding_acres","Landholding (acres)","number",profile.landholding_acres],
              ["irrigation","Irrigation","text",profile.irrigation],["crops","Crops (comma separated)","text",(profile.crops || []).join(",")],
            ].map(([name,label,type,value]) => <label className="field" key={String(name)}>{String(label)}<input name={String(name)} type={String(type)} defaultValue={value == null ? "" : String(value)} /></label>)}
          </div>
          <button className="btn primary" style={{marginTop:16}} type="submit">Save profile</button>
        </form>}
        {tab === "schemes" && <div className="grid">{schemes.map((scheme) => <article className="card" key={scheme.id}>
          <span className="status eligible">{scheme.category}</span><h3>{scheme.name}</h3><p className="muted">{scheme.description}</p>
          <p><strong>Required documents</strong><br />{(scheme.required_documents || []).join(", ") || "Not specified"}</p>
          {scheme.official_source_url && <a href={scheme.official_source_url} target="_blank">Official source</a>}
        </article>)}</div>}
        {tab === "recommendations" && <div>
          <button className="btn primary" onClick={loadRecommendations}>Run eligibility check</button>
          <div className="grid">{recommendations.map(({scheme,evaluation}) => <article className="card" key={scheme.id}>
            <span className={`status ${evaluation.status === "POTENTIALLY ELIGIBLE" ? "eligible" : evaluation.status === "MORE INFORMATION REQUIRED" ? "more" : "no-match"}`}>{evaluation.status}</span>
            <h3>{scheme.name}</h3>
            {(evaluation.conditions || []).map((condition: any) => <div className="condition" key={condition.field}><strong>{condition.label}</strong><br /><span className="muted">{condition.explanation}</span></div>)}
            <p className="footer-note">{evaluation.disclaimer}</p>
            {evaluation.official_application_url && <a href={evaluation.official_application_url} target="_blank">Official application link</a>}
          </article>)}</div>
        </div>}
      </section>
    </main>
  );
}
