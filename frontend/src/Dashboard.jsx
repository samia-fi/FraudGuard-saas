
import { useEffect, useState } from "react";
import api from "./api";
import "./Dashboard.css";

const translations = {
  fr: {
    workspace: "VOTRE ESPACE DE TRAVAIL",
    platformSubtitle: "PLATEFORME DE DÉTECTION DE FRAUDE",
    welcome: "Bienvenue,",
    welcomeDescription: "Heureux de vous retrouver. Voici un aperçu de votre activité aujourd'hui.",
    menu: "MENU PRINCIPAL",
    help: "Besoin d'aide ?",
    helpDescription: "Ouvrir Gmail pour nous contacter.",
    logout: "Déconnexion",
    user: "Utilisateur",
    admin: "Administrateur",
    nav: {
      Dashboard: "Tableau de bord",
      Transactions: "Transactions",
      Reviews: "File de revue",
      Risk: "Configuration du risque",
      Blocklist: "Liste de blocage",
      API: "Clés API",
      Team: "Gestion de l’équipe",
      Settings: "Paramètres",
      Profile: "Mon profil",
    },
    notifications: "Notifications",
    notificationTitle: "Aucune notification",
    notificationDescription: "L’API actuelle ne fournit pas de notifications.",
    notificationInfo: "",
    now: "À l'instant",
    info: "Information",
    account: "Mon compte",
    profile: "Mon profil",
    fullName: "Nom complet",
    email: "Adresse e-mail",
    company: "Entreprise",
    role: "Rôle",
    notProvided: "Non renseigné",
    organizationFallback: "Mon organisation",
    ownerRole: "Propriétaire",
    adminRole: "Administrateur",
    memberRole: "Membre",
    superAdminRole: "Super-administrateur",
    accountDescription: "Bienvenue sur votre espace FraudGuard.",
    profileDescription: "Consultez les informations de votre compte.",
    stats: {
      transactions: "Transactions totales",
      rejected: "Transactions refusées",
      rate: "Taux de refus",
      reviews: "Revues en attente",
    },
    waiting: "Chargement des données…",
    loadError: "Impossible de charger les statistiques. Réessayez.",
    quotaTitle: "Quota quotidien",
    quotaPerDay: (limit) => `${limit} transactions / jour`,
    quotaUsage: (used, limit) => `${used} / ${limit} transactions aujourd’hui`,
    quotaRemaining: (count) => `${count} transaction${count > 1 ? "s" : ""} restante${count > 1 ? "s" : ""}`,
    quotaReached: "La limite quotidienne de votre organisation est atteinte.",
    quotaProgress: (percentage) => `${percentage}% utilisé`,
    planBadge: (plan) => `PLAN ${plan}`,
    quotaModalTitle: "Votre quota journalier est atteint",
    proQuotaModalTitle: "Votre quota journalier PRO est atteint",
    quotaModalUsage: (used, limit) => `${used} / ${limit} transactions utilisées`,
    contactAdmin: "Contacter l’administrateur",
    upgradeTitle: "Passez au plan PRO",
    upgradeDailyLimit: (limit) => `Jusqu'à ${limit} transactions par jour`,
    proBenefitsTitle: "Fonctionnalités PRO disponibles",
    proBenefits: ["Seuils de décision personnalisés", "Liste de blocage", "Webhook de décision", "Optimisation des seuils"],
    requestUpgrade: "Demander le passage au plan PRO",
    refreshQuota: "Actualiser le quota",
    closeQuotaModal: "Continuer vers le tableau de bord",
    resetQuota: (value) => `Le quota sera réinitialisé à ${value}.`,
    upgradeEmailSubject: "Demande de passage au plan PRO",
    upgradeEmailBody: "Bonjour, je souhaite demander le passage de mon organisation au plan PRO.",
    periodLabel: (days) => `Sur ${days} jours`,
    snapshotLabel: "Valeur actuelle",
    unavailable: "Non fourni par l’API actuelle",
    noActivityData: "Aucune activité récente n’est fournie par l’API.",
    riskRejectionRate: "Taux de refus",
    riskManualReviews: "Transactions envoyées en revue",
    riskPendingReviews: "Revues en attente actuellement",
    riskFraudAvoided: "Montant estimé de fraude évitée",
    alertsLoading: "Chargement des alertes…",
    alertsError: "Impossible de charger les alertes.",
    alertsEmpty: "Aucune revue en attente, fraude confirmée ou transaction refusée dans les éléments récents.",
    pendingReviewAlerts: "Revues en attente",
    confirmedFraudAlerts: "Fraudes confirmées",
    rejectedTransactionAlerts: "Transactions refusées",
    recentReview: "Revue manuelle",
    activityLoading: "Chargement de l’activité récente…",
    activityError: "Impossible de charger l’activité récente.",
    activityEmpty: "Aucune transaction récente à afficher.",
    chartTitle: "Vue générale des transactions",
    chartDescription: "Évolution de votre activité",
    chartPlaceholder: "Graphique des transactions",
    chartInfo: "Transactions enregistrées par jour en UTC.",
    chartLoading: "Chargement de la série…",
    chartError: "Impossible de charger la série des transactions.",
    chartEmpty: "Aucune série de transactions disponible.",
    seven: "7 jours",
    thirty: "30 jours",
    ninety: "90 jours",
    riskTitle: "Vue du risque",
    riskDescription: "Indicateurs réels sur la période sélectionnée",
    riskWaiting: "Indicateur indisponible",
    riskInfo: "Ces indicateurs décrivent les décisions et revues observées ; aucun score global n’est calculé.",
    alerts: "Alertes de fraude",
    alertsDescription: "Revues en attente, fraudes confirmées et transactions refusées.",
    noAlerts: "Aucune donnée d’alerte",
    noAlertsDescription: "Aucune alerte récente dans les données disponibles.",
    activity: "Activité récente",
    activityDescription: "Transactions les plus récentes de votre organisation.",
    loginActivity: "",
    loginDescription: "",
    currentSession: "",
    workspaceActivity: "",
    workspaceDescription: "",
    today: "Aujourd'hui",
    footer: "Protection intelligente contre la fraude.",
    comingSoon: "Cette section sera bientôt disponible dans votre espace FraudGuard.",
    back: "Retour au tableau de bord",
    transactionsDescription: "Transactions notées pour votre organisation.",
    transactionId: "Référence",
    amount: "Montant",
    decision: "Décision",
    fraudScore: "Score de fraude",
    transactionDate: "Date",
    transactionReason: "Motif",
    transactionLoading: "Chargement des transactions…",
    transactionError: "Impossible de charger les transactions. Réessayez.",
    transactionEmpty: "Aucune transaction à afficher.",
    transactionRetry: "Réessayer",
    paginationSummary: (start, end, total) => `${start}–${end} sur ${total}`,
    previousPage: "Précédent",
    nextPage: "Suivant",
    decisionLabels: { ACCEPTED: "Acceptée", REJECTED: "Refusée", MANUAL_REVIEW: "Revue manuelle" },
    reviewDescription: "Transactions en attente de vérification manuelle.",
    reviewReference: "Référence",
    reviewAmount: "Montant",
    reviewScore: "Score de fraude",
    reviewReason: "Motif de revue",
    reviewCountry: "Pays",
    reviewQueued: "Ajoutée à la file",
    reviewStatus: "Statut",
    pendingStatus: "En attente",
    reviewStatusLabels: { PENDING: "En attente", DONE: "Traitée" },
    legitimateAction: "Marquer comme légitime",
    fraudAction: "Confirmer la fraude",
    reviewLoading: "Chargement de la file de revue…",
    reviewSaving: "Enregistrement…",
    reviewError: "Impossible de charger la file de revue. Réessayez.",
    reviewEmpty: "Aucune transaction en attente de revue.",
    reviewRetry: "Réessayer",
    reviewActionError: "La décision n’a pas pu être enregistrée.",
    reviewConflict: "Cette revue a déjà été traitée. La file a été actualisée.",
    reviewConfirmLegitimate: (reference) => `Confirmer que « ${reference} » est légitime ?`,
    reviewConfirmFraud: (reference) => `Confirmer que « ${reference} » est frauduleuse ?`,
    riskPageDescription: "Réglez les seuils et consultez les règles de votre organisation.",
    riskLoading: "Chargement de la configuration du risque…",
    riskLoadError: "Impossible de charger la configuration du risque.",
    riskForbidden: "La configuration du risque est réservée aux propriétaires et administrateurs.",
    riskRetry: "Réessayer",
    riskPlan: "Offre actuelle",
    proRequired: "Cette option est réservée à l’offre Pro.",
    riskSettings: "Paramètres de décision",
    maxAmount: "Montant maximal",
    noMaxAmount: "Aucune limite",
    reviewThreshold: "Seuil de revue (%)",
    rejectThreshold: "Seuil de refus (%)",
    reviewCost: "Coût d’une revue",
    falseRejectLossRatio: "Perte en cas de faux refus (%)",
    webhook: "Webhook de décision",
    webhookConfigured: "Une URL de webhook est configurée.",
    webhookNotConfigured: "Aucune URL de webhook n’est configurée.",
    webhookUrl: "Nouvelle URL de webhook",
    webhookUrlPlaceholder: "https://exemple.com/webhook",
    clearWebhook: "Supprimer le webhook",
    saveRiskSettings: "Enregistrer les paramètres",
    riskSaving: "Enregistrement…",
    riskSaved: "Configuration enregistrée.",
    riskSaveError: "Impossible d’enregistrer la configuration.",
    riskInvalidThreshold: "Les seuils doivent être compris entre 0 et 100, et le seuil de refus doit dépasser celui de revue.",
    riskInvalidAmount: "Le montant maximal doit être supérieur à zéro.",
    riskInvalidCost: "Le coût doit être un nombre positif ou nul.",
    riskInvalidRatio: "La perte doit être comprise entre 0 et 100 %.",
    riskInvalidWebhook: "Saisissez une URL HTTP ou HTTPS valide de 500 caractères maximum.",
    webhookCleared: "Webhook supprimé.",
    blocklistTitle: "Liste de blocage",
    blocklistDescription: "Les valeurs sensibles sont masquées dans cette vue.",
    blocklistType: "Type d’élément",
    blocklistValue: "Valeur à bloquer",
    blocklistIp: "Adresse IP",
    blocklistCard: "Hash de carte",
    blocklistCountry: "Pays",
    protectedValue: "Valeur masquée",
    addBlocklist: "Ajouter à la liste",
    removeBlocklist: "Supprimer",
    blocklistEmpty: "Aucun élément dans la liste de blocage.",
    blocklistAdded: "Élément ajouté à la liste.",
    blocklistRemoved: "Élément supprimé.",
    blocklistError: "Impossible de mettre à jour la liste de blocage.",
    blocklistDuplicate: "Cet élément est déjà dans la liste.",
    blocklistFull: "La liste a atteint sa capacité maximale.",
    blocklistInvalid: "Vérifiez le format de la valeur et réessayez.",
    confirmRemoveBlocklist: "Supprimer cet élément de la liste de blocage ?",
    thresholdOptimization: "Optimisation des seuils",
    thresholdDescription: "La simulation utilise uniquement les revues déjà tranchées.",
    simulateThresholds: "Simuler les seuils",
    applyThresholds: "Appliquer les seuils recommandés",
    confirmApplyThresholds: "Appliquer ces seuils modifiera la configuration de risque de votre organisation. Continuer ?",
    thresholdResults: "Résultat de la simulation",
    currentCost: "Coût actuel estimé",
    optimalCost: "Coût optimal estimé",
    samplesUsed: "Dossiers analysés",
    noThresholdImprovement: "Aucune amélioration applicable n’a été trouvée.",
    thresholdRecommendation: "Une recommandation de seuil est disponible.",
    thresholdApplied: "Les seuils recommandés ont été appliqués.",
    thresholdSimulationError: "Impossible de calculer les seuils.",
    thresholdApplyError: "Impossible d’appliquer les seuils.",
    confirmClearWebhook: "Supprimer l’URL de webhook configurée ?",
    blocklistLoading: "Chargement de la liste de blocage…",
    blocklistLoadError: "Impossible de charger la liste de blocage.",
    retry: "Réessayer",
    apiKeysDescription: "Créez et gérez les clés API de votre organisation.",
    apiKeyName: "Nom de la clé",
    apiKeyNamePlaceholder: "Ex. Intégration boutique",
    createApiKey: "Créer une clé API",
    apiKeyCreated: "Clé créée. Copiez-la maintenant : elle ne sera plus affichée.",
    apiKeyCopied: "Clé copiée dans le presse-papiers.",
    apiKeyCopy: "Copier la clé",
    apiKeyHide: "Masquer la clé",
    apiKeyCopyError: "Impossible de copier la clé automatiquement.",
    apiKeyLoading: "Chargement des clés API…",
    apiKeyLoadError: "Impossible de charger les clés API.",
    apiKeyForbidden: "La gestion des clés API est réservée aux propriétaires et administrateurs.",
    apiKeyEmpty: "Aucune clé API.",
    apiKeyLastUsed: "Dernière utilisation",
    apiKeyNeverUsed: "Jamais utilisée",
    apiKeyActive: "Active",
    apiKeyRevokedStatus: "Révoquée",
    memberActive: "Actif",
    memberInactive: "Désactivé",
    revokeApiKey: "Révoquer",
    confirmRevokeApiKey: "Révoquer cette clé API ? Cette action est immédiate.",
    apiKeyCreateError: "Impossible de créer la clé API.",
    apiKeyRevokeError: "Impossible de révoquer la clé API.",
    apiKeyRevoked: "Clé API révoquée.",
    teamDescription: "Gérez les membres et les invitations de votre organisation.",
    teamLoading: "Chargement de l’équipe…",
    teamLoadError: "Impossible de charger les informations de l’équipe.",
    teamForbidden: "La gestion de l’équipe est réservée aux propriétaires et administrateurs.",
    teamMembers: "Membres",
    teamInvitations: "Invitations",
    teamEmpty: "Aucun membre à afficher.",
    invitationsEmpty: "Aucune invitation à afficher.",
    inviteEmail: "Adresse e-mail du collègue",
    inviteRole: "Rôle proposé",
    inviteMember: "Inviter un collègue",
    inviteSent: "Invitation créée. La réception du message dépend de la configuration e-mail.",
    inviteError: "Impossible de créer l’invitation.",
    inviteConflict: "Un compte existe déjà avec cette adresse e-mail.",
    invitationPending: "En attente",
    invitationAccepted: "Acceptée",
    invitationExpired: "Expirée",
    changeRole: "Modifier le rôle",
    roleUpdated: "Rôle mis à jour.",
    roleUpdateError: "Impossible de modifier le rôle.",
    noTeamActions: "L’API ne propose pas la suppression d’un membre ni l’annulation d’une invitation.",
    settingsDescription: "Préférences de cette interface et informations de votre compte.",
    languagePreference: "Langue de l’interface",
    languageSessionOnly: "Ce choix s’applique à cette session et n’est pas enregistré par l’API.",
    french: "Français",
    english: "Anglais",
    accountSettings: "Compte",
  },

  en: {
    workspace: "YOUR WORKSPACE",
    platformSubtitle: "FRAUD DETECTION PLATFORM",
    welcome: "Welcome,",
    welcomeDescription: "Glad to see you again. Here is an overview of your activity today.",
    menu: "MAIN MENU",
    help: "Need help?",
    helpDescription: "Open Gmail to contact us.",
    logout: "Log out",
    user: "User",
    admin: "Administrator",
    nav: {
      Dashboard: "Dashboard",
      Transactions: "Transactions",
      Reviews: "Review Queue",
      Risk: "Risk Configuration",
      Blocklist: "Blocklist",
      API: "API Keys",
      Team: "Team Management",
      Settings: "Settings",
      Profile: "My Profile",
    },
    notifications: "Notifications",
    notificationTitle: "No notifications",
    notificationDescription: "The current API does not provide notifications.",
    notificationInfo: "",
    now: "Just now",
    info: "Information",
    account: "My account",
    profile: "My Profile",
    fullName: "Full name",
    email: "Email",
    company: "Company",
    role: "Role",
    notProvided: "Not provided",
    organizationFallback: "My organization",
    ownerRole: "Owner",
    adminRole: "Administrator",
    memberRole: "Member",
    superAdminRole: "Super administrator",
    accountDescription: "Welcome to your FraudGuard workspace.",
    profileDescription: "Review your account information.",
    stats: {
      transactions: "Total Transactions",
      rejected: "Rejected transactions",
      rate: "Rejection rate",
      reviews: "Pending Reviews",
    },
    waiting: "Loading data…",
    loadError: "Unable to load dashboard statistics. Please try again.",
    quotaTitle: "Daily quota",
    quotaPerDay: (limit) => `${limit} transactions / day`,
    quotaUsage: (used, limit) => `${used} / ${limit} transactions today`,
    quotaRemaining: (count) => `${count} transaction${count === 1 ? "" : "s"} remaining`,
    quotaReached: "Your organization has reached its daily transaction limit.",
    quotaProgress: (percentage) => `${percentage}% used`,
    planBadge: (plan) => `PLAN ${plan}`,
    quotaModalTitle: "Your daily quota has been reached",
    proQuotaModalTitle: "Your daily PRO quota has been reached",
    quotaModalUsage: (used, limit) => `${used} / ${limit} transactions used`,
    contactAdmin: "Contact the administrator",
    upgradeTitle: "Upgrade to the PRO plan",
    upgradeDailyLimit: (limit) => `Up to ${limit} transactions per day`,
    proBenefitsTitle: "Available PRO features",
    proBenefits: ["Custom decision thresholds", "Blocklist", "Decision webhook", "Threshold optimization"],
    requestUpgrade: "Request a PRO plan upgrade",
    refreshQuota: "Refresh quota",
    closeQuotaModal: "Continue to the dashboard",
    resetQuota: (value) => `Your quota resets at ${value}.`,
    upgradeEmailSubject: "Request to upgrade to the PRO plan",
    upgradeEmailBody: "Hello, I would like to request a PRO plan upgrade for my organization.",
    periodLabel: (days) => `Over ${days} days`,
    snapshotLabel: "Current value",
    unavailable: "Not provided by the current API",
    noActivityData: "The API does not provide a recent activity feed.",
    riskRejectionRate: "Rejection rate",
    riskManualReviews: "Transactions sent for review",
    riskPendingReviews: "Reviews currently pending",
    riskFraudAvoided: "Estimated fraud avoided",
    alertsLoading: "Loading alerts…",
    alertsError: "Unable to load alerts.",
    alertsEmpty: "No pending reviews, confirmed fraud reviews, or recent rejected transactions in the available records.",
    pendingReviewAlerts: "Pending reviews",
    confirmedFraudAlerts: "Confirmed fraud",
    rejectedTransactionAlerts: "Rejected transactions",
    recentReview: "Manual review",
    activityLoading: "Loading recent activity…",
    activityError: "Unable to load recent activity.",
    activityEmpty: "There are no recent transactions to display.",
    chartTitle: "Transaction Overview",
    chartDescription: "Your activity over time",
    chartPlaceholder: "Transaction chart",
    chartInfo: "Transactions recorded per day in UTC.",
    chartLoading: "Loading transaction series…",
    chartError: "Unable to load the transaction series.",
    chartEmpty: "No transaction series is available.",
    seven: "7 days",
    thirty: "30 days",
    ninety: "90 days",
    riskTitle: "Risk Overview",
    riskDescription: "Actual indicators for the selected period",
    riskWaiting: "Indicator unavailable",
    riskInfo: "These indicators describe observed decisions and reviews; no overall score is calculated.",
    alerts: "Fraud Alerts",
    alertsDescription: "Pending reviews, confirmed fraud, and rejected transactions.",
    noAlerts: "No alert data",
    noAlertsDescription: "There are no recent alerts in the available data.",
    activity: "Recent Activity",
    activityDescription: "Your organization’s most recent transactions.",
    loginActivity: "",
    loginDescription: "",
    currentSession: "",
    workspaceActivity: "",
    workspaceDescription: "",
    today: "Today",
    footer: "Intelligent fraud protection.",
    comingSoon: "This section will soon be available in your FraudGuard workspace.",
    back: "Back to Dashboard",
    transactionsDescription: "Transactions scored for your organization.",
    transactionId: "Reference",
    amount: "Amount",
    decision: "Decision",
    fraudScore: "Fraud score",
    transactionDate: "Date",
    transactionReason: "Reason",
    transactionLoading: "Loading transactions…",
    transactionError: "Unable to load transactions. Please try again.",
    transactionEmpty: "There are no transactions to display.",
    transactionRetry: "Retry",
    paginationSummary: (start, end, total) => `${start}–${end} of ${total}`,
    previousPage: "Previous",
    nextPage: "Next",
    decisionLabels: { ACCEPTED: "Accepted", REJECTED: "Rejected", MANUAL_REVIEW: "Manual review" },
    reviewDescription: "Transactions awaiting manual review.",
    reviewReference: "Reference",
    reviewAmount: "Amount",
    reviewScore: "Fraud score",
    reviewReason: "Review reason",
    reviewCountry: "Country",
    reviewQueued: "Queued",
    reviewStatus: "Status",
    pendingStatus: "Pending",
    reviewStatusLabels: { PENDING: "Pending", DONE: "Completed" },
    legitimateAction: "Mark as legitimate",
    fraudAction: "Confirm fraud",
    reviewLoading: "Loading the review queue…",
    reviewSaving: "Saving…",
    reviewError: "Unable to load the review queue. Please try again.",
    reviewEmpty: "There are no transactions awaiting review.",
    reviewRetry: "Retry",
    reviewActionError: "The decision could not be saved.",
    reviewConflict: "This review was already processed. The queue was refreshed.",
    reviewConfirmLegitimate: (reference) => `Confirm “${reference}” is legitimate?`,
    reviewConfirmFraud: (reference) => `Confirm “${reference}” is fraudulent?`,
    riskPageDescription: "Configure decision thresholds and review your organization’s rules.",
    riskLoading: "Loading risk configuration…",
    riskLoadError: "Unable to load the risk configuration.",
    riskForbidden: "Risk configuration is restricted to organization owners and administrators.",
    riskRetry: "Retry",
    riskPlan: "Current plan",
    proRequired: "This option is available on the Pro plan only.",
    riskSettings: "Decision settings",
    maxAmount: "Maximum amount",
    noMaxAmount: "No limit",
    reviewThreshold: "Review threshold (%)",
    rejectThreshold: "Reject threshold (%)",
    reviewCost: "Review cost",
    falseRejectLossRatio: "False-reject loss (%)",
    webhook: "Decision webhook",
    webhookConfigured: "A webhook URL is configured.",
    webhookNotConfigured: "No webhook URL is configured.",
    webhookUrl: "New webhook URL",
    webhookUrlPlaceholder: "https://example.com/webhook",
    clearWebhook: "Remove webhook",
    saveRiskSettings: "Save settings",
    riskSaving: "Saving…",
    riskSaved: "Configuration saved.",
    riskSaveError: "Unable to save the configuration.",
    riskInvalidThreshold: "Thresholds must be between 0 and 100, and the reject threshold must be higher than the review threshold.",
    riskInvalidAmount: "Maximum amount must be greater than zero.",
    riskInvalidCost: "Cost must be a positive number or zero.",
    riskInvalidRatio: "Loss must be between 0 and 100%.",
    riskInvalidWebhook: "Enter a valid HTTP or HTTPS URL no longer than 500 characters.",
    webhookCleared: "Webhook removed.",
    blocklistTitle: "Blocklist",
    blocklistDescription: "Sensitive values are masked in this view.",
    blocklistType: "Entry type",
    blocklistValue: "Value to block",
    blocklistIp: "IP address",
    blocklistCard: "Card hash",
    blocklistCountry: "Country",
    protectedValue: "Value hidden",
    addBlocklist: "Add to blocklist",
    removeBlocklist: "Remove",
    blocklistEmpty: "The blocklist is empty.",
    blocklistAdded: "Entry added to the blocklist.",
    blocklistRemoved: "Entry removed.",
    blocklistError: "Unable to update the blocklist.",
    blocklistDuplicate: "This entry is already on the blocklist.",
    blocklistFull: "The blocklist has reached its maximum capacity.",
    blocklistInvalid: "Check the value format and try again.",
    confirmRemoveBlocklist: "Remove this entry from the blocklist?",
    thresholdOptimization: "Threshold optimization",
    thresholdDescription: "The simulation uses reviewed cases only.",
    simulateThresholds: "Simulate thresholds",
    applyThresholds: "Apply recommended thresholds",
    confirmApplyThresholds: "Applying these thresholds will change your organization’s risk configuration. Continue?",
    thresholdResults: "Simulation result",
    currentCost: "Estimated current cost",
    optimalCost: "Estimated optimal cost",
    samplesUsed: "Cases analyzed",
    noThresholdImprovement: "No applicable improvement was found.",
    thresholdRecommendation: "A threshold recommendation is available.",
    thresholdApplied: "The recommended thresholds were applied.",
    thresholdSimulationError: "Unable to calculate thresholds.",
    thresholdApplyError: "Unable to apply thresholds.",
    confirmClearWebhook: "Remove the configured webhook URL?",
    blocklistLoading: "Loading the blocklist…",
    blocklistLoadError: "Unable to load the blocklist.",
    retry: "Retry",
    apiKeysDescription: "Create and manage your organization’s API keys.",
    apiKeyName: "Key name",
    apiKeyNamePlaceholder: "e.g. Store integration",
    createApiKey: "Create API key",
    apiKeyCreated: "Key created. Copy it now; it will not be shown again.",
    apiKeyCopied: "Key copied to the clipboard.",
    apiKeyCopy: "Copy key",
    apiKeyHide: "Hide key",
    apiKeyCopyError: "Unable to copy the key automatically.",
    apiKeyLoading: "Loading API keys…",
    apiKeyLoadError: "Unable to load API keys.",
    apiKeyForbidden: "API key management is restricted to organization owners and administrators.",
    apiKeyEmpty: "There are no API keys.",
    apiKeyLastUsed: "Last used",
    apiKeyNeverUsed: "Never used",
    apiKeyActive: "Active",
    apiKeyRevokedStatus: "Revoked",
    memberActive: "Active",
    memberInactive: "Disabled",
    revokeApiKey: "Revoke",
    confirmRevokeApiKey: "Revoke this API key? This takes effect immediately.",
    apiKeyCreateError: "Unable to create the API key.",
    apiKeyRevokeError: "Unable to revoke the API key.",
    apiKeyRevoked: "API key revoked.",
    teamDescription: "Manage your organization’s members and invitations.",
    teamLoading: "Loading your team…",
    teamLoadError: "Unable to load team information.",
    teamForbidden: "Team management is restricted to organization owners and administrators.",
    teamMembers: "Members",
    teamInvitations: "Invitations",
    teamEmpty: "There are no members to display.",
    invitationsEmpty: "There are no invitations to display.",
    inviteEmail: "Colleague email address",
    inviteRole: "Proposed role",
    inviteMember: "Invite colleague",
    inviteSent: "Invitation created. Email delivery depends on the email configuration.",
    inviteError: "Unable to create the invitation.",
    inviteConflict: "An account already exists with this email address.",
    invitationPending: "Pending",
    invitationAccepted: "Accepted",
    invitationExpired: "Expired",
    changeRole: "Change role",
    roleUpdated: "Role updated.",
    roleUpdateError: "Unable to change the role.",
    noTeamActions: "The API does not support removing a member or cancelling an invitation.",
    settingsDescription: "Interface preferences and your account information.",
    languagePreference: "Interface language",
    languageSessionOnly: "This choice applies to this session and is not saved by the API.",
    french: "French",
    english: "English",
    accountSettings: "Account",
  },
};

