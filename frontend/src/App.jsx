
import { useState, useEffect } from "react";
import api from "./api";
import Dashboard from "./Dashboard";
import "./Login.css";

// ================= TRADUCTIONS =================

const translations = {
  fr: {
    switchLanguage: "EN",
    welcomeBack: "Bienvenue",
    loginSubtitle: "Connectez-vous à votre compte",
    email: "Adresse e-mail",
    emailPlaceholder: "nom@entreprise.com",
    password: "Mot de passe",
    passwordPlaceholder: "Saisissez votre mot de passe",
    forgotPassword: "Mot de passe oublié ?",
    rememberMe: "Se souvenir de moi",
    signIn: "Se connecter",
    noAccount: "Vous n’avez pas encore de compte ?",
    createAccount: "Créer un compte",
    createTitle: "Créez votre compte",
    createSubtitle: "Configurez votre espace FraudGuard.",
    company: "Nom de l’entreprise",
    companyPlaceholder: "Nom de votre entreprise",
    confirmPassword: "Confirmer le mot de passe",
    minPassword: "Au moins 8 caractères",
    hasAccount: "Vous avez déjà un compte ?",
    resetTitle: "Réinitialiser le mot de passe",
    resetSubtitle: "Saisissez votre adresse e-mail et choisissez un nouveau mot de passe.",
    newPassword: "Nouveau mot de passe",
    confirmNewPassword: "Confirmer le nouveau mot de passe",
    resetButton: "Réinitialiser",
    backToLogin: "Retour à la connexion",
    welcomeTitle: "Bienvenue sur FraudGuard SaaS",
    welcomeDescription: "Votre plateforme intelligente de détection de la fraude financière.",
    show: "Afficher",
    hide: "Masquer",
    copyright: "© 2026 FraudGuard. Tous droits réservés.",
    passwordMismatch: "Les mots de passe ne correspondent pas.",
    registerSuccess: "Compte créé avec succès ! Vous pouvez maintenant vous connecter.",
    invalidCredentials: "E-mail ou mot de passe incorrect.",
    genericError: "Une erreur est survenue. Veuillez réessayer.",
    loading: "Veuillez patienter...",
  },

  en: {
    switchLanguage: "FR",
    welcomeBack: "Welcome back",
    loginSubtitle: "Sign in to your account",
    email: "Email address",
    emailPlaceholder: "name@company.com",
    password: "Password",
    passwordPlaceholder: "Enter your password",
    forgotPassword: "Forgot password?",
    rememberMe: "Remember me",
    signIn: "Sign in",
    noAccount: "Don't have an account?",
    createAccount: "Create an account",
    createTitle: "Create your account",
    createSubtitle: "Set up your FraudGuard workspace.",
    company: "Company name",
    companyPlaceholder: "Your company name",
    confirmPassword: "Confirm password",
    minPassword: "At least 8 characters",
    hasAccount: "Already have an account?",
    resetTitle: "Reset password",
    resetSubtitle: "Enter your email address and choose a new password.",
    newPassword: "New password",
    confirmNewPassword: "Confirm new password",
    resetButton: "Reset password",
    backToLogin: "Back to sign in",
    welcomeTitle: "Welcome to FraudGuard SaaS",
    welcomeDescription: "Your intelligent platform for financial fraud detection.",
    show: "Show",
    hide: "Hide",
    copyright: "© 2026 FraudGuard. All rights reserved.",
    passwordMismatch: "Passwords do not match.",
    registerSuccess: "Account created successfully! You can now sign in.",
    invalidCredentials: "Incorrect email or password.",
    genericError: "An error occurred. Please try again.",
    loading: "Please wait...",
  },
};

// ================= ICÔNES =================

const ICON_PATHS = {
  email: (
    <>
      <rect x="3" y="5" width="18" height="14" rx="2" />
      <path d="m3 7 9 6 9-6" />
    </>
  ),

  lock: (
    <>
      <rect x="4" y="10" width="16" height="11" rx="2" />
      <path d="M8 10V7a4 4 0 0 1 8 0v3" />
    </>
  ),

  company: (
    <>
      <rect x="4" y="3" width="16" height="18" rx="2" />
      <path d="M9 7h2m2 0h2M9 11h2m2 0h2M10 21v-5h4v5" />
    </>
  ),
};

