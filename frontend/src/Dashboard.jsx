import { useEffect, useState } from "react";
import "./Dashboard.css";

// All visible text lives here. Each language is complete on its own.
const translations = {
  fr: {
    menu: "MENU PRINCIPAL",
    platformSubtitle: "PLATEFORME DE DÉTECTION DE FRAUDE",
    workspace: "VOTRE ESPACE DE TRAVAIL",
    welcome: "Bienvenue dans votre espace !",
    welcomeDescription:
      "Heureux de vous retrouver. Voici un aperçu de votre activité aujourd'hui.",
    help: "Besoin d'aide ?",
    helpDescription: "Consultez votre espace support.",
    logout: "Déconnexion",
    language: "Langue",
    notifications: "Notifications",
    account: "Mon compte",
    connectedAccount: "Compte connecté",
    nav: {
      dashboard: "Tableau de bord",
      transactions: "Transactions",
      review: "File de revue",
      rules: "Règles",
      thresholds: "Seuils et coûts",
      integration: "Intégration API",
      webhooks: "Webhooks",
      team: "Équipe",
      subscription: "Abonnement",
      reports: "Rapports",
      settings: "Paramètres",
    },
    stats: {
      total: "Transactions totales",
      fraud: "Fraudes détectées",
      rate: "Taux de fraude",
      pending: "Revues en attente",
    },
    waiting: "Données en attente",
    chartTitle: "Vue générale des transactions",
    chartDescription: "Évolution de votre activité",
    chartPlaceholder: "Graphique des transactions",
    chartInfo: "Les données apparaîtront ici après la connexion au backend.",
    periodSeven: "7 jours",
    periodThirty: "30 jours",
    periodNinety: "90 jours",
    riskTitle: "Aperçu des risques",
    riskDescription: "Vue globale du niveau de risque",
    riskWaiting: "Analyse en attente",
    riskInfo:
      "Les indicateurs de risque apparaîtront après l'intégration des données.",
    alerts: "Alertes de fraude",
    alertsDescription: "Alertes et événements de sécurité",
    noAlerts: "Aucune alerte à afficher",
    noAlertsDescription: "Les alertes de fraude apparaîtront dans cette section.",
    activity: "Activité récente",
    activityDescription: "Activité récente du compte",
    loginActivity: "Connexion à FraudGuard",
    loginDescription: "Votre session a été ouverte.",
    currentSession: "Session actuelle",
    workspaceActivity: "Espace de travail",
    workspaceDescription: "Votre tableau de bord est disponible.",
    today: "Aujourd'hui",
    footer: "Protection intelligente contre la fraude.",
    comingSoon: "Cette section sera bientôt disponible dans votre espace FraudGuard.",
    back: "Retour au tableau de bord",
    justNow: "À l'instant",
    information: "Information",
    notificationWelcome: "Bienvenue sur FraudGuard",
    notificationDescription: "Votre espace de surveillance est prêt.",
    notificationEmpty: "Les alertes apparaîtront ici.",
    switchLanguage: "Changer de langue",
  },

  en: {
    menu: "MAIN MENU",
    platformSubtitle: "FRAUD DETECTION PLATFORM",
    workspace: "YOUR WORKSPACE",
    welcome: "Welcome to your workspace!",
    welcomeDescription:
      "Glad to see you again. Here is an overview of your activity today.",
    help: "Need help?",
    helpDescription: "Visit your support area.",
    logout: "Log out",
    language: "Language",
    notifications: "Notifications",
    account: "My account",
    connectedAccount: "Connected account",
    nav: {
      dashboard: "Dashboard",
      transactions: "Transactions",
      review: "Review queue",
      rules: "Rules",
      thresholds: "Thresholds & costs",
      integration: "API integration",
      webhooks: "Webhooks",
      team: "Team",
      subscription: "Subscription",
      reports: "Reports",
      settings: "Settings",
    },
    stats: {
      total: "Total transactions",
      fraud: "Detected fraud",
      rate: "Fraud rate",
      pending: "Pending reviews",
    },
    waiting: "Data pending",
    chartTitle: "Transaction overview",
    chartDescription: "Your activity over time",
    chartPlaceholder: "Transaction chart",
    chartInfo: "Data will appear here once the backend is connected.",
    periodSeven: "7 days",
    periodThirty: "30 days",
    periodNinety: "90 days",
    riskTitle: "Risk overview",
    riskDescription: "Overall risk level",
    riskWaiting: "Analysis pending",
    riskInfo: "Risk indicators will appear once data is integrated.",
    alerts: "Fraud alerts",
    alertsDescription: "Security alerts and events",
    noAlerts: "No alerts to display",
    noAlertsDescription: "Fraud alerts will appear in this section.",
    activity: "Recent activity",
    activityDescription: "Recent account activity",
    loginActivity: "Login to FraudGuard",
    loginDescription: "Your session has started.",
    currentSession: "Current session",
    workspaceActivity: "Workspace",
    workspaceDescription: "Your dashboard is available.",
    today: "Today",
    footer: "Intelligent fraud protection.",
    comingSoon: "This section will soon be available in your FraudGuard workspace.",
    back: "Back to dashboard",
    justNow: "Just now",
    information: "Information",
    notificationWelcome: "Welcome to FraudGuard",
    notificationDescription: "Your monitoring workspace is ready.",
    notificationEmpty: "Your alerts will appear here.",
    switchLanguage: "Change language",
  },
};