function Dashboard({
  onLogout,
  currentUserId,
  organizationName,
  userFullName,
  userEmail,
  userRole,
}) {
  const [activePage, setActivePage] = useState("Dashboard");
  const [language, setLanguage] = useState("fr");
  const [showNotifications, setShowNotifications] = useState(false);
  const [showProfile, setShowProfile] = useState(false);
  const [period, setPeriod] = useState("7");
  const [dashboardData, setDashboardData] = useState(null);
  const [dashboardLoading, setDashboardLoading] = useState(true);
  const [dashboardError, setDashboardError] = useState(false);
  const [dashboardRefresh, setDashboardRefresh] = useState(0);
  const [quotaBlockedByResponse, setQuotaBlockedByResponse] = useState(false);
  const [quotaResponseDetail, setQuotaResponseDetail] = useState(null);
  const [quotaModalDismissed, setQuotaModalDismissed] = useState(false);
  const [dashboardFeed, setDashboardFeed] = useState(null);
  const [dashboardFeedLoading, setDashboardFeedLoading] = useState(true);
  const [dashboardFeedError, setDashboardFeedError] = useState(false);
  const [transactionsData, setTransactionsData] = useState(null);
  const [transactionsLoading, setTransactionsLoading] = useState(false);
  const [transactionsError, setTransactionsError] = useState(false);
  const [transactionsOffset, setTransactionsOffset] = useState(0);
  const [transactionsRetry, setTransactionsRetry] = useState(0);
  const transactionsLimit = 10;
  const [reviewsData, setReviewsData] = useState(null);
  const [reviewsLoading, setReviewsLoading] = useState(false);
  const [reviewsError, setReviewsError] = useState(false);
  const [reviewsOffset, setReviewsOffset] = useState(0);
  const [reviewsRetry, setReviewsRetry] = useState(0);
  const [reviewActionId, setReviewActionId] = useState(null);
  const [reviewActionError, setReviewActionError] = useState("");
  const reviewsLimit = 10;
  const [riskConfig, setRiskConfig] = useState(null);
  const [riskDraft, setRiskDraft] = useState(null);
  const [riskWebhookConfigured, setRiskWebhookConfigured] = useState(false);
  const [riskWebhookDraft, setRiskWebhookDraft] = useState("");
  const [blocklist, setBlocklist] = useState([]);
  const [riskLoading, setRiskLoading] = useState(false);
  const [riskLoadError, setRiskLoadError] = useState("");
  const [riskRetry, setRiskRetry] = useState(0);
  const [riskSaving, setRiskSaving] = useState(false);
  const [riskMessage, setRiskMessage] = useState(null);
  const [blocklistType, setBlocklistType] = useState("IP");
  const [blocklistValue, setBlocklistValue] = useState("");
  const [blocklistMessage, setBlocklistMessage] = useState(null);
  const [blocklistSaving, setBlocklistSaving] = useState(false);
  const [blocklistBusyId, setBlocklistBusyId] = useState(null);
  const [thresholdBusy, setThresholdBusy] = useState(false);
  const [thresholdResult, setThresholdResult] = useState(null);
  const [thresholdError, setThresholdError] = useState("");
  const [blocklistPageLoading, setBlocklistPageLoading] = useState(false);
  const [blocklistPageError, setBlocklistPageError] = useState(false);
  const [blocklistPageRetry, setBlocklistPageRetry] = useState(0);
  const [apiKeys, setApiKeys] = useState([]);
  const [apiKeysLoading, setApiKeysLoading] = useState(false);
  const [apiKeysError, setApiKeysError] = useState("");
  const [apiKeysRetry, setApiKeysRetry] = useState(0);
  const [apiKeyName, setApiKeyName] = useState("");
  const [apiKeySaving, setApiKeySaving] = useState(false);
  const [apiKeyBusyId, setApiKeyBusyId] = useState(null);
  const [apiKeyMessage, setApiKeyMessage] = useState(null);
  const [revealedApiKey, setRevealedApiKey] = useState("");
  const [teamMembers, setTeamMembers] = useState([]);
  const [teamInvitations, setTeamInvitations] = useState([]);
  const [teamLoading, setTeamLoading] = useState(false);
  const [teamError, setTeamError] = useState("");
  const [teamRetry, setTeamRetry] = useState(0);
  const [inviteEmail, setInviteEmail] = useState("");
  const [inviteRole, setInviteRole] = useState("MEMBER");
  const [inviteSaving, setInviteSaving] = useState(false);
  const [teamBusyId, setTeamBusyId] = useState(null);
  const [teamMessage, setTeamMessage] = useState(null);
  const canManageOrganization = userRole === "OWNER" || userRole === "ADMIN";
  const [currentTime, setCurrentTime] = useState(0);

  useEffect(() => {
    const updateCurrentTime = () => setCurrentTime(Date.now());
    const initialUpdate = window.setTimeout(updateCurrentTime, 0);
    const interval = window.setInterval(updateCurrentTime, 60_000);
    return () => {
      window.clearTimeout(initialUpdate);
      window.clearInterval(interval);
    };
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    Promise.resolve()
      .then(() => {
        if (controller.signal.aborted) return null;
        setDashboardLoading(true);
        setDashboardError(false);
        return api.get("/dashboard", {
          params: { days: Number(period) },
          signal: controller.signal,
        });
      })
      .then((response) => {
        if (response && !controller.signal.aborted) setDashboardData(response.data);
      })
      .catch((error) => {
        if (controller.signal.aborted) return;
        if (error.response?.status === 401) {
          onLogout();
          return;
        }
        setDashboardError(true);
      })
      .finally(() => {
        if (!controller.signal.aborted) setDashboardLoading(false);
      });

    return () => controller.abort();
  }, [period, dashboardRefresh, onLogout]);

  useEffect(() => {
    const handleQuotaExceeded = (event) => {
      setQuotaBlockedByResponse(true);
      setQuotaResponseDetail(event.detail);
      setQuotaModalDismissed(false);
      setDashboardRefresh((value) => value + 1);
    };
    const refreshOnFocus = () => {
      setQuotaModalDismissed(false);
      setDashboardRefresh((value) => value + 1);
    };

    window.addEventListener("fraudguard:quota-exceeded", handleQuotaExceeded);
    window.addEventListener("focus", refreshOnFocus);
    return () => {
      window.removeEventListener("fraudguard:quota-exceeded", handleQuotaExceeded);
      window.removeEventListener("focus", refreshOnFocus);
    };
  }, []);

  useEffect(() => {
    if (activePage !== "Dashboard") return undefined;

    const controller = new AbortController();
    Promise.resolve()
      .then(() => {
        if (controller.signal.aborted) return null;
        setDashboardFeedLoading(true);
        setDashboardFeedError(false);
        return Promise.all([
          api.get("/reviews", {
            params: { status: "PENDING", limit: 100, offset: 0 },
            signal: controller.signal,
          }),
          api.get("/reviews", {
            params: { status: "DONE", limit: 100, offset: 0 },
            signal: controller.signal,
          }),
          api.get("/transactions", {
            params: { limit: 100, offset: 0 },
            signal: controller.signal,
          }),
        ]);
      })
      .then((responses) => {
        if (!responses || controller.signal.aborted) return;
        const [pendingReviewsResponse, completedReviewsResponse, transactionsResponse] = responses;
        const transactions = transactionsResponse.data.items || [];
        setDashboardFeed({
          pendingReviews: pendingReviewsResponse.data.items || [],
          pendingReviewTotal: pendingReviewsResponse.data.total || 0,
          confirmedFraudReviews: (completedReviewsResponse.data.items || [])
            .filter((review) => review.verdict === "FRAUD"),
          rejectedTransactions: transactions
            .filter((transaction) => transaction.decision === "REJECTED"),
          recentTransactions: transactions.slice(0, 5),
        });
      })
      .catch((error) => {
        if (controller.signal.aborted) return;
        if (error.response?.status === 401) {
          onLogout();
          return;
        }
        setDashboardFeedError(true);
      })
      .finally(() => {
        if (!controller.signal.aborted) setDashboardFeedLoading(false);
      });

    return () => controller.abort();
  }, [activePage, onLogout]);

  useEffect(() => {
    if (activePage !== "Transactions") return undefined;

    const controller = new AbortController();
    Promise.resolve()
      .then(() => {
        if (controller.signal.aborted) return null;
        setTransactionsLoading(true);
        setTransactionsError(false);
        return api.get("/transactions", {
          params: { limit: transactionsLimit, offset: transactionsOffset },
          signal: controller.signal,
        });
      })
      .then((response) => {
        if (response && !controller.signal.aborted) setTransactionsData(response.data);
      })
      .catch((error) => {
        if (controller.signal.aborted) return;
        if (error.response?.status === 401) {
          onLogout();
          return;
        }
        setTransactionsError(true);
      })
      .finally(() => {
        if (!controller.signal.aborted) setTransactionsLoading(false);
      });

    return () => controller.abort();
  }, [activePage, onLogout, transactionsLimit, transactionsOffset, transactionsRetry]);

  useEffect(() => {
    if (activePage !== "Reviews") return undefined;

    const controller = new AbortController();
    Promise.resolve()
      .then(() => {
        if (controller.signal.aborted) return null;
        setReviewsLoading(true);
        setReviewsError(false);
        return api.get("/reviews", {
          params: { status: "PENDING", limit: reviewsLimit, offset: reviewsOffset },
          signal: controller.signal,
        });
      })
      .then((response) => {
        if (response && !controller.signal.aborted) setReviewsData(response.data);
      })
      .catch((error) => {
        if (controller.signal.aborted) return;
        if (error.response?.status === 401) {
          onLogout();
          return;
        }
        setReviewsError(true);
      })
      .finally(() => {
        if (!controller.signal.aborted) setReviewsLoading(false);
      });

    return () => controller.abort();
  }, [activePage, onLogout, reviewsLimit, reviewsOffset, reviewsRetry]);

  useEffect(() => {
    if (activePage !== "Risk") return undefined;

    const controller = new AbortController();
    Promise.resolve()
      .then(() => {
        if (controller.signal.aborted) return null;
        setRiskLoading(true);
        setRiskLoadError("");
        setRiskMessage(null);
        return Promise.all([
          api.get("/risk-config", { signal: controller.signal }),
          api.get("/risk-config/blocklist", { signal: controller.signal }),
        ]);
      })
      .then(([configResponse, blocklistResponse]) => {
        if (!configResponse || controller.signal.aborted) return;
        const config = configResponse.data;
        const safeConfig = {
          max_amount: config.max_amount,
          review_threshold: config.review_threshold,
          reject_threshold: config.reject_threshold,
          review_cost: config.review_cost,
          false_reject_loss_ratio: config.false_reject_loss_ratio,
        };
        setRiskConfig(safeConfig);
        setRiskDraft({
          maxAmount: config.max_amount == null ? "" : String(config.max_amount),
          reviewThreshold: String(config.review_threshold * 100),
          rejectThreshold: String(config.reject_threshold * 100),
          reviewCost: String(config.review_cost),
          falseRejectLossRatio: String(config.false_reject_loss_ratio * 100),
        });
        setRiskWebhookConfigured(Boolean(config.webhook_url));
        setRiskWebhookDraft("");
        setBlocklist(blocklistResponse.data);
      })
      .catch((error) => {
        if (controller.signal.aborted) return;
        if (error.response?.status === 401) {
          onLogout();
          return;
        }
        setRiskLoadError(error.response?.status === 403 ? "forbidden" : "error");
      })
      .finally(() => {
        if (!controller.signal.aborted) setRiskLoading(false);
      });

    return () => controller.abort();
  }, [activePage, onLogout, riskRetry]);

  useEffect(() => {
    if (activePage !== "Blocklist") return undefined;
    if (!canManageOrganization) {
      Promise.resolve().then(() => {
        setBlocklistPageError(true);
        setBlocklistPageLoading(false);
      });
      return undefined;
    }

    const controller = new AbortController();
    Promise.resolve()
      .then(() => {
        if (controller.signal.aborted) return null;
        setBlocklistPageLoading(true);
        setBlocklistPageError(false);
        return api.get("/risk-config/blocklist", { signal: controller.signal });
      })
      .then(({ data }) => setBlocklist(data))
      .catch((error) => {
        if (controller.signal.aborted) return;
        if (error.response?.status === 401) {
          onLogout();
          return;
        }
        setBlocklistPageError(true);
      })
      .finally(() => {
        if (!controller.signal.aborted) setBlocklistPageLoading(false);
      });

    return () => controller.abort();
  }, [activePage, blocklistPageRetry, canManageOrganization, onLogout]);

  useEffect(() => {
    if (activePage !== "API") {
      return undefined;
    }
    if (!canManageOrganization) {
      Promise.resolve().then(() => {
        setApiKeysError("forbidden");
        setApiKeysLoading(false);
      });
      return undefined;
    }

    const controller = new AbortController();
    Promise.resolve()
      .then(() => {
        if (controller.signal.aborted) return null;
        setApiKeysLoading(true);
        setApiKeysError("");
        return api.get("/api-keys", { signal: controller.signal });
      })
      .then(({ data }) => setApiKeys(data))
      .catch((error) => {
        if (controller.signal.aborted) return;
        if (error.response?.status === 401) {
          onLogout();
          return;
        }
        setApiKeysError(error.response?.status === 403 ? "forbidden" : "error");
      })
      .finally(() => {
        if (!controller.signal.aborted) setApiKeysLoading(false);
      });

    return () => controller.abort();
  }, [activePage, apiKeysRetry, canManageOrganization, onLogout]);

  useEffect(() => {
    if (activePage !== "Team") return undefined;
    if (!canManageOrganization) {
      Promise.resolve().then(() => {
        setTeamError("forbidden");
        setTeamLoading(false);
      });
      return undefined;
    }

    const controller = new AbortController();
    Promise.resolve()
      .then(() => {
        if (controller.signal.aborted) return null;
        setTeamLoading(true);
        setTeamError("");
        return Promise.all([
          api.get("/users", { signal: controller.signal }),
          api.get("/users/invitations", { signal: controller.signal }),
        ]);
      })
      .then(([membersResponse, invitationsResponse]) => {
        if (!membersResponse || controller.signal.aborted) return;
        setTeamMembers(membersResponse.data);
        setTeamInvitations(invitationsResponse.data);
      })
      .catch((error) => {
        if (controller.signal.aborted) return;
        if (error.response?.status === 401) {
          onLogout();
          return;
        }
        setTeamError(error.response?.status === 403 ? "forbidden" : "error");
      })
      .finally(() => {
        if (!controller.signal.aborted) setTeamLoading(false);
      });

    return () => controller.abort();
  }, [activePage, canManageOrganization, onLogout, teamRetry]);

  useEffect(() => {
    const closeMenusOnOutsideClick = (event) => {
      if (!event.target.closest?.(".header-dropdown-container")) {
        setShowNotifications(false);
        setShowProfile(false);
      }
    };

    document.addEventListener("mousedown", closeMenusOnOutsideClick);
    return () => {
      document.removeEventListener("mousedown", closeMenusOnOutsideClick);
    };
  }, []);

  const t = translations[language];
  const riskPlan = dashboardData?.quota?.plan;
  const isProPlan = riskPlan === "PRO";
  const quota = dashboardData?.quota;
  const quotaReached = Boolean(
    quota && Number(quota.used_today) >= Number(quota.daily_limit),
  );
  const showQuotaModal = (quotaReached || quotaBlockedByResponse) && !quotaModalDismissed;

  useEffect(() => {
    if (quota) {
      const reached = Number(quota.used_today) >= Number(quota.daily_limit);
      setQuotaBlockedByResponse(reached);
      if (!reached) setQuotaResponseDetail(null);
      setQuotaModalDismissed(false);
    }
  }, [quota?.plan, quota?.daily_limit, quota?.used_today]);
  const quotaModalPlan = quota?.plan || quotaResponseDetail?.plan;
  const quotaModalLimit = quota?.daily_limit ?? quotaResponseDetail?.daily_limit;
  const quotaModalUsed = quota?.used_today ?? quotaResponseDetail?.used_today;
  const upgradeRequestUrl = `https://mail.google.com/mail/?view=cm&to=izaza7655%40gmail.com&su=${encodeURIComponent(t.upgradeEmailSubject)}&body=${encodeURIComponent(t.upgradeEmailBody)}`;

  // Nom de l'entreprise
  const companyName = organizationName || t.organizationFallback;
  const pageDescriptions = {
    Dashboard: t.welcomeDescription,
    Transactions: t.transactionsDescription,
    Reviews: t.reviewDescription,
    Risk: t.riskPageDescription,
    Blocklist: t.blocklistDescription,
    API: t.apiKeysDescription,
    Team: t.teamDescription,
    Settings: t.settingsDescription,
    Profile: t.profileDescription,
  };
  const roleLabels = {
    OWNER: t.ownerRole,
    ADMIN: t.adminRole,
    MEMBER: t.memberRole,
    SUPER_ADMIN: t.superAdminRole,
  };

  const numberFormat = new Intl.NumberFormat(language, { maximumFractionDigits: 2 });
  const formatCount = (value) => Number.isFinite(value) ? numberFormat.format(value) : "—";
  const formatRate = (value) => Number.isFinite(value)
    ? `${numberFormat.format(value * 100)}%`
    : "—";
  const formatDate = (value) => {
    const date = new Date(value);
    return Number.isNaN(date.getTime())
      ? "—"
      : new Intl.DateTimeFormat(language, { dateStyle: "medium", timeStyle: "short" }).format(date);
  };
  const formatDay = (value) => new Intl.DateTimeFormat(language, {
    day: "2-digit",
    month: "short",
    timeZone: "UTC",
  }).format(new Date(`${value}T00:00:00Z`));
  const formatScore = (value) => Number.isFinite(value) ? formatRate(value) : "—";
  const dashboardPendingReviews = dashboardFeed?.pendingReviews.slice(0, 3) || [];
  const dashboardConfirmedFraudReviews = dashboardFeed?.confirmedFraudReviews.slice(0, 3) || [];
  const dashboardRejectedTransactions = dashboardFeed?.rejectedTransactions.slice(0, 3) || [];
  const dashboardRecentTransactions = dashboardFeed?.recentTransactions || [];
  const dailyTransactions = dashboardData?.daily_transactions || [];
  const chartMaximum = Math.max(1, ...dailyTransactions.map((entry) => entry.transaction_count));
  const chartPoints = dailyTransactions.map((entry, index) => ({
    ...entry,
    x: dailyTransactions.length > 1 ? 20 + (index * 960) / (dailyTransactions.length - 1) : 500,
    y: 185 - (entry.transaction_count / chartMaximum) * 160,
  }));
  const chartDateLabels = [...new Set([
    0,
    Math.floor((chartPoints.length - 1) / 2),
    chartPoints.length - 1,
  ])].filter((index) => index >= 0).map((index) => chartPoints[index]);

  const handleReviewDecision = async (review, verdict) => {
    if (reviewActionId) return;

    const confirmation = verdict === "LEGITIMATE"
      ? t.reviewConfirmLegitimate(review.external_id)
      : t.reviewConfirmFraud(review.external_id);
    if (!window.confirm(confirmation)) return;

    setReviewActionId(review.review_id);
    setReviewActionError("");
    try {
      await api.post(`/reviews/${review.review_id}/decision`, { verdict });
      if (reviewsData?.items?.length === 1 && reviewsOffset > 0) {
        setReviewsOffset((value) => Math.max(0, value - reviewsLimit));
      }
      setReviewsRetry((value) => value + 1);
    } catch (error) {
      if (error.response?.status === 401) {
        onLogout();
        return;
      }
      setReviewActionError(error.response?.status === 409 ? t.reviewConflict : t.reviewActionError);
      setReviewsRetry((value) => value + 1);
    } finally {
      setReviewActionId(null);
    }
  };

  const handleSaveRiskSettings = async (event) => {
    event.preventDefault();
    if (!riskDraft || riskSaving) return;

    const reviewPercent = Number(riskDraft.reviewThreshold);
    const rejectPercent = Number(riskDraft.rejectThreshold);
    const reviewCost = Number(riskDraft.reviewCost);
    const lossPercent = Number(riskDraft.falseRejectLossRatio);
    const maxAmount = riskDraft.maxAmount === "" ? null : Number(riskDraft.maxAmount);

    if (isProPlan && (!Number.isFinite(reviewPercent) || !Number.isFinite(rejectPercent)
      || reviewPercent <= 0 || rejectPercent <= 0 || reviewPercent > 100
      || rejectPercent > 100 || rejectPercent <= reviewPercent)) {
      setRiskMessage({ type: "error", text: t.riskInvalidThreshold });
      return;
    }
    if (isProPlan && riskDraft.maxAmount !== ""
      && (!Number.isFinite(maxAmount) || maxAmount <= 0 || maxAmount > 9999999999.99)) {
      setRiskMessage({ type: "error", text: t.riskInvalidAmount });
      return;
    }
    if (!Number.isFinite(reviewCost) || reviewCost < 0 || reviewCost > 99999999.99) {
      setRiskMessage({ type: "error", text: t.riskInvalidCost });
      return;
    }
    if (!Number.isFinite(lossPercent) || lossPercent < 0 || lossPercent > 100) {
      setRiskMessage({ type: "error", text: t.riskInvalidRatio });
      return;
    }

    const webhookUrl = riskWebhookDraft.trim();
    if (isProPlan && webhookUrl) {
      try {
        const parsedUrl = new URL(webhookUrl);
        if (!["http:", "https:"].includes(parsedUrl.protocol) || webhookUrl.length > 500) {
          throw new Error("invalid URL");
        }
      } catch {
        setRiskMessage({ type: "error", text: t.riskInvalidWebhook });
        return;
      }
    }

    const payload = {
      review_cost: reviewCost,
      false_reject_loss_ratio: lossPercent / 100,
    };
    if (isProPlan) {
      payload.max_amount = maxAmount;
      payload.review_threshold = reviewPercent / 100;
      payload.reject_threshold = rejectPercent / 100;
      if (webhookUrl) payload.webhook_url = webhookUrl;
    }

    setRiskSaving(true);
    setRiskMessage(null);
    try {
      const { data } = await api.patch("/risk-config", payload);
      setRiskConfig({
        max_amount: data.max_amount,
        review_threshold: data.review_threshold,
        reject_threshold: data.reject_threshold,
        review_cost: data.review_cost,
        false_reject_loss_ratio: data.false_reject_loss_ratio,
      });
      setRiskDraft({
        maxAmount: data.max_amount == null ? "" : String(data.max_amount),
        reviewThreshold: String(data.review_threshold * 100),
        rejectThreshold: String(data.reject_threshold * 100),
        reviewCost: String(data.review_cost),
        falseRejectLossRatio: String(data.false_reject_loss_ratio * 100),
      });
      setRiskWebhookConfigured(Boolean(data.webhook_url));
      setRiskWebhookDraft("");
      setRiskMessage({ type: "success", text: t.riskSaved });
    } catch (error) {
      if (error.response?.status === 401) {
        onLogout();
        return;
      }
      setRiskMessage({
        type: "error",
        text: error.response?.status === 403 ? t.proRequired : t.riskSaveError,
      });
    } finally {
      setRiskSaving(false);
    }
  };

  const handleClearWebhook = async () => {
    if (!riskWebhookConfigured || riskSaving || !window.confirm(t.confirmClearWebhook)) return;
    setRiskSaving(true);
    setRiskMessage(null);
    try {
      await api.patch("/risk-config", { webhook_url: null });
      setRiskWebhookConfigured(false);
      setRiskWebhookDraft("");
      setRiskMessage({ type: "success", text: t.webhookCleared });
    } catch (error) {
      if (error.response?.status === 401) {
        onLogout();
        return;
      }
      setRiskMessage({ type: "error", text: t.riskSaveError });
    } finally {
      setRiskSaving(false);
    }
  };

  const handleAddBlocklistEntry = async (event) => {
    event.preventDefault();
    const value = blocklistValue.trim();
    if (!value || value.length > 255) {
      setBlocklistMessage({ type: "error", text: t.blocklistInvalid });
      return;
    }
    if (blocklistType === "COUNTRY" && !/^[a-zA-Z]{2}$/.test(value)) {
      setBlocklistMessage({ type: "error", text: t.blocklistInvalid });
      return;
    }
    if (blocklistType === "CARD" && /^\d{12,19}$/.test(value)) {
      setBlocklistMessage({ type: "error", text: t.blocklistInvalid });
      return;
    }
    if (blocklistType === "CARD" && (value.length < 8 || value.length > 64)) {
      setBlocklistMessage({ type: "error", text: t.blocklistInvalid });
      return;
    }
    if (blocklist.length >= 10000) {
      setBlocklistMessage({ type: "error", text: t.blocklistFull });
      return;
    }
    if (!isProPlan) {
      setBlocklistMessage({ type: "error", text: t.proRequired });
      return;
    }

    setBlocklistSaving(true);
    setBlocklistMessage(null);
    try {
      const { data } = await api.post("/risk-config/blocklist", {
        entry_type: blocklistType,
        value,
      });
      setBlocklist((entries) => [data, ...entries]);
      setBlocklistValue("");
      setBlocklistMessage({ type: "success", text: t.blocklistAdded });
    } catch (error) {
      if (error.response?.status === 401) {
        onLogout();
        return;
      }
      setBlocklistMessage({
        type: "error",
        text: error.response?.status === 409
          ? blocklist.length >= 10000 ? t.blocklistFull : t.blocklistDuplicate
          : error.response?.status === 403 ? t.proRequired : t.blocklistError,
      });
    } finally {
      setBlocklistSaving(false);
    }
  };

  const handleRemoveBlocklistEntry = async (entry) => {
    if (!window.confirm(t.confirmRemoveBlocklist)) return;
    setBlocklistBusyId(entry.id);
    setBlocklistMessage(null);
    try {
      await api.delete(`/risk-config/blocklist/${entry.id}`);
      setBlocklist((entries) => entries.filter((item) => item.id !== entry.id));
      setBlocklistMessage({ type: "success", text: t.blocklistRemoved });
    } catch (error) {
      if (error.response?.status === 401) {
        onLogout();
        return;
      }
      setBlocklistMessage({ type: "error", text: t.blocklistError });
    } finally {
      setBlocklistBusyId(null);
    }
  };

  const handleCreateApiKey = async (event) => {
    event.preventDefault();
    const name = apiKeyName.trim();
    if (!name || name.length > 100 || apiKeySaving) return;

    setApiKeySaving(true);
    setApiKeyMessage(null);
    setRevealedApiKey("");
    try {
      const { data } = await api.post("/api-keys", { name });
      setApiKeyName("");
      setApiKeyMessage({ type: "success", text: t.apiKeyCreated });
      const { api_key: oneTimeKey, ...metadata } = data;
      setRevealedApiKey(oneTimeKey);
      setApiKeys((keys) => [metadata, ...keys]);
    } catch (error) {
      if (error.response?.status === 401) {
        onLogout();
        return;
      }
      setApiKeyMessage({ type: "error", text: t.apiKeyCreateError });
    } finally {
      setApiKeySaving(false);
    }
  };

  const handleRevokeApiKey = async (key) => {
    if (!key.is_active || apiKeyBusyId || !window.confirm(t.confirmRevokeApiKey)) return;
    setApiKeyBusyId(key.id);
    setApiKeyMessage(null);
    try {
      const { data } = await api.delete(`/api-keys/${key.id}`);
      setApiKeys((keys) => keys.map((item) => item.id === data.id ? data : item));
      setApiKeyMessage({ type: "success", text: t.apiKeyRevoked });
    } catch (error) {
      if (error.response?.status === 401) {
        onLogout();
        return;
      }
      setApiKeyMessage({ type: "error", text: t.apiKeyRevokeError });
    } finally {
      setApiKeyBusyId(null);
    }
  };

  const handleCopyApiKey = async () => {
    if (!revealedApiKey) return;
    try {
      await navigator.clipboard.writeText(revealedApiKey);
      setApiKeyMessage({ type: "success", text: t.apiKeyCopied });
    } catch {
      setApiKeyMessage({ type: "error", text: t.apiKeyCopyError });
    }
  };

  const handleInviteMember = async (event) => {
    event.preventDefault();
    const email = inviteEmail.trim();
    if (!email || inviteSaving) return;

    setInviteSaving(true);
    setTeamMessage(null);
    try {
      const { data } = await api.post("/users/invitations", { email, role: inviteRole });
      setTeamInvitations((invitations) => [data, ...invitations.filter((item) => item.id !== data.id)]);
      setInviteEmail("");
      setTeamMessage({ type: "success", text: t.inviteSent });
    } catch (error) {
      if (error.response?.status === 401) {
        onLogout();
        return;
      }
      setTeamMessage({
        type: "error",
        text: error.response?.status === 409 ? t.inviteConflict : t.inviteError,
      });
    } finally {
      setInviteSaving(false);
    }
  };

  const handleChangeMemberRole = async (member, role) => {
    if (!role || role === member.role || teamBusyId) return;
    setTeamBusyId(member.id);
    setTeamMessage(null);
    try {
      const { data } = await api.patch(`/users/${member.id}/role`, { role });
      setTeamMembers((members) => members.map((item) => item.id === data.id ? data : item));
      setTeamMessage({ type: "success", text: t.roleUpdated });
    } catch (error) {
      if (error.response?.status === 401) {
        onLogout();
        return;
      }
      setTeamMessage({ type: "error", text: t.roleUpdateError });
      setTeamRetry((value) => value + 1);
    } finally {
      setTeamBusyId(null);
    }
  };

  const handleSimulateThresholds = async () => {
    if (!isProPlan || thresholdBusy) return;
    setThresholdBusy(true);
    setThresholdError("");
    setThresholdResult(null);
    try {
      const { data } = await api.post("/risk-config/recompute-thresholds", { apply: false });
      setThresholdResult(data);
    } catch (error) {
      if (error.response?.status === 401) {
        onLogout();
        return;
      }
      setThresholdError(error.response?.status === 403 ? t.proRequired : t.thresholdSimulationError);
    } finally {
      setThresholdBusy(false);
    }
  };

  const handleApplyThresholds = async () => {
    if (!isProPlan || thresholdBusy || !thresholdResult || !window.confirm(t.confirmApplyThresholds)) return;
    setThresholdBusy(true);
    setThresholdError("");
    try {
      const { data } = await api.post("/risk-config/recompute-thresholds", { apply: true });
      setThresholdResult(data);
      if (data.applied) {
        setRiskConfig((current) => ({
          ...current,
          review_threshold: data.review_threshold,
          reject_threshold: data.reject_threshold,
        }));
        setRiskDraft((current) => ({
          ...current,
          reviewThreshold: String(data.review_threshold * 100),
          rejectThreshold: String(data.reject_threshold * 100),
        }));
        setRiskMessage({ type: "success", text: t.thresholdApplied });
      }
    } catch (error) {
      if (error.response?.status === 401) {
        onLogout();
        return;
      }
      setThresholdError(error.response?.status === 403 ? t.proRequired : t.thresholdApplyError);
    } finally {
      setThresholdBusy(false);
    }
  };

  // Initiales basées sur l'adresse e-mail
  const initials = userEmail
    ? userEmail.trim().substring(0, 2).toUpperCase()
    : "U";

  const navigationItems = [
    { key: "Dashboard", icon: "⌂" },
    { key: "Transactions", icon: "⇄" },
    { key: "Reviews", icon: "▤" },
    { key: "Risk", icon: "⚙" },
    { key: "Blocklist", icon: "⊘" },
    { key: "API", icon: "⌘" },
    { key: "Team", icon: "♧" },
    { key: "Settings", icon: "⚙" },
  ];

  const statistics = [
    { key: "transactions", icon: "⇄", style: "purple" },
    { key: "rejected", icon: "⚠", style: "pink" },
    { key: "rate", icon: "%", style: "beige" },
    { key: "reviews", icon: "◷", style: "purple" },
  ];

  const closeMenus = () => {
    setShowNotifications(false);
    setShowProfile(false);
  };

  const handleNavigation = (page) => {
    if (page !== "API") setRevealedApiKey("");
    setActivePage(page);
    closeMenus();
  };

  const blocklistPanel = (
    <section className="risk-panel">
      {activePage === "Blocklist" && blocklistPageLoading ? (
        <p className="risk-page-message" role="status">{t.blocklistLoading}</p>
      ) : activePage === "Blocklist" && blocklistPageError ? (
        <div className="risk-page-message" role="alert">
          <p>{!canManageOrganization ? t.riskForbidden : t.blocklistLoadError}</p>
          {canManageOrganization && (
            <button type="button" onClick={() => setBlocklistPageRetry((value) => value + 1)}>
              {t.retry}
            </button>
          )}
        </div>
      ) : (
        <>
          {blocklistMessage && (
            <p className={`risk-feedback ${blocklistMessage.type}`} role={blocklistMessage.type === "error" ? "alert" : "status"}>
              {blocklistMessage.text}
            </p>
          )}
          <form className="blocklist-add-form" onSubmit={handleAddBlocklistEntry}>
            <label>
              <span>{t.blocklistType}</span>
              <select value={blocklistType} disabled={!isProPlan || blocklistSaving} onChange={(event) => setBlocklistType(event.target.value)}>
                <option value="IP">{t.blocklistIp}</option>
                <option value="CARD">{t.blocklistCard}</option>
                <option value="COUNTRY">{t.blocklistCountry}</option>
              </select>
            </label>
            <label>
              <span>{t.blocklistValue}</span>
              <input
                type="text"
                maxLength="255"
                required
                value={blocklistValue}
                disabled={!isProPlan || blocklistSaving}
                onChange={(event) => setBlocklistValue(event.target.value)}
              />
            </label>
            <button className="risk-primary-button" type="submit" disabled={!isProPlan || blocklistSaving}>
              {blocklistSaving ? t.riskSaving : t.addBlocklist}
            </button>
          </form>
          {!isProPlan && <p className="risk-plan-note">{t.proRequired}</p>}
          {blocklist.length === 0 ? (
            <p className="risk-page-message">{t.blocklistEmpty}</p>
          ) : (
            <ul className="blocklist-items">
              {blocklist.map((entry) => (
                <li key={entry.id}>
                  <div>
                    <strong>{entry.entry_type === "IP" ? t.blocklistIp : entry.entry_type === "CARD" ? t.blocklistCard : t.blocklistCountry}</strong>
                    <span>{entry.entry_type === "COUNTRY" ? entry.value : t.protectedValue}</span>
                    <small>{formatDate(entry.created_at)}</small>
                  </div>
                  <button
                    type="button"
                    className="risk-secondary-button"
                    disabled={blocklistBusyId === entry.id}
                    onClick={() => handleRemoveBlocklistEntry(entry)}
                  >
                    {blocklistBusyId === entry.id ? t.riskSaving : t.removeBlocklist}
                  </button>
                </li>
              ))}
            </ul>
          )}
        </>
      )}
    </section>
  );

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

          <a
            className="sidebar-help"
            href="https://mail.google.com/mail/?view=cm&to=izaza7655@gmail.com"
            target="_blank"
            rel="noopener noreferrer"
          >
            <span className="help-icon">?</span>
            <div>
              <strong>{t.help}</strong>
              <small>{t.helpDescription}</small>
            </div>
          </a>

          <button className="sidebar-logout" onClick={onLogout}>
            <span>↪</span>
            {t.logout}
          </button>
        </div>
      </aside>

      <main className="dashboard-main">
        <header className="dashboard-header">
          <div className="welcome-text">
            {activePage === "Dashboard" && (
              <span className="welcome-label">{t.workspace}</span>
            )}

            <h1>
              {activePage === "Dashboard"
                ? [t.welcome, companyName].join(" ")
                : t.nav[activePage]}
            </h1>

            <p>{pageDescriptions[activePage]}</p>
          </div>

          <div className="dashboard-header-actions">
            {activePage === "Dashboard" && quota && (
              <div className={`plan-header-badge ${quota.plan === "PRO" ? "pro" : "free"}`}>
                <strong>{t.planBadge(quota.plan)}</strong>
                <span>{t.quotaPerDay(formatCount(quota.daily_limit))}</span>
              </div>
            )}
            <div className="language-switcher" role="group" aria-label={t.languagePreference}>
              <button
                type="button"
                className={language === "fr" ? "language-option active" : "language-option"}
                onClick={() => setLanguage("fr")}
                aria-label={t.french}
                aria-pressed={language === "fr"}
              >
                FR
              </button>
              <button
                type="button"
                className={language === "en" ? "language-option active" : "language-option"}
                onClick={() => setLanguage("en")}
                aria-label={t.english}
                aria-pressed={language === "en"}
              >
                EN
              </button>
            </div>

            <div className="header-dropdown-container">
              <button
                className="notification-button"
                onClick={() => {
                  setShowNotifications(!showNotifications);
                  setShowProfile(false);
                }}
                aria-label={t.notifications}
                aria-expanded={showNotifications}
              >
                ♧
              </button>

              {showNotifications && (
                <div className="header-dropdown notification-dropdown">
                  <h3>{t.notifications}</h3>
                  <div className="dropdown-item">
                    <strong>{t.notificationTitle}</strong>
                    <p>{t.notificationDescription}</p>
                  </div>
                </div>
              )}
            </div>

            <div className="header-dropdown-container">
              <button
                className="dashboard-user"
                onClick={() => {
                  setShowProfile(!showProfile);
                  setShowNotifications(false);
                }}
                aria-expanded={showProfile}
              >
                <span className="dashboard-user-avatar">
                  {initials}
                </span>

                <span className="user-info">
                  <strong>{companyName}</strong>
                </span>

                <span className="profile-arrow">⌄</span>
              </button>

              {showProfile && (
                <div className="header-dropdown profile-dropdown">
                  <strong>{t.account}</strong>
                  <p>{companyName}</p>
                  <button
                    className="profile-link"
                    onClick={() => handleNavigation("Profile")}
                  >
                    {t.profile}
                  </button>
                  <button onClick={onLogout}>{t.logout}</button>
                </div>
              )}
            </div>
          </div>
        </header>

        {activePage === "Dashboard" ? (
          <>
            <section className="stats-grid">
              {statistics.map((stat) => (
                <article className="stat-card" key={stat.key}>
                  <div className="stat-card-top">
                    <span>{t.stats[stat.key]}</span>
                    <span className={`stat-icon ${stat.style}`}>
                      {stat.icon}
                    </span>
                  </div>

                  <strong className="stat-value">
                    {dashboardLoading || dashboardError ? "—" : stat.key === "transactions"
                      ? formatCount(dashboardData?.total_transactions)
                      : stat.key === "rejected"
                        ? formatCount(dashboardData?.rejected_count)
                        : stat.key === "rate"
                          ? formatRate(dashboardData?.rejection_rate)
                          : formatCount(dashboardData?.pending_reviews)}
                  </strong>
                  <p>
                    {dashboardLoading
                      ? t.waiting
                      : dashboardError
                        ? "—"
                        : stat.key === "reviews"
                          ? t.snapshotLabel
                          : t.periodLabel(dashboardData?.period_days)}
                  </p>
                </article>
              ))}
            </section>

            {dashboardError && (
              <p className="dashboard-load-error" role="alert">{t.loadError}</p>
            )}

            <article className="dashboard-card quota-card" aria-labelledby="quota-title">
              <div className="card-heading">
                <div>
                  <h2 id="quota-title">{t.quotaTitle}</h2>
                  <p>{t.riskPlan}: {quota?.plan || "—"}</p>
                </div>
                {quota && <strong className="quota-limit">{t.quotaPerDay(formatCount(quota.daily_limit))}</strong>}
              </div>
              {dashboardLoading ? (
                <p>{t.waiting}</p>
              ) : dashboardError || !quota ? (
                <p>{t.loadError}</p>
              ) : (
                <>
                  <div className="quota-summary">
                    <strong>{t.quotaUsage(formatCount(quota.used_today), formatCount(quota.daily_limit))}</strong>
                    <span>{t.quotaRemaining(formatCount(quota.remaining))}</span>
                  </div>
                  <div
                    className="quota-progress"
                    role="progressbar"
                    aria-label={t.quotaTitle}
                    aria-valuemin="0"
                    aria-valuemax="100"
                    aria-valuenow={quota.usage_percentage}
                  >
                    <span style={{ width: `${Math.min(100, quota.usage_percentage)}%` }} />
                  </div>
                  <p className="quota-caption">
                    {quota.remaining === 0 ? t.quotaReached : t.quotaProgress(quota.usage_percentage)}
                  </p>
                </>
              )}
            </article>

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
                    onChange={(e) => setPeriod(e.target.value)}
                  >
                    <option value="7">{t.seven}</option>
                    <option value="30">{t.thirty}</option>
                    <option value="90">{t.ninety}</option>
                  </select>
                </div>

                {dashboardLoading ? (
                  <div className="chart-placeholder"><p>{t.chartLoading}</p></div>
                ) : dashboardError ? (
                  <div className="chart-placeholder" role="alert"><p>{t.chartError}</p></div>
                ) : !dailyTransactions.length ? (
                  <div className="chart-placeholder"><p>{t.chartEmpty}</p></div>
                ) : (
                  <div className="dashboard-chart-wrap">
                    <svg
                      className="dashboard-chart"
                      viewBox="0 0 1000 220"
                      role="img"
                      aria-label={`${t.chartTitle}: ${t.periodLabel(dashboardData.period_days)}`}
                    >
                      <line x1="20" y1="185" x2="980" y2="185" className="dashboard-chart-axis" />
                      {chartPoints.length > 1 && (
                        <polyline
                          points={chartPoints.map((point) => `${point.x},${point.y}`).join(" ")}
                          className="dashboard-chart-line"
                        />
                      )}
                      {chartPoints.map((point) => (
                        <circle
                          key={point.date}
                          cx={point.x}
                          cy={point.y}
                          r="4"
                          className="dashboard-chart-point"
                        >
                          <title>{`${point.date}: ${formatCount(point.transaction_count)}`}</title>
                        </circle>
                      ))}
                    </svg>
                    <div className="dashboard-chart-labels" aria-hidden="true">
                      {chartDateLabels.map((point) => (
                        <span key={point.date}>{formatDay(point.date)}</span>
                      ))}
                    </div>
                    <p className="dashboard-chart-caption">{t.chartInfo}</p>
                  </div>
                )}
              </article>

              <article className="dashboard-card risk-card">
                <div className="card-heading">
                  <div>
                    <h2>{t.riskTitle}</h2>
                    <p>{t.riskDescription}</p>
                  </div>
                </div>

                <div className="risk-empty-state risk-summary">
                  <div className="risk-metrics-list">
                    <div className="risk-metric">
                      <span>{t.riskRejectionRate}<small>{dashboardData ? t.periodLabel(dashboardData.period_days) : ""}</small></span>
                      <strong>{formatRate(dashboardData?.rejection_rate)}</strong>
                    </div>
                    <div className="risk-metric">
                      <span>{t.riskManualReviews}<small>{dashboardData ? t.periodLabel(dashboardData.period_days) : ""}</small></span>
                      <strong>{formatCount(dashboardData?.manual_review_count)}</strong>
                    </div>
                    <div className="risk-metric">
                      <span>{t.riskPendingReviews}<small>{t.snapshotLabel}</small></span>
                      <strong>{formatCount(dashboardData?.pending_reviews)}</strong>
                    </div>
                    <div className="risk-metric">
                      <span>{t.riskFraudAvoided}<small>{dashboardData ? t.periodLabel(dashboardData.period_days) : ""}</small></span>
                      <strong>{formatCount(dashboardData?.estimated_fraud_avoided)}</strong>
                    </div>
                  </div>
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
                </div>

                {dashboardFeedLoading ? (
                  <div className="empty-state"><p>{t.alertsLoading}</p></div>
                ) : dashboardFeedError ? (
                  <div className="empty-state"><p role="alert">{t.alertsError}</p></div>
                ) : !dashboardFeed || (
                  dashboardPendingReviews.length
                  + dashboardConfirmedFraudReviews.length
                  + dashboardRejectedTransactions.length
                ) === 0 ? (
                  <div className="empty-state">
                    <span className="empty-icon">♡</span>
                    <strong>{t.noAlerts}</strong>
                    <p>{t.alertsEmpty}</p>
                  </div>
                ) : (
                  <div className="dashboard-alerts-list">
                    {dashboardPendingReviews.length > 0 && (
                      <section>
                        <h3 className="dashboard-alert-group-title">
                          {t.pendingReviewAlerts} ({formatCount(dashboardFeed.pendingReviewTotal)})
                        </h3>
                        {dashboardPendingReviews.map((review) => (
                          <div className="activity-item" key={`pending-${review.review_id}`}>
                            <span className="activity-dot" />
                            <div>
                              <strong>{review.external_id}</strong>
                              <p>{t.recentReview} · {t.amount}: {formatCount(review.amount)} · {t.fraudScore}: {formatScore(review.fraud_score)}</p>
                              <small>{formatDate(review.created_at)}</small>
                            </div>
                          </div>
                        ))}
                      </section>
                    )}

                    {dashboardConfirmedFraudReviews.length > 0 && (
                      <section>
                        <h3 className="dashboard-alert-group-title">{t.confirmedFraudAlerts}</h3>
                        {dashboardConfirmedFraudReviews.map((review) => (
                          <div className="activity-item" key={`fraud-${review.review_id}`}>
                            <span className="activity-dot" />
                            <div>
                              <strong>{review.external_id}</strong>
                              <p>{t.amount}: {formatCount(review.amount)} · {t.fraudScore}: {formatScore(review.fraud_score)}</p>
                              <small>{formatDate(review.reviewed_at || review.created_at)}</small>
                            </div>
                          </div>
                        ))}
                      </section>
                    )}

                    {dashboardRejectedTransactions.length > 0 && (
                      <section>
                        <h3 className="dashboard-alert-group-title">{t.rejectedTransactionAlerts}</h3>
                        {dashboardRejectedTransactions.map((transaction) => (
                          <div className="activity-item" key={`rejected-${transaction.id}`}>
                            <span className="activity-dot" />
                            <div>
                              <strong>{transaction.external_id}</strong>
                              <p>{t.amount}: {formatCount(transaction.amount)} · {t.decisionLabels[transaction.decision]}</p>
                              <small>{formatDate(transaction.created_at)}</small>
                            </div>
                          </div>
                        ))}
                      </section>
                    )}
                  </div>
                )}
              </article>

              <article className="dashboard-card activity-card">
                <div className="card-heading">
                  <div>
                    <h2>{t.activity}</h2>
                    <p>{t.activityDescription}</p>
                  </div>
                </div>

                {dashboardFeedLoading ? (
                  <div className="empty-state"><p>{t.activityLoading}</p></div>
                ) : dashboardFeedError ? (
                  <div className="empty-state"><p role="alert">{t.activityError}</p></div>
                ) : dashboardRecentTransactions.length === 0 ? (
                  <div className="empty-state"><p>{t.activityEmpty}</p></div>
                ) : (
                  <div>
                    {dashboardRecentTransactions.map((transaction) => (
                      <div className="activity-item" key={transaction.id}>
                        <span className="activity-dot" />
                        <div>
                          <strong>{transaction.external_id}</strong>
                          <p>{t.amount}: {formatCount(transaction.amount)} · {t.decisionLabels[transaction.decision]}</p>
                          <small>{formatDate(transaction.created_at)}</small>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </article>
            </section>

            <footer className="dashboard-footer">
              <span>FraudGuard</span>
              <span>{t.footer}</span>
            </footer>
          </>
        ) : activePage === "Risk" ? (
          <section className="risk-configuration-page">
            {riskPlan && (
              <div className="risk-page-heading">
                <span className="risk-plan-badge">{t.riskPlan}: {riskPlan}</span>
              </div>
            )}

            {riskLoading ? (
              <p className="risk-page-message" role="status">{t.riskLoading}</p>
            ) : riskLoadError ? (
              <div className="risk-page-message" role="alert">
                <p>{riskLoadError === "forbidden" ? t.riskForbidden : t.riskLoadError}</p>
                <button type="button" onClick={() => setRiskRetry((value) => value + 1)}>
                  {t.riskRetry}
                </button>
              </div>
            ) : riskConfig && riskDraft ? (
              <>
                <section className="risk-panel">
                  <div className="risk-panel-heading">
                    <h3>{t.riskSettings}</h3>
                  </div>
                  {riskMessage && (
                    <p className={`risk-feedback ${riskMessage.type}`} role={riskMessage.type === "error" ? "alert" : "status"}>
                      {riskMessage.text}
                    </p>
                  )}
                  <form onSubmit={handleSaveRiskSettings}>
                    <div className="risk-settings-grid">
                      <label>
                        <span>{t.maxAmount}</span>
                        <input
                          type="number"
                          min="0.01"
                          max="9999999999.99"
                          step="0.01"
                          value={riskDraft.maxAmount}
                          placeholder={t.noMaxAmount}
                          disabled={!isProPlan || riskSaving}
                          onChange={(event) => setRiskDraft((current) => ({ ...current, maxAmount: event.target.value }))}
                        />
                      </label>
                      <label>
                        <span>{t.reviewThreshold}</span>
                        <input
                          type="number"
                          min="0.01"
                          max="100"
                          step="0.01"
                          required
                          value={riskDraft.reviewThreshold}
                          disabled={!isProPlan || riskSaving}
                          onChange={(event) => setRiskDraft((current) => ({ ...current, reviewThreshold: event.target.value }))}
                        />
                      </label>
                      <label>
                        <span>{t.rejectThreshold}</span>
                        <input
                          type="number"
                          min="0.01"
                          max="100"
                          step="0.01"
                          required
                          value={riskDraft.rejectThreshold}
                          disabled={!isProPlan || riskSaving}
                          onChange={(event) => setRiskDraft((current) => ({ ...current, rejectThreshold: event.target.value }))}
                        />
                      </label>
                      <label>
                        <span>{t.reviewCost}</span>
                        <input
                          type="number"
                          min="0"
                          max="99999999.99"
                          step="0.01"
                          required
                          value={riskDraft.reviewCost}
                          disabled={riskSaving}
                          onChange={(event) => setRiskDraft((current) => ({ ...current, reviewCost: event.target.value }))}
                        />
                      </label>
                      <label>
                        <span>{t.falseRejectLossRatio}</span>
                        <input
                          type="number"
                          min="0"
                          max="100"
                          step="0.01"
                          required
                          value={riskDraft.falseRejectLossRatio}
                          disabled={riskSaving}
                          onChange={(event) => setRiskDraft((current) => ({ ...current, falseRejectLossRatio: event.target.value }))}
                        />
                      </label>
                      <div className="risk-webhook-control">
                        <span className="risk-field-label">{t.webhook}</span>
                        <p>{riskWebhookConfigured ? t.webhookConfigured : t.webhookNotConfigured}</p>
                        <label>
                          <span>{t.webhookUrl}</span>
                          <input
                            type="url"
                            maxLength="500"
                            value={riskWebhookDraft}
                            placeholder={t.webhookUrlPlaceholder}
                            disabled={!isProPlan || riskSaving}
                            onChange={(event) => setRiskWebhookDraft(event.target.value)}
                          />
                        </label>
                        {riskWebhookConfigured && isProPlan && (
                          <button type="button" className="risk-secondary-button" disabled={riskSaving} onClick={handleClearWebhook}>
                            {t.clearWebhook}
                          </button>
                        )}
                      </div>
                    </div>
                    {!isProPlan && <p className="risk-plan-note">{t.proRequired}</p>}
                    <button className="risk-primary-button" type="submit" disabled={riskSaving || !riskConfig}>
                      {riskSaving ? t.riskSaving : t.saveRiskSettings}
                    </button>
                  </form>
                </section>

                {blocklistPanel}

                <section className="risk-panel">
                  <div className="risk-panel-heading">
                    <div>
                      <h3>{t.thresholdOptimization}</h3>
                      <p>{t.thresholdDescription}</p>
                    </div>
                  </div>
                  <button
                    type="button"
                    className="risk-primary-button"
                    disabled={!isProPlan || thresholdBusy}
                    onClick={handleSimulateThresholds}
                  >
                    {thresholdBusy ? t.riskSaving : t.simulateThresholds}
                  </button>
                  {!isProPlan && <p className="risk-plan-note">{t.proRequired}</p>}
                  {thresholdError && <p className="risk-feedback error" role="alert">{thresholdError}</p>}
                  {thresholdResult && (
                    <div className="threshold-result" aria-live="polite">
                      <h4>{t.thresholdResults}</h4>
                  <p>
                    {thresholdResult.applied
                      ? t.thresholdApplied
                      : thresholdResult.optimal_cost < thresholdResult.current_cost
                        ? t.thresholdRecommendation
                        : t.noThresholdImprovement}
                  </p>
                      <dl>
                        <div><dt>{t.currentCost}</dt><dd>{numberFormat.format(thresholdResult.current_cost)}</dd></div>
                        <div><dt>{t.optimalCost}</dt><dd>{numberFormat.format(thresholdResult.optimal_cost)}</dd></div>
                        <div><dt>{t.samplesUsed}</dt><dd>{formatCount(thresholdResult.samples_used)}</dd></div>
                        <div><dt>{t.reviewThreshold}</dt><dd>{formatRate(thresholdResult.review_threshold)}</dd></div>
                        <div><dt>{t.rejectThreshold}</dt><dd>{formatRate(thresholdResult.reject_threshold)}</dd></div>
                      </dl>
                      {thresholdResult.optimal_cost < thresholdResult.current_cost && !thresholdResult.applied && (
                        <button type="button" className="risk-secondary-button" disabled={thresholdBusy} onClick={handleApplyThresholds}>
                          {t.applyThresholds}
                        </button>
                      )}
                    </div>
                  )}
                </section>
              </>
            ) : null}
          </section>
        ) : activePage === "Reviews" ? (
          <section className="review-queue-page">
            {reviewsData && !reviewsLoading && !reviewsError && (
              <div className="review-queue-heading">
                <span className="transactions-total">{formatCount(reviewsData.total)}</span>
              </div>
            )}

            {reviewActionError && (
              <p className="review-action-message" role="alert">{reviewActionError}</p>
            )}

            {reviewsLoading ? (
              <p className="review-queue-message" role="status">{t.reviewLoading}</p>
            ) : reviewsError ? (
              <div className="review-queue-message" role="alert">
                <p>{t.reviewError}</p>
                <button type="button" onClick={() => setReviewsRetry((value) => value + 1)}>
                  {t.reviewRetry}
                </button>
              </div>
            ) : reviewsData?.items?.length ? (
              <>
                <div className="review-queue-list">
                  {reviewsData.items.map((review) => (
                    <article className="review-queue-item" key={review.review_id}>
                      <div className="review-item-heading">
                        <div>
                          <span className="review-item-label">{t.reviewReference}</span>
                          <h3>{review.external_id}</h3>
                        </div>
                        <span className="review-pending-badge">
                          {t.reviewStatusLabels[review.status] || review.status}
                        </span>
                      </div>

                      <dl className="review-item-details">
                        <div>
                          <dt>{t.reviewAmount}</dt>
                          <dd>{Number.isFinite(review.amount) ? numberFormat.format(review.amount) : "—"}</dd>
                        </div>
                        <div>
                          <dt>{t.reviewScore}</dt>
                          <dd>{formatScore(review.fraud_score)}</dd>
                        </div>
                        <div>
                          <dt>{t.reviewCountry}</dt>
                          <dd>{review.country || "—"}</dd>
                        </div>
                        <div>
                          <dt>{t.reviewQueued}</dt>
                          <dd>{formatDate(review.created_at)}</dd>
                        </div>
                        <div className="review-reason-detail">
                          <dt>{t.reviewReason}</dt>
                          <dd>{review.decision_reason || "—"}</dd>
                        </div>
                        <div>
                          <dt>{t.reviewStatus}</dt>
                          <dd>{t.reviewStatusLabels[review.status] || review.status || "—"}</dd>
                        </div>
                      </dl>

                      <div className="review-item-actions">
                        <button
                          type="button"
                          className="review-legitimate-button"
                          disabled={Boolean(reviewActionId) || reviewsLoading}
                          onClick={() => handleReviewDecision(review, "LEGITIMATE")}
                        >
                          {reviewActionId === review.review_id ? t.reviewSaving : t.legitimateAction}
                        </button>
                        <button
                          type="button"
                          className="review-fraud-button"
                          disabled={Boolean(reviewActionId) || reviewsLoading}
                          onClick={() => handleReviewDecision(review, "FRAUD")}
                        >
                          {reviewActionId === review.review_id ? t.reviewSaving : t.fraudAction}
                        </button>
                      </div>
                    </article>
                  ))}
                </div>

                <div className="transactions-pagination">
                  <span>
                    {t.paginationSummary(
                      reviewsData.offset + 1,
                      reviewsData.offset + reviewsData.items.length,
                      reviewsData.total,
                    )}
                  </span>
                  <div>
                    <button
                      type="button"
                      disabled={reviewsData.offset <= 0 || reviewsLoading || Boolean(reviewActionId)}
                      onClick={() => setReviewsOffset((value) => Math.max(0, value - reviewsLimit))}
                    >
                      {t.previousPage}
                    </button>
                    <button
                      type="button"
                      disabled={reviewsData.offset + reviewsData.items.length >= reviewsData.total || reviewsLoading || Boolean(reviewActionId)}
                      onClick={() => setReviewsOffset((value) => value + reviewsLimit)}
                    >
                      {t.nextPage}
                    </button>
                  </div>
                </div>
              </>
            ) : (
              <p className="review-queue-message" role="status">{t.reviewEmpty}</p>
            )}
          </section>
        ) : activePage === "Transactions" ? (
          <section className="transactions-page">
            {transactionsData && !transactionsLoading && !transactionsError && (
              <div className="transactions-heading">
                <span className="transactions-total">{formatCount(transactionsData.total)}</span>
              </div>
            )}

            {transactionsLoading ? (
              <p className="transactions-message" role="status">{t.transactionLoading}</p>
            ) : transactionsError ? (
              <div className="transactions-message" role="alert">
                <p>{t.transactionError}</p>
                <button type="button" onClick={() => setTransactionsRetry((value) => value + 1)}>
                  {t.transactionRetry}
                </button>
              </div>
            ) : transactionsData?.items?.length ? (
              <>
                <div className="transactions-table-wrap">
                  <table className="transactions-table">
                    <thead>
                      <tr>
                        <th>{t.transactionId}</th>
                        <th>{t.amount}</th>
                        <th>{t.decision}</th>
                        <th>{t.fraudScore}</th>
                        <th>{t.transactionDate}</th>
                      </tr>
                    </thead>
                    <tbody>
                      {transactionsData.items.map((transaction) => (
                        <tr key={transaction.id}>
                          <td className="transaction-reference">{transaction.external_id}</td>
                          <td>{Number.isFinite(transaction.amount) ? numberFormat.format(transaction.amount) : "—"}</td>
                          <td>
                            <span className={`transaction-decision decision-${String(transaction.decision).toLowerCase()}`}>
                              {t.decisionLabels[transaction.decision] || transaction.decision}
                            </span>
                            <small className="transaction-reason">
                              {t.transactionReason}: {transaction.decision_reason || "—"}
                            </small>
                          </td>
                          <td>{formatScore(transaction.fraud_score)}</td>
                          <td>{formatDate(transaction.created_at)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                <div className="transactions-pagination">
                  <span>
                    {t.paginationSummary(
                      transactionsData.offset + 1,
                      transactionsData.offset + transactionsData.items.length,
                      transactionsData.total,
                    )}
                  </span>
                  <div>
                    <button
                      type="button"
                      disabled={transactionsData.offset <= 0 || transactionsLoading}
                      onClick={() => setTransactionsOffset((value) => Math.max(0, value - transactionsLimit))}
                    >
                      {t.previousPage}
                    </button>
                    <button
                      type="button"
                      disabled={transactionsData.offset + transactionsData.items.length >= transactionsData.total || transactionsLoading}
                      onClick={() => setTransactionsOffset((value) => value + transactionsLimit)}
                    >
                      {t.nextPage}
                    </button>
                  </div>
                </div>
              </>
            ) : (
              <p className="transactions-message" role="status">{t.transactionEmpty}</p>
            )}
          </section>
        ) : activePage === "Blocklist" ? (
          <section className="risk-configuration-page">
            {blocklistPanel}
          </section>
        ) : activePage === "API" ? (
          <section className="management-page">
            {apiKeyMessage && (
              <p className={`risk-feedback ${apiKeyMessage.type}`} role={apiKeyMessage.type === "error" ? "alert" : "status"}>
                {apiKeyMessage.text}
              </p>
            )}
            {apiKeysLoading ? (
              <p className="risk-page-message" role="status">{t.apiKeyLoading}</p>
            ) : apiKeysError ? (
              <div className="risk-page-message" role="alert">
                <p>{apiKeysError === "forbidden" ? t.apiKeyForbidden : t.apiKeyLoadError}</p>
                {apiKeysError !== "forbidden" && (
                  <button type="button" onClick={() => setApiKeysRetry((value) => value + 1)}>{t.retry}</button>
                )}
              </div>
            ) : (
              <>
                <section className="risk-panel">
                  <form className="management-form" onSubmit={handleCreateApiKey}>
                    <label>
                      <span>{t.apiKeyName}</span>
                      <input
                        type="text"
                        required
                        maxLength="100"
                        value={apiKeyName}
                        onChange={(event) => setApiKeyName(event.target.value)}
                        placeholder={t.apiKeyNamePlaceholder}
                        disabled={apiKeySaving}
                      />
                    </label>
                    <button className="risk-primary-button" type="submit" disabled={apiKeySaving || !apiKeyName.trim()}>
                      {apiKeySaving ? t.riskSaving : t.createApiKey}
                    </button>
                  </form>
                  {revealedApiKey && (
                    <div className="one-time-secret" role="status">
                      <p>{t.apiKeyCreated}</p>
                      <code>{revealedApiKey}</code>
                      <button type="button" className="risk-secondary-button" onClick={handleCopyApiKey}>{t.apiKeyCopy}</button>
                      <button type="button" className="risk-secondary-button" onClick={() => setRevealedApiKey("")}>{t.apiKeyHide}</button>
                    </div>
                  )}
                </section>
                <section className="risk-panel">
                  <div className="management-list-heading"><h3>{t.nav.API}</h3></div>
                  {apiKeys.length === 0 ? (
                    <p className="risk-page-message">{t.apiKeyEmpty}</p>
                  ) : (
                    <ul className="management-list">
                      {apiKeys.map((key) => (
                        <li key={key.id}>
                          <div className="management-list-content">
                            <strong>{key.name}</strong>
                            <code>{key.prefix}</code>
                            <small>{key.is_active ? t.apiKeyActive : t.apiKeyRevokedStatus}</small>
                            <small>{t.apiKeyLastUsed}: {key.last_used_at ? formatDate(key.last_used_at) : t.apiKeyNeverUsed}</small>
                            <small>{formatDate(key.created_at)}</small>
                          </div>
                          {key.is_active && (
                            <button
                              type="button"
                              className="risk-secondary-button"
                              disabled={apiKeyBusyId === key.id}
                              onClick={() => handleRevokeApiKey(key)}
                            >
                              {apiKeyBusyId === key.id ? t.riskSaving : t.revokeApiKey}
                            </button>
                          )}
                        </li>
                      ))}
                    </ul>
                  )}
                </section>
              </>
            )}
          </section>
        ) : activePage === "Team" ? (
          <section className="management-page">
            {teamMessage && (
              <p className={`risk-feedback ${teamMessage.type}`} role={teamMessage.type === "error" ? "alert" : "status"}>
                {teamMessage.text}
              </p>
            )}
            {teamLoading ? (
              <p className="risk-page-message" role="status">{t.teamLoading}</p>
            ) : teamError ? (
              <div className="risk-page-message" role="alert">
                <p>{teamError === "forbidden" ? t.teamForbidden : t.teamLoadError}</p>
                {teamError !== "forbidden" && (
                  <button type="button" onClick={() => setTeamRetry((value) => value + 1)}>{t.retry}</button>
                )}
              </div>
            ) : (
              <>
                <section className="risk-panel">
                  <h3>{t.inviteMember}</h3>
                  <form className="management-form" onSubmit={handleInviteMember}>
                    <label>
                      <span>{t.inviteEmail}</span>
                      <input
                        type="email"
                        required
                        maxLength="255"
                        value={inviteEmail}
                        onChange={(event) => setInviteEmail(event.target.value)}
                        disabled={inviteSaving}
                      />
                    </label>
                    <label>
                      <span>{t.inviteRole}</span>
                      <select value={inviteRole} disabled={inviteSaving} onChange={(event) => setInviteRole(event.target.value)}>
                        <option value="MEMBER">{t.memberRole}</option>
                        <option value="ADMIN">{t.adminRole}</option>
                      </select>
                    </label>
                    <button className="risk-primary-button" type="submit" disabled={inviteSaving || !inviteEmail.trim()}>
                      {inviteSaving ? t.riskSaving : t.inviteMember}
                    </button>
                  </form>
                </section>
                <section className="risk-panel">
                  <h3>{t.teamMembers}</h3>
                  {teamMembers.length === 0 ? (
                    <p className="risk-page-message">{t.teamEmpty}</p>
                  ) : (
                    <ul className="management-list">
                      {teamMembers.map((member) => {
                        const canChangeRole = member.id !== currentUserId
                          && member.role !== "OWNER"
                          && (userRole === "OWNER" || member.role === "MEMBER");
                        return (
                          <li key={member.id}>
                            <div className="management-list-content">
                              <strong>{member.full_name || member.email}</strong>
                              {member.full_name && <small>{member.email}</small>}
                              <small>{member.is_active ? t.memberActive : t.memberInactive}</small>
                            </div>
                            {canChangeRole ? (
                              <label className="management-role-control">
                                <span>{t.changeRole}</span>
                                <select
                                  value={member.role}
                                  disabled={teamBusyId === member.id}
                                  onChange={(event) => handleChangeMemberRole(member, event.target.value)}
                                >
                                  <option value="MEMBER">{t.memberRole}</option>
                                  <option value="ADMIN">{t.adminRole}</option>
                                </select>
                              </label>
                            ) : (
                              <span className="management-role-label">{roleLabels[member.role] || member.role}</span>
                            )}
                          </li>
                        );
                      })}
                    </ul>
                  )}
                </section>
                <section className="risk-panel">
                  <h3>{t.teamInvitations}</h3>
                  {teamInvitations.length === 0 ? (
                    <p className="risk-page-message">{t.invitationsEmpty}</p>
                  ) : (
                    <ul className="management-list">
                      {teamInvitations.map((invitation) => {
                        const expired = !invitation.accepted_at
                          && new Date(invitation.expires_at).getTime() <= currentTime;
                        const statusLabel = invitation.accepted_at
                          ? t.invitationAccepted
                          : expired ? t.invitationExpired : t.invitationPending;
                        return (
                          <li key={invitation.id}>
                            <div className="management-list-content">
                              <strong>{invitation.email}</strong>
                              <small>{roleLabels[invitation.role] || invitation.role}</small>
                              <small>{statusLabel} · {formatDate(invitation.expires_at)}</small>
                            </div>
                          </li>
                        );
                      })}
                    </ul>
                  )}
                  <p className="risk-plan-note">{t.noTeamActions}</p>
                </section>
              </>
            )}
          </section>
        ) : activePage === "Settings" ? (
          <section className="management-page">
            <section className="profile-card settings-card">
              <h2>{t.languagePreference}</h2>
              <label className="settings-language-control">
                <span>{t.languagePreference}</span>
                <select value={language} onChange={(event) => setLanguage(event.target.value)}>
                  <option value="fr">{t.french}</option>
                  <option value="en">{t.english}</option>
                </select>
              </label>
              <p className="risk-plan-note">{t.languageSessionOnly}</p>
            </section>
            <section className="profile-card">
              <h2>{t.accountSettings}</h2>
              <dl className="profile-details">
                <div><dt>{t.fullName}</dt><dd>{userFullName || t.notProvided}</dd></div>
                <div><dt>{t.email}</dt><dd>{userEmail || t.notProvided}</dd></div>
                <div><dt>{t.company}</dt><dd>{companyName}</dd></div>
                <div><dt>{t.role}</dt><dd>{roleLabels[userRole] || userRole || t.notProvided}</dd></div>
              </dl>
              <button type="button" className="risk-secondary-button" onClick={() => handleNavigation("Profile")}>
                {t.profile}
              </button>
            </section>
          </section>
        ) : activePage === "Profile" ? (
          <section className="profile-card">
            <dl className="profile-details">
              <div>
                <dt>{t.fullName}</dt>
                <dd>{userFullName || t.notProvided}</dd>
              </div>
              <div>
                <dt>{t.email}</dt>
                <dd>{userEmail || t.notProvided}</dd>
              </div>
              <div>
                <dt>{t.company}</dt>
                <dd>{companyName}</dd>
              </div>
              <div>
                <dt>{t.role}</dt>
                <dd>{roleLabels[userRole] || userRole || t.notProvided}</dd>
              </div>
            </dl>
          </section>
        ) : (
          <section className="coming-soon-card">
            <div className="coming-soon-icon">✦</div>
            <h2>{t.nav[activePage]}</h2>
            <p>{t.comingSoon}</p>
            <button onClick={() => handleNavigation("Dashboard")}>
              {t.back}
            </button>
          </section>
        )}
      </main>
      {showQuotaModal && (
        <div className="quota-modal-backdrop">
          <section
            className="quota-modal"
            role="dialog"
            aria-modal="true"
            aria-labelledby="quota-modal-title"
          >
            <div className="quota-modal-topline">
              <span className={`quota-modal-plan ${quotaModalPlan === "PRO" ? "pro" : "free"}`}>
                {quotaModalPlan ? t.planBadge(quotaModalPlan) : t.quotaTitle}
              </span>
              <button
                className="quota-modal-close"
                type="button"
                aria-label={t.closeQuotaModal}
                onClick={() => setQuotaModalDismissed(true)}
              >×</button>
            </div>
            <h2 id="quota-modal-title">
              {quotaModalPlan === "PRO" ? t.proQuotaModalTitle : t.quotaModalTitle}
            </h2>
            {quotaModalUsed != null && quotaModalLimit != null
              && Number.isFinite(Number(quotaModalUsed))
              && Number.isFinite(Number(quotaModalLimit)) && (
              <p className="quota-modal-usage">
                {t.quotaModalUsage(formatCount(Number(quotaModalUsed)), formatCount(Number(quotaModalLimit)))}
              </p>
            )}

            {quotaModalPlan === "PRO" ? (
              <>
                <p className="quota-modal-reset">
                  {quota?.reset_at
                    ? t.resetQuota(formatDate(quota.reset_at))
                    : t.quotaReached}
                </p>
                <a className="quota-modal-primary" href={upgradeRequestUrl}>
                  {t.contactAdmin}
                </a>
              </>
            ) : quotaModalPlan === "FREE" ? (
              <>
                <div className="quota-modal-upgrade">
                  <h3>{t.upgradeTitle}</h3>
                  <p>{t.upgradeDailyLimit(formatCount(100000))}</p>
                </div>
                <div className="quota-modal-benefits">
                  <strong>{t.proBenefitsTitle}</strong>
                  <ul>
                    {t.proBenefits.map((benefit) => <li key={benefit}>{benefit}</li>)}
                  </ul>
                </div>
                <a className="quota-modal-primary" href={upgradeRequestUrl}>
                  {t.requestUpgrade}
                </a>
              </>
            ) : (
              <a className="quota-modal-primary" href={upgradeRequestUrl}>
                {t.contactAdmin}
              </a>
            )}

            <button
              className="quota-modal-secondary"
              type="button"
              onClick={() => {
                setQuotaModalDismissed(false);
                setDashboardRefresh((value) => value + 1);
              }}
            >
              {t.refreshQuota}
            </button>
            <button
              className="quota-modal-dismiss"
              type="button"
              onClick={() => setQuotaModalDismissed(true)}
            >
              {t.closeQuotaModal}
            </button>
          </section>
        </div>
      )}
    </div>
  );
}

export default Dashboard;
