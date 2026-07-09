import React, { useState, useEffect, useRef } from 'react';
import { BrowserRouter, Routes, Route, Link, useNavigate } from 'react-router-dom';
import { ChevronUp, ShieldCheck, CopyX, BrainCircuit, MessageSquareText, UploadCloud, FileText, AlertCircle } from 'lucide-react';

const Navbar = () => {
  const [isOpen, setIsOpen] = useState(false);

  useEffect(() => {
    const handleResize = () => {
      if (window.innerWidth >= 1200 && isOpen) setIsOpen(false);
    };
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, [isOpen]);

  return (
    <>
      <nav className="navbar">
        <Link to="/" className="logo-text">FraudLens</Link>
        <button className="menu-btn" onClick={() => setIsOpen(true)}>
          Menu <ChevronUp size={16} />
        </button>
      </nav>

      <div className={`drawer-overlay ${isOpen ? 'open' : ''}`}>
        <button 
          className="menu-btn" 
          style={{ position: 'absolute', top: '19px', right: '36px' }}
          onClick={() => setIsOpen(false)}
        >
          Close <ChevronUp size={16} style={{ transform: 'rotate(180deg)' }} />
        </button>
        
        <div className="drawer-links">
          <Link to="/dashboard" onClick={() => setIsOpen(false)}>Dashboard</Link>
          <Link to="/invoices" onClick={() => setIsOpen(false)}>Invoices</Link>
          <Link to="/history" onClick={() => setIsOpen(false)}>History</Link>
          <Link to="/" onClick={(e) => {
            setIsOpen(false);
            setTimeout(() => document.getElementById('how-it-works')?.scrollIntoView({ behavior: 'smooth' }), 100);
          }}>How It Works</Link>
          <Link to="/login" onClick={() => setIsOpen(false)}>Sign In</Link>
        </div>

        <div className="drawer-footer">
          © 2026 FraudLens — Team Tech Horizon
        </div>
      </div>
    </>
  );
};

const Hero = () => {
  const navigate = useNavigate();
  const [isMobile, setIsMobile] = useState(window.innerWidth < 810);

  useEffect(() => {
    const handleResize = () => setIsMobile(window.innerWidth < 810);
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  const renderLines = () => {
    const lines = [];
    for (let i = 0; i < 20; i++) {
      const width = 60 + i * 10;
      const delay = i * 0.25;
      
      if (!isMobile) {
        lines.push(<div key={`l-${i}`} className="hero-line left-line" style={{ width: `${width}px`, height: '100%', top: 0, animationDelay: `${delay}s` }} />);
        lines.push(<div key={`r-${i}`} className="hero-line right-line" style={{ width: `${width}px`, height: '100%', top: 0, animationDelay: `${delay}s` }} />);
      } else {
        lines.push(<div key={`t-${i}`} className="hero-line top-line" style={{ width: '100%', height: `${width}px`, left: 0, animationDelay: `${delay}s` }} />);
      }
    }
    return lines;
  };

  const tickerItems = ["Duplicate Detection", "Ghost Vendor Checks", "Risk Scoring", "SHAP Explainability", "AI Explanations"];

  return (
    <section className="hero-section">
      <div className="lines-container">{renderLines()}</div>
      <div className="ticker-wrapper">
        <div className="ticker-content">
          {[...Array(4)].map((_, i) => (
            <React.Fragment key={i}>
              {tickerItems.map((item, j) => (
                <div className="ticker-item" key={`tick-${i}-${j}`}>{item}</div>
              ))}
            </React.Fragment>
          ))}
        </div>
      </div>

      <h1 className="hero-title">
        Stop invoice fraud <span className="serif italic">before</span> it happens.
      </h1>
      <p className="hero-subtitle">
        A hybrid rule-engine + XGBoost system that scores every invoice in real time — flagging duplicates, ghost vendors, and inflated amounts before payment is released.
      </p>

      <div className="cta-row">
        <button className="btn-primary" onClick={() => navigate('/dashboard')}>Try Live Demo</button>
        <button className="btn-secondary" onClick={() => {
          document.getElementById('how-it-works')?.scrollIntoView({ behavior: 'smooth' });
        }}>
          <div className="btn-secondary-icon"><ShieldCheck size={20} /></div>
          <div className="btn-secondary-text">
            <span className="btn-secondary-main">How It Works</span>
            <span className="btn-secondary-sub"><span className="dot-green"></span>98.8% precision</span>
          </div>
        </button>
      </div>
      <div className="hero-blur"></div>
    </section>
  );
};

const TrustedBy = () => {
  const techStack = [
    { name: 'FastAPI', class: 'fastapi' },
    { name: 'XGBoost', class: 'xgboost' },
    { name: 'SHAP', class: 'shap' },
    { name: 'Supabase', class: 'supabase' },
    { name: 'React', class: 'react' },
    { name: 'Gemini', class: 'gemini' },
    { name: 'Render', class: 'render' },
    { name: 'Vercel', class: 'vercel' },
    { name: 'PostgreSQL', class: 'postgres' },
    { name: 'Tailwind', class: 'tailwind' }
  ];

  return (
    <section className="trusted-section">
      <div className="trusted-label">Built on a modern production-grade stack</div>
      <div className="trusted-marquee">
        <div className="trusted-content">
          {[...Array(4)].map((_, i) => (
            <React.Fragment key={i}>
              {techStack.map((tech, j) => (
                <div className={`trusted-item ${tech.class}`} key={`tech-${i}-${j}`}>{tech.name}</div>
              ))}
            </React.Fragment>
          ))}
        </div>
      </div>
    </section>
  );
};

const HowItWorks = () => (
  <section id="how-it-works" className="how-it-works">
    <h2 className="how-heading">Three layers of detection.</h2>
    <div className="cards-container">
      <div className="card">
        <CopyX className="card-icon" size={32} />
        <h3 className="card-title">Rule Engine</h3>
        <p className="card-text">Deterministic checks catch duplicates, ghost vendors, and 3-sigma outliers instantly — with human-readable reasons.</p>
      </div>
      <div className="card">
        <BrainCircuit className="card-icon" size={32} />
        <h3 className="card-title">XGBoost Model</h3>
        <p className="card-text">Ten engineered behavioural features detect the subtle fraud rules can't see — gradual inflation, billing bursts, odd-hour submissions.</p>
      </div>
      <div className="card">
        <MessageSquareText className="card-icon" size={32} />
        <h3 className="card-title">Explainable Verdicts</h3>
        <p className="card-text">SHAP risk drivers plus AI-generated plain-English explanations. Every HOLD decision comes with evidence.</p>
      </div>
    </div>
  </section>
);

const useCountUp = (endValue, duration, isVisible) => {
  const [count, setCount] = useState(0);
  useEffect(() => {
    if (!isVisible) return;
    const numericValue = parseFloat(endValue.replace(/[^0-9.]/g, ''));
    if (isNaN(numericValue)) {
      setCount(endValue);
      return;
    }
    let startTimestamp = null;
    const step = (timestamp) => {
      if (!startTimestamp) startTimestamp = timestamp;
      const progress = Math.min((timestamp - startTimestamp) / duration, 1);
      const currentVal = progress * numericValue;
      if (endValue.includes('%')) setCount(currentVal.toFixed(1) + '%');
      else if (endValue.includes(',')) setCount(Math.floor(currentVal).toLocaleString());
      else setCount(Math.floor(currentVal));
      
      if (progress < 1) window.requestAnimationFrame(step);
      else setCount(endValue);
    };
    window.requestAnimationFrame(step);
  }, [endValue, duration, isVisible]);
  return count;
};

const StatItem = ({ endValue, label, isVisible }) => {
  const count = useCountUp(endValue, 2000, isVisible);
  return (
    <div className="stat-item">
      <div className="stat-number">{count}</div>
      <div className="stat-label">{label}</div>
    </div>
  );
};

const Stats = () => {
  const [isVisible, setIsVisible] = useState(false);
  const domRef = useRef();
  useEffect(() => {
    const observer = new IntersectionObserver(entries => {
      if (entries[0].isIntersecting) {
        setIsVisible(true);
        observer.unobserve(domRef.current);
      }
    });
    if (domRef.current) observer.observe(domRef.current);
    return () => observer.disconnect();
  }, []);
  return (
    <section className="stats-strip" ref={domRef}>
      <div className="stats-container">
        <StatItem endValue="2,000" label="invoices analyzed" isVisible={isVisible} />
        <StatItem endValue="98.8%" label="precision" isVisible={isVisible} />
        <StatItem endValue="100%" label="recall" isVisible={isVisible} />
        <StatItem endValue="4/4" label="fraud types detected" isVisible={isVisible} />
      </div>
    </section>
  );
};

const LandingPage = () => (
  <div>
    <Navbar />
    <Hero />
    <TrustedBy />
    <HowItWorks />
    <Stats />
  </div>
);

const Dashboard = () => {
  const [file, setFile] = useState(null);
  const [status, setStatus] = useState("idle"); // idle, extracting, scoring, success, error
  const [result, setResult] = useState(null);
  const [errorMsg, setErrorMsg] = useState("");

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
    }
  };

  const handleUpload = async () => {
    if (!file) return;
    setStatus("extracting");
    setErrorMsg("");
    
    try {
      const formData = new FormData();
      formData.append("file", file);
      
      const res = await fetch("http://127.0.0.1:8000/api/invoices/upload", {
        method: "POST",
        body: formData,
      });
      
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Processing failed");
      
      setResult({ score: data });
      setStatus("success");
      
    } catch (err) {
      setStatus("error");
      setErrorMsg(err.message);
    }
  };

  const renderStatus = () => {
    if (status === "idle") return null;
    if (status === "error") return <div style={{ color: "var(--red)", marginTop: 16 }}><AlertCircle size={16} style={{display:'inline', marginRight: 8, verticalAlign:'text-bottom'}}/> {errorMsg}</div>;
    if (status === "extracting" || status === "scoring") {
      return (
        <div style={{ marginTop: 24, padding: 24, background: "rgb(250,250,250)", borderRadius: 12, textAlign: "center" }}>
          <div style={{ animation: "pulse 1.5s infinite" }}>
            <BrainCircuit size={32} style={{ marginBottom: 16, color: "var(--text)" }} />
          </div>
          <p style={{ fontWeight: 500 }}>Processing invoice & running fraud models...</p>
        </div>
      );
    }
    
    if (status === "success" && result) {
      const { status: invStatus, risk_score, severity, explanation, shap_drivers } = result.score;
      const vColor = invStatus === "cleared" ? "var(--green)" : invStatus === "on_hold" ? "#f5a623" : "var(--red)";
      const displayVerdict = invStatus === "cleared" ? "APPROVE" : invStatus === "on_hold" ? "REVIEW" : "REJECT";
      
      return (
        <div style={{ marginTop: 32, display: "flex", gap: 32, flexDirection: "column" }}>
          <div style={{ padding: 24, border: "1px solid var(--border-soft)", borderRadius: 16 }}>
            <h3 style={{ fontSize: 20, fontWeight: 600, marginBottom: 16 }}>Fraud Analysis Result</h3>
            <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 24 }}>
              <div>
                <div style={{ fontSize: 48, fontWeight: 700, color: vColor }}>{displayVerdict}</div>
                <div style={{ color: "var(--muted)" }}>Severity: {severity.toUpperCase()}</div>
              </div>
              <div style={{ textAlign: "right" }}>
                <div style={{ fontSize: 32, fontWeight: 600 }}>{risk_score} / 100</div>
                <div style={{ color: "var(--muted)" }}>Risk Score</div>
              </div>
            </div>
            
            <div style={{ background: "rgb(250,250,250)", padding: 16, borderRadius: 12, marginBottom: 16 }}>
              <div style={{ fontWeight: 600, marginBottom: 8 }}>Primary Evidence</div>
              <div style={{ color: "var(--muted)", whiteSpace: "pre-wrap" }}>{explanation}</div>
            </div>
            
            {shap_drivers && shap_drivers.length > 0 && (
              <div style={{ background: "rgb(250,250,250)", padding: 16, borderRadius: 12 }}>
                <div style={{ fontWeight: 600, marginBottom: 8 }}>SHAP Risk Drivers</div>
                {shap_drivers.slice(0, 3).map((drv, i) => (
                  <div key={i} style={{ display: "flex", justifyContent: "space-between", marginBottom: 8, fontSize: 14 }}>
                    <span style={{ color: "var(--muted)" }}>{drv.feature}</span>
                    <span style={{ fontWeight: 600, color: drv.contribution > 0 ? "var(--red)" : "var(--green)" }}>
                      {drv.contribution > 0 ? "+" : ""}{(drv.contribution * 100).toFixed(1)}%
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      );
    }
  };

  return (
    <div style={{ padding: '120px 36px 60px', maxWidth: 800, margin: '0 auto', minHeight: '100vh' }}>
      <Navbar />
      <h1 style={{ fontSize: '40px', fontWeight: 600, letterSpacing: '-0.05em' }}>Scan Invoice</h1>
      <p style={{ marginTop: '16px', color: 'var(--muted)', lineHeight: 1.5 }}>
        Upload an invoice image. Our Gemini-powered pipeline will extract the details and run it against the FraudLens models in real-time.
      </p>
      
      <div style={{ marginTop: 40, padding: 48, border: "2px dashed var(--border-soft)", borderRadius: 20, textAlign: "center", background: "#fff", transition: "border 0.2s" }}>
        <UploadCloud size={48} style={{ margin: "0 auto", marginBottom: 16, color: "var(--text)" }} />
        <h3 style={{ fontSize: 18, fontWeight: 600, marginBottom: 8 }}>Select an image file</h3>
        <p style={{ color: "var(--muted)", marginBottom: 24, fontSize: 14 }}>JPEG, PNG, or PDF</p>
        
        <input type="file" id="file-upload" style={{ display: "none" }} onChange={handleFileChange} accept="image/*,.pdf" />
        <label htmlFor="file-upload" className="btn-primary" style={{ display: "inline-block", cursor: "pointer", padding: "14px 24px" }}>
          Browse Files
        </label>
        
        {file && (
          <div style={{ marginTop: 24, display: "flex", alignItems: "center", justifyContent: "center", gap: 12 }}>
            <FileText size={20} color="var(--muted)" />
            <span style={{ fontWeight: 500 }}>{file.name}</span>
          </div>
        )}
      </div>

      {file && status === "idle" && (
        <div style={{ marginTop: 24, textAlign: "right" }}>
          <button className="btn-primary" onClick={handleUpload}>Run Fraud Scan</button>
        </div>
      )}

      {renderStatus()}
    </div>
  );
};

const DummyPage = ({ title }) => (
  <div style={{ padding: '160px 36px', textAlign: 'center', minHeight: '100vh' }}>
    <Navbar />
    <h1 style={{ fontSize: '48px', fontWeight: 600 }}>{title}</h1>
    <p style={{ marginTop: '24px', color: 'var(--muted)' }}>This is a placeholder page.</p>
    <Link to="/" style={{ color: 'var(--text)', textDecoration: 'underline', marginTop: '24px', display: 'inline-block' }}>Go back home</Link>
  </div>
);

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<LandingPage />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/login" element={<DummyPage title="Sign In" />} />
        <Route path="/invoices" element={<DummyPage title="Invoices" />} />
        <Route path="/history" element={<DummyPage title="History" />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