// Keys match the page list in the project spec (section 6).
const navigationItems = [
  { key: "dashboard", icon: "⌂" },
  { key: "transactions", icon: "⇄" },
  { key: "review", icon: "▤" },
  { key: "rules", icon: "☰" },
  { key: "thresholds", icon: "⚖" },
  { key: "integration", icon: "⌘" },
  { key: "webhooks", icon: "↗" },
  { key: "team", icon: "♧" },
  { key: "subscription", icon: "◈" },
  { key: "reports", icon: "▥" },
  { key: "settings", icon: "⚙" },
];

const statCards = [
  { key: "total", icon: "⇄", style: "purple" },
  { key: "fraud", icon: "⚠", style: "pink" },
  { key: "rate", icon: "%", style: "beige" },
  { key: "pending", icon: "◷", style: "purple" },
];

// Builds initials from the email, e.g. "ali.benali@x.com" -> "AB".
function getAvatarInitials(email) {
  const username = email.split("@")[0] || "";
  const parts = username.split(/[._-]+/).filter(Boolean);

  if (parts.length >= 2) {
    return parts
      .slice(0, 2)
      .map((part) => part.charAt(0))
      .join("")
      .toUpperCase();
  }

  const firstLetter = username.charAt(0).toUpperCase();
  return firstLetter ? firstLetter.repeat(2) : "U";
}

// Fallback when no email is passed as a prop (for example after a page refresh).
function getStoredEmail() {
  return (
    sessionStorage.getItem("user_email") ||
    localStorage.getItem("user_email") ||
    ""
  );
}

