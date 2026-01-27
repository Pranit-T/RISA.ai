import React, { useState, useEffect } from 'react';
import './App.css';
import bgTexture from './pexels-markusspiske-1089438.jpg';
import translate from 'translate';

// 1. CONFIGURE TRANSLATE
translate.engine = 'google'; 

// 2. CONFIGURE BACKEND (Port 9000)
const API_URL = "http://localhost:9000"; 

// --- ICONS ---
const MenuIcon = () => (<svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><path d="M3 18h18v-2H3v2zm0-5h18v-2H3v2zm0-7v2h18V6H3z"/></svg>);
const SearchIcon = () => (<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="11" cy="11" r="8"></circle><line x1="21" y1="21" x2="16.65" y2="16.65"></line></svg>);
const SettingsIcon = () => (<svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor"><path d="M19.14 12.94c.04-.3.06-.61.06-.94 0-.32-.02-.64-.07-.94l2.03-1.58c.18-.14.23-.41.12-.61l-1.92-3.32c-.12-.22-.37-.29-.59-.22l-2.39.96c-.5-.38-1.03-.7-1.62-.94l-.36-2.54c-.04-.24-.24-.41-.48-.41h-3.84c-.24 0-.43.17-.47.41l-.36 2.54c-.59.24-1.13.57-1.62.94l-2.39-.96c-.22-.08-.47 0-.59.22L2.74 8.87c-.12.21-.08.47.12.61l2.03 1.58c-.05.3-.09.63-.09.94s.02.64.07.94l-2.03 1.58c-.18.14-.23.41-.12.61l1.92 3.32c.12.22.37.29.59.22l2.39-.96c.5.38 1.03.7 1.62.94l.36 2.54c.05.24.24.41.48.41h3.84c.24 0 .44-.17.47-.41l.36-2.54c.59-.24 1.13-.56 1.62-.94l2.39.96c.22.08.47 0 .59.22l1.92-3.32c.12-.22.07-.47-.12-.61l-2.01-1.58zM12 15.6c-1.98 0-3.6-1.62-3.6-3.6s1.62-3.6 3.6-3.6 3.6 1.62 3.6 3.6-1.62 3.6-3.6 3.6z"/></svg>);
const SendIcon = () => (<svg width="32" height="32" viewBox="0 0 24 24" fill="currentColor"><path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/></svg>);
const CloseIcon = () => (<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>);
const LogOutIcon = () => (<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path><polyline points="16 17 21 12 16 7"></polyline><line x1="21" y1="12" x2="9" y2="12"></line></svg>);
const UploadIcon = () => (<svg width="32" height="32" viewBox="0 0 24 24" fill="currentColor"><path d="M9 16h6v-6h4l-7-7-7 7h4zm-4 2h14v2H5z"/></svg>);
const MicIcon = () => (<svg width="32" height="32" viewBox="0 0 24 24" fill="currentColor"><path d="M12 14c1.66 0 3-1.34 3-3V5c0-1.66-1.34-3-3-3S9 3.34 9 5v6c0 1.66 1.34 3 3 3z"/><path d="M17 11c0 2.76-2.24 5-5 5s-5-2.24-5-5H5c0 3.53 2.61 6.43 6 6.92V21h2v-3.08c3.39-.49 6-3.39 6-6.92h-2z"/></svg>);
const ShieldIcon = () => (<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path></svg>);
const AddIcon = () => (<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>);
const GraphIcon = () => (<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{opacity:0.7}}><line x1="18" y1="20" x2="18" y2="10"></line><line x1="12" y1="20" x2="12" y2="4"></line><line x1="6" y1="20" x2="6" y2="14"></line></svg>);

// --- DEFAULTS ---
const englishDefaults = {
  newChat: "New chat", search: "Search chats", chatsHeader: "Recent Chats", noChats: "No chats yet",
  settings: "Settings", titleSub: "< RAW INPUT STRUCTURED AGENT >",
  inputPlaceholder: "Ask RISA.ai...", dashHeader: "Session Analysis",
  loginTitle: "Log in", signupTitle: "Sign up", emailLabel: "Email", passLabel: "Password", loginBtn: "Enter RISA", 
  signupLink: "Sign up", loginLink: "Log in", accountLabel: "Signed in as", logoutBtn: "Log out",
  privHeader: "Privacy & Data", clearLabel: "Clear all data", clearDesc: "Delete all sessions & history", clearBtn: "Clear",
  faqTitle: "FAQ", faqLink: "Help & FAQ"
};

const langCodeMap = { 'English (US)': 'en', 'Spanish': 'es', 'French': 'fr', 'Hindi': 'hi', 'Japanese': 'ja', 'German': 'de', 'Russian': 'ru', 'Chinese': 'zh' };