function FieldIcon({ type }) {
  return (
    <svg
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
      aria-hidden="true"
    >
      {ICON_PATHS[type]}
    </svg>
  );
}

// ================= CHAMP RÉUTILISABLE =================

function Field({
  id,
  name,
  label,
  placeholder,
  type = "text",
  icon,
  autoComplete,
  minLength,
  language,
}) {
  const [visible, setVisible] = useState(false);
  const isPassword = type === "password";
  const t = translations[language];

  return (
    <div className="field">
      <div className="field-card">
        <div className="field-label-row">
          <label htmlFor={id}>{label}</label>

          <span className="field-icon">
            <FieldIcon type={icon} />
          </span>
        </div>

        <div className="field-input-row">
          {isPassword && (
            <button
              type="button"
              className="toggle-password"
              onClick={() => setVisible((value) => !value)}
            >
              {visible ? t.hide : t.show}
            </button>
          )}

          <input
            id={id}
            name={name || id}
            type={isPassword && visible ? "text" : type}
            placeholder={placeholder}
            autoComplete={autoComplete}
            minLength={minLength}
            required
          />
        </div>
      </div>
    </div>
  );
}

// ================= APPLICATION PRINCIPALE =================

function App() {
  const [page, setPage] = useState("login");
  const [language, setLanguage] = useState("fr");
  const [remember, setRemember] = useState(false);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");
  const [messageType, setMessageType] = useState("");
  const [user, setUser] = useState(null);

  const t = translations[language];

  // ================= INFORMATIONS UTILISATEUR =================

  const prepareUserData = (userData) => {
    const registeredEmail = localStorage.getItem("registered_email");
    const registeredOrganization = localStorage.getItem("organization_name");

    const sameAccount =
      registeredEmail &&
      registeredEmail.toLowerCase() === userData.email.toLowerCase();

    return {
      email: userData.email,
      role: userData.role,
      organizationId: userData.organization_id,
      organizationName: sameAccount
        ? registeredOrganization
        : userData.email,
    };
  };

  // ================= RESTAURATION DE SESSION =================

  useEffect(() => {
    const restoreSession = async () => {
      const token =
        localStorage.getItem("access_token") ||
        sessionStorage.getItem("access_token");

      if (!token) {
        console.log("Aucune session active.");
        return;
      }

      try {
        console.log("Restauration de la session...");

        const response = await api.get("/auth/me");

        console.log("Utilisateur récupéré :", response.data);

        setUser(prepareUserData(response.data));
        setPage("dashboard");
      } catch (error) {
        console.error("Erreur de restauration :", error);

        localStorage.removeItem("access_token");
        sessionStorage.removeItem("access_token");

        setUser(null);
        setPage("login");
      }
    };

    restoreSession();
  }, []);

  // ================= MESSAGES =================

  const showMessage = (text, type) => {
    setMessage(text);
    setMessageType(type);
  };

  const getErrorMessage = (error) => {
    const detail = error.response?.data?.detail;

    if (typeof detail === "string") {
      return detail;
    }

    if (Array.isArray(detail)) {
      return detail.map((item) => item.msg).join(", ");
    }

    if (error.code === "ERR_NETWORK") {
      return "Impossible de contacter le serveur. Vérifiez que le Backend est actif.";
    }

    return t.genericError;
  };

  // ================= INSCRIPTION =================

  const handleRegister = async (e) => {
    e.preventDefault();

    const form = e.currentTarget;
    const formData = new FormData(form);

    const organizationName = formData.get("organization_name").trim();
    const email = formData.get("email").trim();
    const password = formData.get("password");
    const confirmPassword = formData.get("confirm_password");

    if (password !== confirmPassword) {
      showMessage(t.passwordMismatch, "error");
      return;
    }

    const registerData = {
      organization_name: organizationName,
      email,
      password,
    };

    try {
      setLoading(true);
      setMessage("");

      console.log("Envoi de la demande d'inscription...");

      const response = await api.post("/auth/register", registerData);

      console.log("Inscription réussie :", response.data);

      localStorage.setItem("organization_name", organizationName);
      localStorage.setItem("registered_email", email);

      form.reset();

      showMessage(t.registerSuccess, "success");

      setTimeout(() => {
        setPage("login");
        setMessage("");
      }, 1800);
    } catch (error) {
      console.error("Erreur d'inscription :", error);
      showMessage(getErrorMessage(error), "error");
    } finally {
      setLoading(false);
    }
  };

  // ================= CONNEXION =================

  const handleLogin = async (e) => {
    e.preventDefault();

    console.log("LOGIN BUTTON CLICKED");

    const formData = new FormData(e.currentTarget);

    const loginData = {
      email: formData.get("email").trim(),
      password: formData.get("password"),
    };

    console.log("Email saisi :", loginData.email);
    console.log("Début de l'authentification...");

    try {
      setLoading(true);
      setMessage("");

      // Étape 1 : Authentification

      const response = await api.post("/auth/login", loginData);

      console.log("Réponse du Login :", response.data);

      const token = response.data.access_token;

      if (!token) {
        throw new Error("Le serveur n'a pas retourné de token.");
      }

      // Étape 2 : Enregistrement du token

      localStorage.removeItem("access_token");
      sessionStorage.removeItem("access_token");

      if (remember) {
        localStorage.setItem("access_token", token);
      } else {
        sessionStorage.setItem("access_token", token);
      }

      console.log("Token enregistré.");

      // Étape 3 : Récupération des informations utilisateur

      console.log("Récupération des informations utilisateur...");

      const userResponse = await api.get("/auth/me");

      console.log("Informations utilisateur :", userResponse.data);

      const userData = prepareUserData(userResponse.data);

      console.log("Données préparées :", userData);

      // Étape 4 : Affichage du Dashboard

      setUser(userData);
      setPage("dashboard");
      setMessage("");

      console.log("Redirection vers le Dashboard demandée.");

    } catch (error) {
      console.error("Erreur pendant le Login :", error);
      console.error("Détails de l'erreur :", error.response?.data || error.message);

      localStorage.removeItem("access_token");
      sessionStorage.removeItem("access_token");

      setUser(null);

      showMessage(getErrorMessage(error), "error");

    } finally {
      setLoading(false);
    }
  };

  // ================= RÉINITIALISATION =================

  const handleReset = (e) => {
    e.preventDefault();

    showMessage(
      "La fonctionnalité de réinitialisation n'est pas encore connectée.",
      "error"
    );
  };

  // ================= CHANGEMENT DE LANGUE =================

  const toggleLanguage = () => {
    setLanguage((current) => (current === "fr" ? "en" : "fr"));
    setMessage("");
  };

  // ================= CHANGEMENT DE PAGE =================

  const changePage = (newPage) => {
    setPage(newPage);
    setMessage("");
  };

  // ================= DÉCONNEXION =================

  const handleLogout = () => {
    localStorage.removeItem("access_token");
    sessionStorage.removeItem("access_token");

    setUser(null);
    setPage("login");
    setMessage("");
  };

  // ================= DASHBOARD =================

  if (page === "dashboard" && user) {
    return (
      <Dashboard
        onLogout={handleLogout}
        organizationName={user.organizationName}
        userEmail={user.email}
        userRole={user.role}
      />
    );
  }

  // ================= AUTHENTIFICATION =================

  return (
    <main className="auth-container" lang={language}>
      <button
        type="button"
        className="language-switch"
        onClick={toggleLanguage}
        aria-label="Changer de langue"
      >
        {t.switchLanguage}
      </button>

      <section className="form-panel">
        <div className="auth-form">
          {message && (
            <div
              className={`auth-message ${messageType}`}
              role="alert"
            >
              {message}
            </div>
          )}

          {/* CONNEXION */}

          {page === "login" && (
            <div className="form-content">
              <h2>{t.welcomeBack}</h2>
              <p className="subtitle">{t.loginSubtitle}</p>

              <form onSubmit={handleLogin}>
                <Field
                  id="login-email"
                  name="email"
                  label={t.email}
                  placeholder={t.emailPlaceholder}
                  type="email"
                  icon="email"
                  autoComplete="email"
                  language={language}
                />

                <Field
                  id="login-password"
                  name="password"
                  label={t.password}
                  placeholder={t.passwordPlaceholder}
                  type="password"
                  icon="lock"
                  autoComplete="current-password"
                  language={language}
                />

                <div className="login-options">
                  <button
                    type="button"
                    className="link-btn"
                    onClick={() => changePage("reset")}
                  >
                    {t.forgotPassword}
                  </button>

                  <label className="remember-label">
                    <input
                      type="checkbox"
                      checked={remember}
                      onChange={(e) => setRemember(e.target.checked)}
                    />
                    {t.rememberMe}
                  </label>
                </div>

                <button
                  type="submit"
                  className="primary-btn"
                  disabled={loading}
                >
                  {loading ? t.loading : t.signIn}
                </button>
              </form>

              <p className="switch-text">
                {t.noAccount}{" "}
                <button
                  type="button"
                  className="link-btn"
                  onClick={() => changePage("register")}
                >
                  {t.createAccount}
                </button>
              </p>
            </div>
          )}

          {/* INSCRIPTION */}

          {page === "register" && (
            <div className="form-content">
              <h2>{t.createTitle}</h2>
              <p className="subtitle">{t.createSubtitle}</p>

              <form onSubmit={handleRegister}>
                <Field
                  id="reg-company"
                  name="organization_name"
                  label={t.company}
                  placeholder={t.companyPlaceholder}
                  icon="company"
                  autoComplete="organization"
                  language={language}
                />

                <Field
                  id="reg-email"
                  name="email"
                  label={t.email}
                  placeholder={t.emailPlaceholder}
                  type="email"
                  icon="email"
                  autoComplete="email"
                  language={language}
                />

                <Field
                  id="reg-password"
                  name="password"
                  label={t.password}
                  placeholder={t.minPassword}
                  type="password"
                  icon="lock"
                  autoComplete="new-password"
                  minLength={8}
                  language={language}
                />

                <Field
                  id="reg-confirm"
                  name="confirm_password"
                  label={t.confirmPassword}
                  placeholder={t.confirmPassword}
                  type="password"
                  icon="lock"
                  autoComplete="new-password"
                  minLength={8}
                  language={language}
                />

                <button
                  type="submit"
                  className="primary-btn"
                  disabled={loading}
                >
                  {loading ? t.loading : t.createAccount}
                </button>
              </form>

              <p className="switch-text">
                {t.hasAccount}{" "}
                <button
                  type="button"
                  className="link-btn"
                  onClick={() => changePage("login")}
                >
                  {t.signIn}
                </button>
              </p>
            </div>
          )}

          {/* RÉINITIALISATION */}

          {page === "reset" && (
            <div className="form-content">
              <h2>{t.resetTitle}</h2>
              <p className="subtitle">{t.resetSubtitle}</p>

              <form onSubmit={handleReset}>
                <Field
                  id="reset-email"
                  name="email"
                  label={t.email}
                  placeholder={t.emailPlaceholder}
                  type="email"
                  icon="email"
                  autoComplete="email"
                  language={language}
                />

                <Field
                  id="reset-password"
                  name="new_password"
                  label={t.newPassword}
                  placeholder={t.minPassword}
                  type="password"
                  icon="lock"
                  autoComplete="new-password"
                  minLength={8}
                  language={language}
                />

                <Field
                  id="reset-confirm"
                  name="confirm_new_password"
                  label={t.confirmNewPassword}
                  placeholder={t.confirmPassword}
                  type="password"
                  icon="lock"
                  autoComplete="new-password"
                  minLength={8}
                  language={language}
                />

                <button type="submit" className="primary-btn">
                  {t.resetButton}
                </button>
              </form>

              <p className="switch-text">
                <button
                  type="button"
                  className="link-btn"
                  onClick={() => changePage("login")}
                >
                  {t.backToLogin}
                </button>
              </p>
            </div>
          )}
        </div>
      </section>

      {/* PANNEAU DE PRÉSENTATION */}

      <section className="welcome-panel">
        <div className="brand">
          <span className="brand-logo">FG</span>
        </div>

        <div className="welcome-content">
          <h1>{t.welcomeTitle}</h1>
          <p>{t.welcomeDescription}</p>
        </div>

        <div className="welcome-decoration" aria-hidden="true">
          <div className="decoration-circle circle-one"></div>
          <div className="decoration-circle circle-two"></div>
          <div className="decoration-circle circle-three"></div>
        </div>

        <span className="copyright">{t.copyright}</span>
      </section>

      <span className="scroll-indicator" aria-hidden="true">
        ↓
      </span>
    </main>
  );
}

export default App;