function Dashboard({ userEmail = "", onLogout }) {
  const [activePage, setActivePage] = useState("dashboard");
  const [language, setLanguage] = useState("fr");
  const [showLanguage, setShowLanguage] = useState(false);
  const [showNotifications, setShowNotifications] = useState(false);
  const [showProfile, setShowProfile] = useState(false);
  const [period, setPeriod] = useState("7");

  const email = userEmail || getStoredEmail();
  const avatarInitials = getAvatarInitials(email || "user");
  const t = translations[language];

  const closeMenus = () => {
    setShowLanguage(false);
    setShowNotifications(false);
    setShowProfile(false);
  };

  // Close any open dropdown when the user clicks outside it.
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (!event.target.closest(".header-dropdown-container")) {
        setShowLanguage(false);
        setShowNotifications(false);
        setShowProfile(false);
      }
    };

    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const handleNavigation = (page) => {
    setActivePage(page);
    closeMenus();
  };

  const handleLogout = () => {
    closeMenus();
    if (onLogout) {
      onLogout();
    }
  };

  const toggleMenu = (setter, isOpen) => {
    closeMenus();
    setter(!isOpen);
  };

  return (
    <div className="dashboard-container" lang={language}>
      <aside className="dashboard-sidebar">
        <div className="dashboard-logo">
          <span>Fraud</span>
          <span className="logo-accent">Guard</span>
          <small>{t.platformSubtitle}</small>
        </div>

        <div className="sidebar-section-label">{t.menu}</div>

        <nav className="dashboard-nav">
          {navigationItems.map((item) => (
            <button
              key={item.key}
              className={activePage === item.key ? "active" : ""}
              onClick={() => handleNavigation(item.key)}
            >
              <span className="nav-icon">{item.icon}</span>
              <span>{t.nav[item.key]}</span>
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="sidebar-bottom-divider"></div>

          <div className="sidebar-help">
            <span className="help-icon">?</span>
            <div>
              <strong>{t.help}</strong>
              <small>{t.helpDescription}</small>
            </div>
          </div>

          <button className="sidebar-logout" onClick={handleLogout}>
            <span>↪</span>
            {t.logout}
          </button>
        </div>
      </aside>

      <main className="dashboard-main">
        <header className="dashboard-header">
          <div className="welcome-text">
            <span className="welcome-label">{t.workspace}</span>
            <h1>
              {activePage === "dashboard" ? t.welcome : t.nav[activePage]}
            </h1>
            <p>{t.welcomeDescription}</p>
          </div>

          <div className="dashboard-header-actions">
            {/* LANGUAGE */}
            <div className="header-dropdown-container">
              <button
                className={`language-button ${showLanguage ? "selected" : ""}`}
                onClick={() => toggleMenu(setShowLanguage, showLanguage)}
                aria-label={t.switchLanguage}
                aria-expanded={showLanguage}
              >
                <span className="language-symbol">文</span>
                <span>{language.toUpperCase()}</span>
                <span className="language-arrow">
                  {showLanguage ? "⌃" : "⌄"}
                </span>
              </button>

              {showLanguage && (
                <div className="header-dropdown language-dropdown">
                  <span className="dropdown-heading">{t.language}</span>

                  <button
                    className={
                      language === "fr"
                        ? "language-option active"
                        : "language-option"
                    }
                    onClick={() => {
                      setLanguage("fr");
                      closeMenus();
                    }}
                  >
                    <span>Français</span>
                    <span>{language === "fr" ? "✓" : ""}</span>
                  </button>

                  <button
                    className={
                      language === "en"
                        ? "language-option active"
                        : "language-option"
                    }
                    onClick={() => {
                      setLanguage("en");
                      closeMenus();
                    }}
                  >
                    <span>English</span>
                    <span>{language === "en" ? "✓" : ""}</span>
                  </button>
                </div>
              )}
            </div>

            {/* NOTIFICATIONS */}
            <div className="header-dropdown-container">
              <button
                className="notification-button"
                onClick={() =>
                  toggleMenu(setShowNotifications, showNotifications)
                }
                aria-label={t.notifications}
                aria-expanded={showNotifications}
              >
                ♧
                <span className="notification-dot"></span>
              </button>

              {showNotifications && (
                <div className="header-dropdown notification-dropdown">
                  <h3>{t.notifications}</h3>

                  <div className="dropdown-item">
                    <strong>{t.notificationWelcome}</strong>
                    <p>{t.notificationDescription}</p>
                    <small>{t.justNow}</small>
                  </div>

                  <div className="dropdown-item">
                    <strong>{t.notifications}</strong>
                    <p>{t.notificationEmpty}</p>
                    <small>{t.information}</small>
                  </div>
                </div>
              )}
            </div>

            {/* PROFILE */}
            <div className="header-dropdown-container">
              <button
                className="dashboard-user"
                onClick={() => toggleMenu(setShowProfile, showProfile)}
                aria-expanded={showProfile}
              >
                <span className="dashboard-user-avatar">{avatarInitials}</span>

                <span className="user-info">
                  <strong>{email || t.connectedAccount}</strong>
                  <small>{t.connectedAccount}</small>
                </span>

                <span className="profile-arrow">⌄</span>
              </button>

              {showProfile && (
                <div className="header-dropdown profile-dropdown">
                  <strong>{t.account}</strong>
                  <p>{email || t.connectedAccount}</p>
                  <button onClick={handleLogout}>{t.logout}</button>
                </div>
              )}
            </div>
          </div>
        </header>

        {activePage === "dashboard" ? (
          <>
            <section className="stats-grid">
              {statCards.map((stat) => (
                <article className="stat-card" key={stat.key}>
                  <div className="stat-card-top">
                    <span>{t.stats[stat.key]}</span>
                    <span className={`stat-icon ${stat.style}`}>
                      {stat.icon}
                    </span>
                  </div>

                  <strong className="stat-value">—</strong>
                  <p>{t.waiting}</p>
                </article>
              ))}
            </section>

            <section className="dashboard-content-grid">
              <article className="dashboard-card chart-card">
                <div className="card-heading">
                  <div>
                    <h2>{t.chartTitle}</h2>
                    <p>{t.chartDescription}</p>
                  </div>

                  <select
                    className="period-select"
                    value={period}
                    onChange={(event) => setPeriod(event.target.value)}
                  >
                    <option value="7">{t.periodSeven}</option>
                    <option value="30">{t.periodThirty}</option>
                    <option value="90">{t.periodNinety}</option>
                  </select>
                </div>

                <div className="chart-placeholder">
                  <div className="chart-decoration">⌁</div>
                  <strong>{t.chartPlaceholder}</strong>
                  <p>{t.chartInfo}</p>
                </div>
              </article>

              <article className="dashboard-card risk-card">
                <div className="card-heading">
                  <div>
                    <h2>{t.riskTitle}</h2>
                    <p>{t.riskDescription}</p>
                  </div>
                </div>

                <div className="risk-empty-state">
                  <div className="risk-circle">
                    <span>—</span>
                  </div>
                  <strong>{t.riskWaiting}</strong>
                  <p>{t.riskInfo}</p>
                </div>
              </article>
            </section>

            <section className="dashboard-content-grid lower-grid">
              <article className="dashboard-card alerts-card">
                <div className="card-heading">
                  <div>
                    <h2>{t.alerts}</h2>
                    <p>{t.alertsDescription}</p>
                  </div>
                  <span className="section-count">0</span>
                </div>

                <div className="empty-state">
                  <span className="empty-icon">♡</span>
                  <strong>{t.noAlerts}</strong>
                  <p>{t.noAlertsDescription}</p>
                </div>
              </article>

              <article className="dashboard-card activity-card">
                <div className="card-heading">
                  <div>
                    <h2>{t.activity}</h2>
                    <p>{t.activityDescription}</p>
                  </div>
                </div>

                <div className="activity-item">
                  <span className="activity-dot"></span>
                  <div>
                    <strong>{t.loginActivity}</strong>
                    <p>{t.loginDescription}</p>
                    <small>{t.currentSession}</small>
                  </div>
                </div>

                <div className="activity-item">
                  <span className="activity-dot"></span>
                  <div>
                    <strong>{t.workspaceActivity}</strong>
                    <p>{t.workspaceDescription}</p>
                    <small>{t.today}</small>
                  </div>
                </div>
              </article>
            </section>

            <footer className="dashboard-footer">
              <span>FraudGuard</span>
              <span>{t.footer}</span>
            </footer>
          </>
        ) : (
          <section className="coming-soon-card">
            <div className="coming-soon-icon">✦</div>
            <h2>{t.nav[activePage]}</h2>
            <p>{t.comingSoon}</p>
            <button onClick={() => handleNavigation("dashboard")}>
              {t.back}
            </button>
          </section>
        )}
      </main>
    </div>
  );
}

export default Dashboard;