export default function App() {
  const [currentView, setCurrentView] = useState('auth'); 
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);
  const [authToken, setAuthToken] = useState(localStorage.getItem('token') || null);
  const [authEmail, setAuthEmail] = useState('');
  const [authPass, setAuthPass] = useState('');
  
  // SESSION STATES
  const [sessions, setSessions] = useState([]); 
  const [activeSession, setActiveSession] = useState(null);
  const [messages, setMessages] = useState([]); 
  const [inputText, setInputText] = useState('');
  const [processing, setProcessing] = useState(false);
  const [stats, setStats] = useState({ total_texts: 0, narratives: 0, categories: 0, noise_redacted: 0 });
  const [searchQuery, setSearchQuery] = useState('');

  // --- NEW: MODAL STATE ---
  const [showNameModal, setShowNameModal] = useState(false);
  const [newChatName, setNewChatName] = useState('');

  // Settings & Lang
  const [uiText, setUiText] = useState(englishDefaults);
  const [language, setLanguage] = useState('English (US)');
  const [isTranslating, setIsTranslating] = useState(false);

  // --- INITIAL DATA FETCH ---
  const fetchSessions = async () => {
    try {
        const res = await fetch(`${API_URL}/sessions`);
        if (res.ok) {
            const data = await res.json();
            setSessions(data);
            if (!activeSession && data.length > 0) selectSession(data[0]);
        }
    } catch (e) { console.error("Session load failed", e); }
  };

  useEffect(() => {
    if (authToken) {
      setCurrentView('chat');
      fetchSessions();
    }
  }, [authToken]);

  // --- ACTIONS ---

  const handleNewChatClick = () => {
      setNewChatName(''); 
      setShowNameModal(true);
  };

  const confirmNewChat = async () => {
      if (!newChatName.trim()) return;
      
      try {
          const res = await fetch(`${API_URL}/sessions/new`, { 
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ title: newChatName }) 
          });
          
          if (res.ok) {
              const newSession = await res.json();
              setSessions([newSession, ...sessions]); 
              selectSession(newSession);
              setShowNameModal(false);
          }
      } catch (e) { alert("Failed to create chat"); }
  };

  const selectSession = async (session) => {
      setActiveSession(session);
      setCurrentView('chat');
      setMessages([]); 
      try {
          const msgRes = await fetch(`${API_URL}/sessions/${session.id}/messages`);
          if (msgRes.ok) setMessages(await msgRes.json());
          
          const statRes = await fetch(`${API_URL}/sessions/${session.id}/stats`);
          if (statRes.ok) setStats(await statRes.json());
      } catch (e) { console.error("Load session failed"); }
  };

  const handleSend = async () => {
    if (!inputText.trim()) return;
    
    let targetSession = activeSession;
    if (!targetSession) {
        const res = await fetch(`${API_URL}/sessions/new`, { 
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({ title: "New Analysis" }) 
        });
        targetSession = await res.json();
        setSessions([targetSession, ...sessions]);
        setActiveSession(targetSession);
    }

    const textToSend = inputText;
    setProcessing(true);
    setInputText(''); 
    
    setMessages(prev => [...prev, { text_content: textToSend, timestamp: new Date() }]);

    try {
      const response = await fetch(`${API_URL}/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: textToSend, session_id: targetSession.id })
      });
      
      if (response.ok) {
          fetchSessions(); 
          const statRes = await fetch(`${API_URL}/sessions/${targetSession.id}/stats`);
          if (statRes.ok) setStats(await statRes.json());
      }
    } catch (e) { 
      alert("Backend Error.");
    } finally {
      setProcessing(false); 
    }
  };

  const handleClearData = async () => { 
    if (!window.confirm("Delete ALL chats?")) return;
    await fetch(`${API_URL}/clear`, { method: 'DELETE' });
    setSessions([]);
    setMessages([]);
    setActiveSession(null);
    setStats({ total_texts: 0, narratives: 0, categories: 0, noise_redacted: 0 });
    alert("Reset Complete.");
  };

  const handleAuthSubmit = (e) => { e.preventDefault(); setAuthToken("sim"); localStorage.setItem('token', "sim"); setCurrentView('chat'); };
  const handleLogout = () => { setAuthToken(null); localStorage.removeItem('token'); setCurrentView('auth'); };

  useEffect(() => {
    const performTranslation = async () => {
      if (language.startsWith('English')) { setUiText(englishDefaults); return; }
      setIsTranslating(true);
      const targetLang = langCodeMap[language] || 'en';
      const newTextData = { ...englishDefaults };
      const keys = Object.keys(englishDefaults);
      await Promise.all(keys.map(async (key) => {
        try {
          const original = englishDefaults[key];
          const translated = await translate(original, { to: targetLang });
          newTextData[key] = translated;
        } catch (error) { newTextData[key] = englishDefaults[key]; }
      }));
      setUiText(newTextData);
      setIsTranslating(false);
    };
    performTranslation();
  }, [language]);

  const getUserDisplay = () => {
    const name = authEmail ? authEmail.split('@')[0] : 'Guest';
    return { name: name.charAt(0).toUpperCase() + name.slice(1), initial: name.charAt(0).toUpperCase() };
  };

  return (
    <div className="app-container" style={{backgroundImage: `linear-gradient(rgba(19,19,20,0.9), rgba(19,19,20,0.7)), url(${bgTexture})`}}>
      
      {/* --- NAME CHAT POPUP --- */}
      {showNameModal && (
        <div className="modal-overlay">
          <div className="modal-box">
            <h2>Name this Scan</h2>
            <p>Give your analysis session a title.</p>
            <input 
              type="text" 
              className="modal-input"
              autoFocus
              placeholder="e.g., Q3 Financial Reports"
              value={newChatName}
              onChange={(e) => setNewChatName(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && confirmNewChat()}
            />
            <div className="modal-actions">
              <button className="secondary-btn" onClick={() => setShowNameModal(false)}>Cancel</button>
              <button className="auth-btn-primary" onClick={confirmNewChat}>Start Analysis</button>
            </div>
          </div>
        </div>
      )}

      {currentView === 'auth' ? (
        <div className="auth-wrapper"><div className="auth-box">
          <div className="auth-header"><h1>RISA.ai</h1><div className="auth-subtitle">{uiText.titleSub}</div></div>
          <form className="auth-form" onSubmit={handleAuthSubmit}>
            <div className="auth-input-group"><label className="auth-label">{uiText.emailLabel}</label>
            <input type="email" className="auth-input" value={authEmail} onChange={(e)=>setAuthEmail(e.target.value)} required /></div>
            <div className="auth-input-group"><label className="auth-label">{uiText.passLabel}</label>
            <input type="password" className="auth-input" value={authPass} onChange={(e)=>setAuthPass(e.target.value)} required /></div>
            <button type="submit" className="auth-btn-primary">{uiText.loginBtn}</button>
          </form>
        </div></div>
      ) : (
        <>
          <aside className={`sidebar ${isSidebarOpen ? 'expanded' : 'collapsed'}`}>
            <div className="sidebar-header-area">
              <button className="icon-btn" onClick={()=>setIsSidebarOpen(!isSidebarOpen)}><MenuIcon /></button>
              {isSidebarOpen && (
                <>
                  <div className="sidebar-search-wrapper"><SearchIcon />
                  <input type="text" className="sidebar-search-input" placeholder={uiText.search} value={searchQuery} onChange={(e)=>setSearchQuery(e.target.value)} /></div>
                  
                  <div className="nav-item new-chat-btn" onClick={handleNewChatClick} style={{justifyContent: 'center', background: 'rgba(255,255,255,0.1)', marginTop:'10px'}}>
                      <AddIcon /> <span style={{marginLeft:'8px', fontWeight:'bold'}}>{uiText.newChat}</span>
                  </div>

                  <div className="sidebar-nav-section">
                    <div className="section-title">{uiText.chatsHeader}</div>
                    {sessions.map((sess) => (
                        <div key={sess.id}>
                            {/* Main Chat Item */}
                            <div className={`nav-item ${activeSession?.id === sess.id && currentView === 'chat' ? 'active' : ''}`} 
                                 onClick={()=>selectSession(sess)}>
                                <span className="nav-text">{sess.title}</span>
                            </div>
                            
                            {/* Analysis Sub-Item (Visible only if chat is active) */}
                            {activeSession?.id === sess.id && (
                                <div className={`nav-item sub-item ${currentView === 'dashboard' ? 'active' : ''}`}
                                     onClick={() => setCurrentView('dashboard')}>
                                    <GraphIcon />
                                    <span className="nav-text" style={{marginLeft: '8px', fontSize: '0.85rem'}}>
                                        Analysis
                                    </span>
                                </div>
                            )}
                        </div>
                    ))}
                  </div>
                </>
              )}
            </div>
            <div className="bottom-section">
                <button className="nav-item settings-item" onClick={()=>setCurrentView('settings')}>
                    <SettingsIcon /> {isSidebarOpen && <span>{uiText.settings}</span>}
                </button>
            </div>
          </aside>

          <main className="main-content">
            {/* --- UPDATED USER PROFILE SECTION (Avatar Only) --- */}
            <div className="user-profile-section" onClick={()=>setCurrentView('settings')} style={{cursor:'pointer'}} title="Settings">
                <div className="user-avatar">{getUserDisplay().initial}</div>
            </div>

            {currentView === 'chat' && (
              <div className="center-area" style={{justifyContent: messages.length ? 'flex-start' : 'center', paddingTop: '20px'}}>
                {messages.length === 0 ? (
                    <><h1>RISA.ai</h1><h2>{uiText.titleSub}</h2></>
                ) : (
                    <div className="chat-history" style={{width:'100%', maxWidth:'800px', overflowY:'auto', flex:1, padding:'20px'}}>
                        {messages.map((m, i) => (
                            <div key={i} style={{
                                background: 'rgba(255,255,255,0.05)', 
                                padding:'15px', 
                                borderRadius:'10px', 
                                marginBottom:'10px', 
                                borderLeft:'3px solid #00f3ff',
                                backdropFilter: 'blur(10px)'
                            }}>
                                <div style={{fontSize:'0.9rem', color:'#ccc'}}>{m.text_content}</div>
                            </div>
                        ))}
                    </div>
                )}
                
                <div className="input-area-wrapper"><div className="input-pill">
                  <button className="action-btn"><UploadIcon /></button>
                  <input type="text" className="main-input" placeholder={uiText.inputPlaceholder} value={inputText} onChange={(e)=>setInputText(e.target.value)} onKeyDown={(e)=>e.key==='Enter' && !processing && handleSend()} disabled={processing} />
                  <button className="action-btn"><MicIcon /></button>
                  <button className="action-btn send-btn" onClick={handleSend} disabled={processing}>{processing ? "..." : <SendIcon />}</button>
                </div></div>
              </div>
            )}

            {currentView === 'dashboard' && activeSession && (
              <div className="dashboard-view">
                <div className="dashboard-header"><div className="dashboard-chat-name">{activeSession.title}</div><h1>{uiText.dashHeader}</h1></div>
                <div className="stats-grid">
                  <div className="stat-card"><div className="stat-title">Total Texts</div><div className="stat-value" style={{color:'#3b82f6'}}>{stats.total_texts}</div></div>
                  <div className="stat-card"><div className="stat-title">Narratives</div><div className="stat-value" style={{color:'#22c55e'}}>{stats.narratives}</div></div>
                  <div className="stat-card"><div className="stat-title">Topics</div><div className="stat-value" style={{color:'#a855f7'}}>{stats.categories}</div></div>
                  <div className="stat-card"><div className="stat-title">Noise Redacted</div><div className="stat-value" style={{color:'#f97316'}}>{stats.noise_redacted}%</div></div>
                </div>
              </div>
            )}

            {currentView === 'settings' && (
              <div className="settings-view">
                <div className="settings-header"><h1>Settings</h1><button className="icon-btn" onClick={()=>setCurrentView('chat')}><CloseIcon /></button></div>
                <div className="settings-container-scroll">
                  <div className="settings-group">
                    <div className="setting-row"><div><div className="setting-label">{uiText.accountLabel}</div><div className="setting-desc">{authEmail || "Guest"}</div></div>
                    <button className="danger-btn" onClick={handleLogout}><LogOutIcon /> {uiText.logoutBtn}</button></div>
                    <div className="setting-row"><div className="setting-info"><div className="setting-label">{uiText.langLabel}</div><div className="setting-desc">{uiText.langDesc} {isTranslating && "(Translating...)"}</div></div><div className="setting-control"><select value={language} onChange={(e) => setLanguage(e.target.value)}><option>English (US)</option><option>Spanish</option></select></div></div>
                  </div>
                  <div className="settings-group">
                    <div className="group-header" style={{display:'flex', alignItems:'center', gap:'10px', color:'#9FA0A2', marginBottom:'20px', fontSize:'0.9rem', fontWeight:600}}><ShieldIcon /> <span>{uiText.privHeader}</span></div>
                    <div className="setting-row">
                        <div className="setting-info"><div className="setting-label">{uiText.clearLabel}</div><div className="setting-desc" style={{color: '#ff4b4b'}}>{uiText.clearDesc}</div></div>
                        <div className="setting-control"><button className="danger-btn" onClick={handleClearData}>{uiText.clearBtn}</button></div>
                    </div>
                  </div>
                  <div className="settings-footer"><span className="faq-link" onClick={()=>setCurrentView('faq')}>{uiText.faqLink}</span></div>
                </div>
              </div>
            )}

            {currentView === 'faq' && (
              <div className="faq-view">
                  <div className="settings-header"><h1>{uiText.faqTitle}</h1><button className="icon-btn" onClick={()=>setCurrentView('settings')}><CloseIcon /></button></div>
                  <div className="settings-container-scroll">
                      <div className="faq-item"><div className="faq-question">{uiText.q1}</div><div className="faq-answer">{uiText.a1}</div></div>
                  </div>
              </div>
            )}
          </main>
        </>
      )}
    </div>
  );
}