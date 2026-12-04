
import { useState, useEffect, useCallback } from "react";
import api from "./api";
import Dashboard from "./Dashboard";
import "./Login.css";

function readInitialResetLink() {
  const match = window.location.hash.match(/^#reset(?:\?(.*))?$/);
  if (!match) return { detected: false, token: "" };

  const token = new URLSearchParams(match[1] || "").get("token") || "";
  return { detected: true, token };
}

function readInitialInvitationLink() {
  const url = new URL(window.location.href);
  const detected = url.pathname.replace(/\/+$/, "") === "/accept-invitation";
  return {
    detected,
    token: detected ? url.searchParams.get("token") || "" : "",
  };
}

function isPasswordResetTokenFormatValid(token) {
  return /^[A-Za-z0-9_-]{43}$/.test(token);
}

// ================= TRADUCTIONS =================

const translations = {
  fr: {
    switchLanguage: "EN",
    invitationTitle: "Accepter l’invitation",
    invitationSubtitle: "Choisissez un mot de passe pour rejoindre votre organisation.",
    invitationPassword: "Choisir un mot de passe",
    invitationConfirmPassword: "Confirmer le mot de passe",
    invitationPasswordRequirements: "Le mot de passe doit contenir au moins 8 caractères, au maximum 72 octets UTF-8, au moins une lettre et un chiffre.",
    invitationSubmit: "Créer mon compte",
    invitationSuccess: "Invitation acceptée. Vous pouvez maintenant vous connecter.",
    invitationInvalidOrUsed: "Ce lien d’invitation est invalide, expiré ou déjà utilisé. Demandez une nouvelle invitation à l’administrateur.",
    invitationAccountExists: "Un compte existe déjà pour cette adresse. S’il s’agit d’une invitation déjà acceptée, connectez-vous ; sinon, contactez l’administrateur.",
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
    fullName: "Nom complet (facultatif)",
    confirmPassword: "Confirmer le mot de passe",
    minPassword: "Au moins 8 caractères",
    hasAccount: "Vous avez déjà un compte ?",
    resetTitle: "Réinitialiser votre mot de passe",
    resetSubtitle: "Saisissez votre adresse e-mail pour recevoir un lien de réinitialisation.",
    resetConfirmSubtitle: "Choisissez un nouveau mot de passe.",
    resetRequestButton: "Envoyer le lien",
    newPassword: "Nouveau mot de passe",
    confirmNewPassword: "Confirmer le nouveau mot de passe",
    resetButton: "Réinitialiser le mot de passe",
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
    networkError: "Impossible de contacter le serveur. Vérifiez que le backend est actif.",
    resetUnavailable: "L’envoi des e-mails de réinitialisation n’est pas configuré. Contactez l’assistance.",
    resetRequested: "Si le compte existe, des instructions seront envoyées.",
    resetInvalid: "Ce lien est invalide ou expiré. Demandez un nouveau lien.",
    resetCompleted: "Votre mot de passe a été réinitialisé. Vous pouvez vous connecter.",
    resetPasswordRequirements: "Le mot de passe doit contenir au moins 8 caractères, au maximum 72 octets UTF-8, au moins une lettre et un chiffre.",
    loading: "Veuillez patienter...",
  },

  en: {
    switchLanguage: "FR",
    invitationTitle: "Accept invitation",
    invitationSubtitle: "Choose a password to join your organization.",
    invitationPassword: "Choose a password",
    invitationConfirmPassword: "Confirm password",
    invitationPasswordRequirements: "The password must contain at least 8 characters, no more than 72 UTF-8 bytes, at least one letter, and at least one digit.",
    invitationSubmit: "Create my account",
    invitationSuccess: "Invitation accepted. You can now sign in.",
    invitationInvalidOrUsed: "This invitation link is invalid, expired, or already used. Ask your administrator for a new invitation.",
    invitationAccountExists: "An account already exists for this address. If the invitation was already accepted, sign in; otherwise contact your administrator.",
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
    fullName: "Full name (optional)",
    confirmPassword: "Confirm password",
    minPassword: "At least 8 characters",
    hasAccount: "Already have an account?",
    resetTitle: "Reset your password",
    resetSubtitle: "Enter your email address to receive a password reset link.",
    resetConfirmSubtitle: "Choose a new password.",
    resetRequestButton: "Send reset link",
    newPassword: "New password",
    confirmNewPassword: "Confirm new password",
    resetButton: "Reset password",
    backToLogin: "Back to login",
    welcomeTitle: "Welcome to FraudGuard SaaS",
    welcomeDescription: "Your intelligent platform for financial fraud detection.",
    show: "Show",
    hide: "Hide",
    copyright: "© 2026 FraudGuard. All rights reserved.",
    passwordMismatch: "Passwords do not match.",
    registerSuccess: "Account created successfully! You can now sign in.",
    invalidCredentials: "Incorrect email or password.",
    genericError: "An error occurred. Please try again.",
    networkError: "Unable to contact the server. Check that the backend is running.",
    resetUnavailable: "Password reset email delivery is not configured. Please contact support.",
    resetRequested: "If the account exists, instructions will be sent.",
    resetInvalid: "This link is invalid or expired. Request a new link.",
    resetCompleted: "Your password has been reset. You can sign in.",
    resetPasswordRequirements: "The password must contain at least 8 characters, no more than 72 UTF-8 bytes, at least one letter, and at least one digit.",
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
              aria-label={visible ? t.hide : t.show}
              aria-pressed={visible}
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
  const [initialResetLink] = useState(readInitialResetLink);
  const [initialInvitationLink] = useState(readInitialInvitationLink);
  const [page, setPage] = useState(
    initialResetLink.detected
      ? "reset"
      : initialInvitationLink.detected
        ? "invitation"
        : "login"
  );
  const [language, setLanguage] = useState("fr");
  const [remember, setRemember] = useState(false);
  const [loading, setLoading] = useState(false);
  const hasValidResetLink = isPasswordResetTokenFormatValid(initialResetLink.token);
  const hasMalformedResetLink = initialResetLink.detected && !hasValidResetLink;
  const hasMissingInvitationToken = initialInvitationLink.detected && !initialInvitationLink.token;
  const [message, setMessage] = useState(
    hasMalformedResetLink
      ? translations.fr.resetInvalid
      : hasMissingInvitationToken
        ? translations.fr.invitationInvalidOrUsed
        : ""
  );
  const [messageType, setMessageType] = useState(
    hasMalformedResetLink || hasMissingInvitationToken ? "error" : ""
  );
  const [user, setUser] = useState(null);
  const [resetToken, setResetToken] = useState(
    hasValidResetLink ? initialResetLink.token : ""
  );
  const [resetLinkFlow, setResetLinkFlow] = useState(
    initialResetLink.detected && hasValidResetLink
  );
  const [invitationToken] = useState(initialInvitationLink.token);

  const t = translations[language];

  // ================= INFORMATIONS UTILISATEUR =================

  const prepareUserData = (userData) => {
    return {
      id: userData.id,
      email: userData.email,
      fullName: userData.full_name || "",
      role: userData.role,
      organizationId: userData.organization_id,
      organizationName: userData.organization_name || "",
    };
  };

  // ================= RESTAURATION DE SESSION =================

  useEffect(() => {
    if (initialResetLink.detected || initialInvitationLink.detected) {
      window.history.replaceState(null, "", window.location.pathname);
      return;
    }

    const restoreSession = async () => {
      const token =
        localStorage.getItem("access_token") ||
        sessionStorage.getItem("access_token");

      if (!token) {
        return;
      }

      try {
        const response = await api.get("/auth/me");

        setUser(prepareUserData(response.data));
        setPage("dashboard");
      } catch {
        localStorage.removeItem("access_token");
        sessionStorage.removeItem("access_token");

        setUser(null);
        setPage("login");
      }
    };

    restoreSession();
  }, [initialResetLink, initialInvitationLink]);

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
      return t.networkError;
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
    const fullName = formData.get("full_name").trim();

    if (password !== confirmPassword) {
      showMessage(t.passwordMismatch, "error");
      return;
    }

    const registerData = {
      organization_name: organizationName,
      ...(fullName ? { full_name: fullName } : {}),
      email,
      password,
    };

    try {
      setLoading(true);
      setMessage("");

      await api.post("/auth/register", registerData);

      form.reset();

      showMessage(t.registerSuccess, "success");

      setTimeout(() => {
        setPage("login");
        setMessage("");
      }, 1800);
    } catch (error) {
      showMessage(getErrorMessage(error), "error");
    } finally {
      setLoading(false);
    }
  };

  // ================= CONNEXION =================

  const handleLogin = async (e) => {
    e.preventDefault();

    const formData = new FormData(e.currentTarget);

    const loginData = {
      email: formData.get("email").trim(),
      password: formData.get("password"),
    };

    try {
      setLoading(true);
      setMessage("");

      // Étape 1 : Authentification

      const response = await api.post("/auth/login", loginData);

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

      const userResponse = await api.get("/auth/me");
      const userData = prepareUserData(userResponse.data);

      // Étape 4 : Affichage du Dashboard

      setUser(userData);
      setPage("dashboard");
      setMessage("");

    } catch (error) {
      localStorage.removeItem("access_token");
      sessionStorage.removeItem("access_token");

      setUser(null);

      showMessage(getErrorMessage(error), "error");

    } finally {
      setLoading(false);
    }
  };

  // ================= RÉINITIALISATION =================

  const handleReset = async (e) => {
    e.preventDefault();
    if (loading) return;
    const form = e.currentTarget;
    const formData = new FormData(form);
    try {
      setLoading(true);
      setMessage("");
      if (!resetLinkFlow || !resetToken) {
        await api.post("/auth/password-reset/request", {
          email: formData.get("email").trim(),
        });
        setResetLinkFlow(false);
        showMessage(t.resetRequested, "success");
        return;
      }
      const password = formData.get("new_password");
      if (password !== formData.get("confirm_new_password")) {
        showMessage(t.passwordMismatch, "error");
        return;
      }
      const passwordByteLength = new TextEncoder().encode(password).length;
      if (
        [...password].length < 8
        || passwordByteLength > 72
        || !/\p{L}/u.test(password)
        || !/[\p{Nd}\p{No}]/u.test(password)
      ) {
        showMessage(t.resetPasswordRequirements, "error");
        return;
      }
      await api.post("/auth/password-reset/confirm", {
        token: resetToken,
        password,
      });
      localStorage.removeItem("access_token");
      sessionStorage.removeItem("access_token");
      setUser(null);
      setResetToken("");
      setResetLinkFlow(false);
      form.reset();
      setPage("login");
      showMessage(t.resetCompleted, "success");
    } catch (error) {
      if (error.response?.status === 503) {
        showMessage(t.resetUnavailable, "error");
      } else if (resetToken && error.response?.status === 400) {
        setResetToken("");
        setResetLinkFlow(false);
        form.reset();
        showMessage(t.resetInvalid, "error");
      } else if (resetToken && error.response?.status === 422) {
        showMessage(t.resetPasswordRequirements, "error");
      } else {
        showMessage(getErrorMessage(error), "error");
      }
    } finally {
      setLoading(false);
    }
  };

  // ================= ACCEPTATION D'INVITATION =================

  const handleAcceptInvitation = async (e) => {
    e.preventDefault();
    if (loading) return;

    if (!invitationToken) {
      showMessage(t.invitationInvalidOrUsed, "error");
      return;
    }

    const form = e.currentTarget;
    const formData = new FormData(form);
    const password = formData.get("invitation_password");
    const confirmPassword = formData.get("confirm_invitation_password");

    if (password !== confirmPassword) {
      showMessage(t.passwordMismatch, "error");
      return;
    }

    const passwordLength = [...password].length;
    const passwordByteLength = new TextEncoder().encode(password).length;
    if (
      passwordLength < 8
      || passwordByteLength > 72
      || !/\p{L}/u.test(password)
      || !/[\p{Nd}\p{No}]/u.test(password)
    ) {
      showMessage(t.invitationPasswordRequirements, "error");
      return;
    }

    try {
      setLoading(true);
      setMessage("");
      await api.post("/auth/accept-invitation", {
        token: invitationToken,
        password,
      });
      form.reset();
      setPage("login");
      showMessage(t.invitationSuccess, "success");
    } catch (error) {
      if (error.response?.status === 400) {
        showMessage(t.invitationInvalidOrUsed, "error");
      } else if (error.response?.status === 409) {
        showMessage(t.invitationAccountExists, "error");
      } else if (error.response?.status === 422) {
        showMessage(t.invitationPasswordRequirements, "error");
      } else {
        showMessage(getErrorMessage(error), "error");
      }
    } finally {
      setLoading(false);
    }
  };

  // ================= CHANGEMENT DE LANGUE =================

  const toggleLanguage = () => {
    setLanguage((current) => (current === "fr" ? "en" : "fr"));
    setMessage("");
  };

  // ================= CHANGEMENT DE PAGE =================

  const changePage = (newPage) => {
    setResetToken("");
    setResetLinkFlow(false);
    setPage(newPage);
    setMessage("");
  };

  const openPasswordResetRequest = () => {
    setResetToken("");
    setResetLinkFlow(false);
    setPage("reset");
    setMessage("");
  };

  // ================= DÉCONNEXION =================

  const handleLogout = useCallback(() => {
    localStorage.removeItem("access_token");
    sessionStorage.removeItem("access_token");

    setUser(null);
    setPage("login");
    setMessage("");
    setResetToken("");
    setResetLinkFlow(false);
  }, []);

  // ================= DASHBOARD =================

  if (page === "dashboard" && user) {
    return (
      <Dashboard
        onLogout={handleLogout}
        currentUserId={user.id}
        organizationName={user.organizationName}
        userEmail={user.email}
        userRole={user.role}
        userFullName={user.fullName}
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
                    onClick={openPasswordResetRequest}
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
                  id="reg-full-name"
                  name="full_name"
                  label={t.fullName}
                  placeholder={t.fullName}
                  autoComplete="name"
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
              <p className="subtitle">
                {resetLinkFlow ? t.resetConfirmSubtitle : t.resetSubtitle}
              </p>

              <form onSubmit={handleReset}>
                {!resetLinkFlow ? (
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
                ) : (
                  <>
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
                  </>
                )}

                <button type="submit" className="primary-btn" disabled={loading}>
                  {loading ? t.loading : resetLinkFlow ? t.resetButton : t.resetRequestButton}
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

          {page === "invitation" && (
            <div className="form-content">
              <h2>{t.invitationTitle}</h2>
              <p className="subtitle">{t.invitationSubtitle}</p>

              {invitationToken && (
                <form onSubmit={handleAcceptInvitation}>
                  <Field
                    id="invitation-password"
                    name="invitation_password"
                    label={t.invitationPassword}
                    placeholder={t.minPassword}
                    type="password"
                    icon="lock"
                    autoComplete="new-password"
                    language={language}
                  />

                  <Field
                    id="confirm-invitation-password"
                    name="confirm_invitation_password"
                    label={t.invitationConfirmPassword}
                    placeholder={t.confirmPassword}
                    type="password"
                    icon="lock"
                    autoComplete="new-password"
                    language={language}
                  />

                  <p className="subtitle">{t.invitationPasswordRequirements}</p>
                  <button type="submit" className="primary-btn" disabled={loading}>
                    {loading ? t.loading : t.invitationSubmit}
                  </button>
                </form>
              )}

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
