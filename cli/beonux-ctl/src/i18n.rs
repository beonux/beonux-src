//! Zero-dependency internationalization (i18n) catalogs for `beonux-ctl`.
//!
//! Supports six locales with UK English (`en-GB`) as the default matching
//! `mkosi.conf` (`Locale=en_GB.UTF-8`):
//! - `en-GB` — English (United Kingdom)
//! - `en-US` — English (United States)
//! - `fr-FR` — Français (France)
//! - `de-DE` — Deutsch (Deutschland)
//! - `es-ES` — Español (España)
//! - `ja-JP` — 日本語 (日本)
//!
//! Every [`MessageKey`] is matched exhaustively across all [`Locale`] variants,
//! guaranteeing at compile time that no translation can ever be omitted.

/// Supported UI and CLI locales for `beonux`.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum Locale {
    /// English (United Kingdom) — default locale.
    EnGb,
    /// English (United States).
    EnUs,
    /// French (France).
    FrFr,
    /// German (Germany).
    DeDe,
    /// Spanish (Spain).
    EsEs,
    /// Japanese (Japan).
    JaJp,
}

impl Locale {
    /// Complete list of supported locales in canonical order.
    pub const ALL: [Locale; 6] = [
        Locale::EnGb,
        Locale::EnUs,
        Locale::FrFr,
        Locale::DeDe,
        Locale::EsEs,
        Locale::JaJp,
    ];

    /// Return the BCP-47 language tag (for example `"en-GB"`).
    pub const fn code(self) -> &'static str {
        match self {
            Self::EnGb => "en-GB",
            Self::EnUs => "en-US",
            Self::FrFr => "fr-FR",
            Self::DeDe => "de-DE",
            Self::EsEs => "es-ES",
            Self::JaJp => "ja-JP",
        }
    }

    /// Return the POSIX UTF-8 locale identifier (for example `"en_GB.UTF-8"`).
    pub const fn posix_locale(self) -> &'static str {
        match self {
            Self::EnGb => "en_GB.UTF-8",
            Self::EnUs => "en_US.UTF-8",
            Self::FrFr => "fr_FR.UTF-8",
            Self::DeDe => "de_DE.UTF-8",
            Self::EsEs => "es_ES.UTF-8",
            Self::JaJp => "ja_JP.UTF-8",
        }
    }

    /// Return the native display name of the locale.
    pub const fn native_name(self) -> &'static str {
        match self {
            Self::EnGb => "English (United Kingdom)",
            Self::EnUs => "English (United States)",
            Self::FrFr => "Français (France)",
            Self::DeDe => "Deutsch (Deutschland)",
            Self::EsEs => "Español (España)",
            Self::JaJp => "日本語 (日本)",
        }
    }

    /// Parse a BCP-47 tag, POSIX locale, or short language code.
    ///
    /// # Examples
    ///
    /// ```
    /// use beonux_ctl::i18n::Locale;
    ///
    /// assert_eq!(Locale::parse("en_GB.UTF-8"), Some(Locale::EnGb));
    /// assert_eq!(Locale::parse("fr-FR"), Some(Locale::FrFr));
    /// assert_eq!(Locale::parse("ja"), Some(Locale::JaJp));
    /// assert_eq!(Locale::parse("C"), None);
    /// ```
    pub fn parse(input: &str) -> Option<Self> {
        let trimmed = input.trim();
        if trimmed.is_empty() {
            return None;
        }
        // Strip POSIX encoding (`.UTF-8`) and modifier (`@euro`).
        let base = trimmed
            .split(['.', '@'])
            .next()
            .unwrap_or("")
            .replace('_', "-")
            .to_ascii_lowercase();

        match base.as_str() {
            "en" | "en-gb" => Some(Self::EnGb),
            "en-us" => Some(Self::EnUs),
            "fr" | "fr-fr" => Some(Self::FrFr),
            "de" | "de-de" => Some(Self::DeDe),
            "es" | "es-es" => Some(Self::EsEs),
            "ja" | "ja-jp" => Some(Self::JaJp),
            _ => None,
        }
    }

    /// Resolve the active locale from ordered environment variable candidates
    /// (typically `[BEONUX_LANG, LC_ALL, LC_MESSAGES, LANG]`), falling back to
    /// [`Locale::EnGb`].
    pub fn from_env_vars(candidates: &[Option<&str>]) -> Self {
        for cand in candidates.iter().flatten() {
            if let Some(locale) = Self::parse(cand) {
                return locale;
            }
        }
        Self::EnGb
    }
}

/// Exhaustive set of localized message keys for `beonux-ctl`.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Hash)]
pub enum MessageKey {
    /// CLI help banner with `{0}` version.
    HelpHeader,
    /// Usage section heading and command summary.
    HelpUsage,
    /// System status section heading.
    StatusHeader,
    /// Doctor audit section heading.
    DoctorHeader,
    /// Kernel version field label.
    LabelKernel,
    /// dm-verity state field label.
    LabelVerity,
    /// AppArmor state field label.
    LabelAppArmor,
    /// Firewall state field label.
    LabelFirewall,
    /// NTS time sync state field label.
    LabelNts,
    /// AMD P-State EPP driver label.
    LabelAmdEpp,
    /// Active status word.
    StateActive,
    /// Inactive status word.
    StateInactive,
    /// Available status word.
    StateAvailable,
    /// Missing status word.
    StateMissing,
    /// Unavailable status word.
    StateUnavailable,
    /// Unset status word.
    StateUnset,
    /// Power mode: Saver.
    PowerSaver,
    /// Power mode: Balanced.
    PowerBalanced,
    /// Power mode: Performance.
    PowerPerformance,
    /// Selected power mode confirmation (`{0}` label, `{1}` EPP hint).
    PowerModeSet,
    /// Current power mode summary (`{0}` label).
    PowerModeCurrent,
    /// Listening sockets count line (`{0}` count).
    SocketsListening,
    /// Supported locales list heading.
    LocalesHeader,
    /// Active locale line (`{0}` code, `{1}` native name).
    LocaleCurrent,
    /// Command ready notice (`{0}` command name).
    CommandReady,
    /// Dotfiles repository argument required error.
    ErrDotfilesRepoRequired,
    /// Unknown CLI command error (`{0}` token).
    ErrUnknownCommand,
    /// Unknown power mode error (`{0}` token).
    ErrUnknownPowerMode,
    /// Unknown locale error (`{0}` token).
    ErrUnknownLocale,
    /// Missing option value error (`{0}` option name).
    ErrMissingOptionValue,
    /// Strict doctor check failure summary (`{0}` count of findings).
    ErrDoctorStrictFailed,
}

impl MessageKey {
    /// Complete slice of every message key for exhaustive verification.
    pub const ALL: [MessageKey; 31] = [
        Self::HelpHeader,
        Self::HelpUsage,
        Self::StatusHeader,
        Self::DoctorHeader,
        Self::LabelKernel,
        Self::LabelVerity,
        Self::LabelAppArmor,
        Self::LabelFirewall,
        Self::LabelNts,
        Self::LabelAmdEpp,
        Self::StateActive,
        Self::StateInactive,
        Self::StateAvailable,
        Self::StateMissing,
        Self::StateUnavailable,
        Self::StateUnset,
        Self::PowerSaver,
        Self::PowerBalanced,
        Self::PowerPerformance,
        Self::PowerModeSet,
        Self::PowerModeCurrent,
        Self::SocketsListening,
        Self::LocalesHeader,
        Self::LocaleCurrent,
        Self::CommandReady,
        Self::ErrDotfilesRepoRequired,
        Self::ErrUnknownCommand,
        Self::ErrUnknownPowerMode,
        Self::ErrUnknownLocale,
        Self::ErrMissingOptionValue,
        Self::ErrDoctorStrictFailed,
    ];
}

/// Look up the localized template string for a given [`Locale`] and [`MessageKey`].
pub const fn translate(locale: Locale, key: MessageKey) -> &'static str {
    match (locale, key) {
        // ---- en-GB (UK English, default) ----
        (Locale::EnGb, MessageKey::HelpHeader) => {
            "beonux-ctl {0} - beonux immutable workstation control"
        }
        (Locale::EnGb, MessageKey::HelpUsage) => {
            "Usage:\n  \
             beonux-ctl status [--json]            Show OS metadata, integrity, and hardware state\n  \
             beonux-ctl doctor [--json] [--strict] Audit listening sockets, sudo-rs, and tools\n  \
             beonux-ctl check-update               Check GitHub Releases for atomic A/B updates\n  \
             beonux-ctl update                     Apply atomic A/B update via systemd-sysupdate\n  \
             beonux-ctl dotfiles <repository>      Apply your own dotfiles with chezmoi\n  \
             beonux-ctl power-mode [mode]          Show or set power mode (saver|balanced|performance)\n  \
             beonux-ctl locale [list]              Show active or supported locales\n\n\
             Global options:\n  \
             --lang <code>   Override display locale (en-GB, en-US, fr-FR, de-DE, es-ES, ja-JP)\n  \
             --json          Emit structured JSON output (status, doctor, locale)\n  \
             --strict        Return non-zero if doctor detects open sockets or missing controls"
        }
        (Locale::EnGb, MessageKey::StatusHeader) => "=== beonux System Status ===",
        (Locale::EnGb, MessageKey::DoctorHeader) => "=== beonux Security & Hardware Doctor ===",
        (Locale::EnGb, MessageKey::LabelKernel) => "Kernel",
        (Locale::EnGb, MessageKey::LabelVerity) => "dm-verity",
        (Locale::EnGb, MessageKey::LabelAppArmor) => "AppArmor",
        (Locale::EnGb, MessageKey::LabelFirewall) => "Firewall",
        (Locale::EnGb, MessageKey::LabelNts) => "NTS Time",
        (Locale::EnGb, MessageKey::LabelAmdEpp) => "AMD EPP",
        (Locale::EnGb, MessageKey::StateActive) => "active",
        (Locale::EnGb, MessageKey::StateInactive) => "inactive",
        (Locale::EnGb, MessageKey::StateAvailable) => "available",
        (Locale::EnGb, MessageKey::StateMissing) => "missing",
        (Locale::EnGb, MessageKey::StateUnavailable) => "unavailable",
        (Locale::EnGb, MessageKey::StateUnset) => "unset",
        (Locale::EnGb, MessageKey::PowerSaver) => "Saver",
        (Locale::EnGb, MessageKey::PowerBalanced) => "Balanced",
        (Locale::EnGb, MessageKey::PowerPerformance) => "Performance",
        (Locale::EnGb, MessageKey::PowerModeSet) => "Power mode: {0} (AMD EPP hint: {1})",
        (Locale::EnGb, MessageKey::PowerModeCurrent) => {
            "Power mode: {0} (specify saver | balanced | performance)"
        }
        (Locale::EnGb, MessageKey::SocketsListening) => "{0} listening",
        (Locale::EnGb, MessageKey::LocalesHeader) => "Supported beonux locales:",
        (Locale::EnGb, MessageKey::LocaleCurrent) => "Active locale: {0} ({1})",
        (Locale::EnGb, MessageKey::CommandReady) => {
            "Command '{0}' ready (executes on beonux target host)."
        }
        (Locale::EnGb, MessageKey::ErrDotfilesRepoRequired) => {
            "dotfiles requires a repository argument: beonux-ctl dotfiles <repository>"
        }
        (Locale::EnGb, MessageKey::ErrUnknownCommand) => "unknown command: {0}",
        (Locale::EnGb, MessageKey::ErrUnknownPowerMode) => "unknown power mode: {0}",
        (Locale::EnGb, MessageKey::ErrUnknownLocale) => "unsupported locale: {0}",
        (Locale::EnGb, MessageKey::ErrMissingOptionValue) => "missing value for option: {0}",
        (Locale::EnGb, MessageKey::ErrDoctorStrictFailed) => {
            "strict security audit failed with {0} finding(s)"
        }

        // ---- en-US (US English) ----
        (Locale::EnUs, MessageKey::HelpHeader) => {
            "beonux-ctl {0} - beonux immutable workstation control"
        }
        (Locale::EnUs, MessageKey::HelpUsage) => {
            "Usage:\n  \
             beonux-ctl status [--json]            Show OS metadata, integrity, and hardware state\n  \
             beonux-ctl doctor [--json] [--strict] Audit listening sockets, sudo-rs, and tools\n  \
             beonux-ctl check-update               Check GitHub Releases for atomic A/B updates\n  \
             beonux-ctl update                     Apply atomic A/B update via systemd-sysupdate\n  \
             beonux-ctl dotfiles <repository>      Apply your own dotfiles with chezmoi\n  \
             beonux-ctl power-mode [mode]          Show or set power mode (saver|balanced|performance)\n  \
             beonux-ctl locale [list]              Show active or supported locales\n\n\
             Global options:\n  \
             --lang <code>   Override display locale (en-GB, en-US, fr-FR, de-DE, es-ES, ja-JP)\n  \
             --json          Emit structured JSON output (status, doctor, locale)\n  \
             --strict        Return nonzero if doctor detects open sockets or missing controls"
        }
        (Locale::EnUs, MessageKey::StatusHeader) => "=== beonux System Status ===",
        (Locale::EnUs, MessageKey::DoctorHeader) => "=== beonux Security & Hardware Doctor ===",
        (Locale::EnUs, MessageKey::LabelKernel) => "Kernel",
        (Locale::EnUs, MessageKey::LabelVerity) => "dm-verity",
        (Locale::EnUs, MessageKey::LabelAppArmor) => "AppArmor",
        (Locale::EnUs, MessageKey::LabelFirewall) => "Firewall",
        (Locale::EnUs, MessageKey::LabelNts) => "NTS Time",
        (Locale::EnUs, MessageKey::LabelAmdEpp) => "AMD EPP",
        (Locale::EnUs, MessageKey::StateActive) => "active",
        (Locale::EnUs, MessageKey::StateInactive) => "inactive",
        (Locale::EnUs, MessageKey::StateAvailable) => "available",
        (Locale::EnUs, MessageKey::StateMissing) => "missing",
        (Locale::EnUs, MessageKey::StateUnavailable) => "unavailable",
        (Locale::EnUs, MessageKey::StateUnset) => "unset",
        (Locale::EnUs, MessageKey::PowerSaver) => "Power Saver",
        (Locale::EnUs, MessageKey::PowerBalanced) => "Balanced",
        (Locale::EnUs, MessageKey::PowerPerformance) => "Performance",
        (Locale::EnUs, MessageKey::PowerModeSet) => "Power mode: {0} (AMD EPP hint: {1})",
        (Locale::EnUs, MessageKey::PowerModeCurrent) => {
            "Power mode: {0} (specify saver | balanced | performance)"
        }
        (Locale::EnUs, MessageKey::SocketsListening) => "{0} listening",
        (Locale::EnUs, MessageKey::LocalesHeader) => "Supported beonux locales:",
        (Locale::EnUs, MessageKey::LocaleCurrent) => "Active locale: {0} ({1})",
        (Locale::EnUs, MessageKey::CommandReady) => {
            "Command '{0}' ready (executes on beonux target host)."
        }
        (Locale::EnUs, MessageKey::ErrDotfilesRepoRequired) => {
            "dotfiles requires a repository argument: beonux-ctl dotfiles <repository>"
        }
        (Locale::EnUs, MessageKey::ErrUnknownCommand) => "unknown command: {0}",
        (Locale::EnUs, MessageKey::ErrUnknownPowerMode) => "unknown power mode: {0}",
        (Locale::EnUs, MessageKey::ErrUnknownLocale) => "unsupported locale: {0}",
        (Locale::EnUs, MessageKey::ErrMissingOptionValue) => "missing value for option: {0}",
        (Locale::EnUs, MessageKey::ErrDoctorStrictFailed) => {
            "strict security audit failed with {0} finding(s)"
        }

        // ---- fr-FR (French) ----
        (Locale::FrFr, MessageKey::HelpHeader) => {
            "beonux-ctl {0} - contrôle du poste de travail immuable beonux"
        }
        (Locale::FrFr, MessageKey::HelpUsage) => {
            "Utilisation :\n  \
             beonux-ctl status [--json]            Afficher les métadonnées, l'intégrité et le matériel\n  \
             beonux-ctl doctor [--json] [--strict] Auditer les ports ouverts, sudo-rs et les outils\n  \
             beonux-ctl check-update               Vérifier les mises à jour atomiques A/B sur GitHub\n  \
             beonux-ctl update                     Appliquer une mise à jour A/B via systemd-sysupdate\n  \
             beonux-ctl dotfiles <dépôt>           Appliquer vos propres dotfiles avec chezmoi\n  \
             beonux-ctl power-mode [mode]          Afficher ou définir le mode d'énergie (saver|balanced|performance)\n  \
             beonux-ctl locale [list]              Afficher la langue active ou les langues prises en charge\n\n\
             Options globales :\n  \
             --lang <code>   Définir la langue d'affichage (en-GB, en-US, fr-FR, de-DE, es-ES, ja-JP)\n  \
             --json          Produire une sortie JSON structurée (status, doctor, locale)\n  \
             --strict        Retourner un code d'erreur si l'audit détecte un problème"
        }
        (Locale::FrFr, MessageKey::StatusHeader) => "=== État du système beonux ===",
        (Locale::FrFr, MessageKey::DoctorHeader) => "=== Diagnostic sécurité et matériel beonux ===",
        (Locale::FrFr, MessageKey::LabelKernel) => "Noyau",
        (Locale::FrFr, MessageKey::LabelVerity) => "dm-verity",
        (Locale::FrFr, MessageKey::LabelAppArmor) => "AppArmor",
        (Locale::FrFr, MessageKey::LabelFirewall) => "Pare-feu",
        (Locale::FrFr, MessageKey::LabelNts) => "Heure NTS",
        (Locale::FrFr, MessageKey::LabelAmdEpp) => "AMD EPP",
        (Locale::FrFr, MessageKey::StateActive) => "actif",
        (Locale::FrFr, MessageKey::StateInactive) => "inactif",
        (Locale::FrFr, MessageKey::StateAvailable) => "disponible",
        (Locale::FrFr, MessageKey::StateMissing) => "manquant",
        (Locale::FrFr, MessageKey::StateUnavailable) => "indisponible",
        (Locale::FrFr, MessageKey::StateUnset) => "non défini",
        (Locale::FrFr, MessageKey::PowerSaver) => "Économie",
        (Locale::FrFr, MessageKey::PowerBalanced) => "Équilibré",
        (Locale::FrFr, MessageKey::PowerPerformance) => "Performance",
        (Locale::FrFr, MessageKey::PowerModeSet) => {
            "Mode d'énergie : {0} (indicateur AMD EPP : {1})"
        }
        (Locale::FrFr, MessageKey::PowerModeCurrent) => {
            "Mode d'énergie : {0} (indiquez saver | balanced | performance)"
        }
        (Locale::FrFr, MessageKey::SocketsListening) => "{0} en écoute",
        (Locale::FrFr, MessageKey::LocalesHeader) => "Langues prises en charge par beonux :",
        (Locale::FrFr, MessageKey::LocaleCurrent) => "Langue active : {0} ({1})",
        (Locale::FrFr, MessageKey::CommandReady) => {
            "Commande '{0}' prête (s'exécute sur l'hôte cible beonux)."
        }
        (Locale::FrFr, MessageKey::ErrDotfilesRepoRequired) => {
            "dotfiles nécessite un dépôt : beonux-ctl dotfiles <dépôt>"
        }
        (Locale::FrFr, MessageKey::ErrUnknownCommand) => "commande inconnue : {0}",
        (Locale::FrFr, MessageKey::ErrUnknownPowerMode) => "mode d'énergie inconnu : {0}",
        (Locale::FrFr, MessageKey::ErrUnknownLocale) => "langue non prise en charge : {0}",
        (Locale::FrFr, MessageKey::ErrMissingOptionValue) => "valeur manquante pour l'option : {0}",
        (Locale::FrFr, MessageKey::ErrDoctorStrictFailed) => {
            "l'audit de sécurité strict a échoué avec {0} anomalie(s)"
        }

        // ---- de-DE (German) ----
        (Locale::DeDe, MessageKey::HelpHeader) => {
            "beonux-ctl {0} - Steuerung für unveränderliche beonux-Workstations"
        }
        (Locale::DeDe, MessageKey::HelpUsage) => {
            "Verwendung:\n  \
             beonux-ctl status [--json]            Systemmetadaten, Integrität und Hardware anzeigen\n  \
             beonux-ctl doctor [--json] [--strict] Offene Ports, sudo-rs und Werkzeuge prüfen\n  \
             beonux-ctl check-update               Auf atomare A/B-Aktualisierungen auf GitHub prüfen\n  \
             beonux-ctl update                     Atomare A/B-Aktualisierung via systemd-sysupdate ausführen\n  \
             beonux-ctl dotfiles <Repository>      Eigene Dotfiles mit chezmoi anwenden\n  \
             beonux-ctl power-mode [Modus]         Energiemodus anzeigen oder setzen (saver|balanced|performance)\n  \
             beonux-ctl locale [list]              Aktive oder unterstützte Sprachen anzeigen\n\n\
             Globale Optionen:\n  \
             --lang <Code>   Anzeigesprache festlegen (en-GB, en-US, fr-FR, de-DE, es-ES, ja-JP)\n  \
             --json          Strukturierte JSON-Ausgabe erzeugen (status, doctor, locale)\n  \
             --strict        Fehlercode liefern, wenn der Audit Probleme meldet"
        }
        (Locale::DeDe, MessageKey::StatusHeader) => "=== beonux Systemstatus ===",
        (Locale::DeDe, MessageKey::DoctorHeader) => "=== beonux Sicherheits- & Hardware-Diagnose ===",
        (Locale::DeDe, MessageKey::LabelKernel) => "Kernel",
        (Locale::DeDe, MessageKey::LabelVerity) => "dm-verity",
        (Locale::DeDe, MessageKey::LabelAppArmor) => "AppArmor",
        (Locale::DeDe, MessageKey::LabelFirewall) => "Firewall",
        (Locale::DeDe, MessageKey::LabelNts) => "NTS-Zeit",
        (Locale::DeDe, MessageKey::LabelAmdEpp) => "AMD EPP",
        (Locale::DeDe, MessageKey::StateActive) => "aktiv",
        (Locale::DeDe, MessageKey::StateInactive) => "inaktiv",
        (Locale::DeDe, MessageKey::StateAvailable) => "verfügbar",
        (Locale::DeDe, MessageKey::StateMissing) => "fehlt",
        (Locale::DeDe, MessageKey::StateUnavailable) => "nicht verfügbar",
        (Locale::DeDe, MessageKey::StateUnset) => "nicht gesetzt",
        (Locale::DeDe, MessageKey::PowerSaver) => "Energiesparen",
        (Locale::DeDe, MessageKey::PowerBalanced) => "Ausgewogen",
        (Locale::DeDe, MessageKey::PowerPerformance) => "Leistung",
        (Locale::DeDe, MessageKey::PowerModeSet) => "Energiemodus: {0} (AMD-EPP-Hinweis: {1})",
        (Locale::DeDe, MessageKey::PowerModeCurrent) => {
            "Energiemodus: {0} (saver | balanced | performance angeben)"
        }
        (Locale::DeDe, MessageKey::SocketsListening) => "{0} lauschend",
        (Locale::DeDe, MessageKey::LocalesHeader) => "Unterstützte beonux-Sprachen:",
        (Locale::DeDe, MessageKey::LocaleCurrent) => "Aktive Sprache: {0} ({1})",
        (Locale::DeDe, MessageKey::CommandReady) => {
            "Befehl '{0}' bereit (wird auf dem beonux-Zielsystem ausgeführt)."
        }
        (Locale::DeDe, MessageKey::ErrDotfilesRepoRequired) => {
            "dotfiles erfordert ein Repository: beonux-ctl dotfiles <Repository>"
        }
        (Locale::DeDe, MessageKey::ErrUnknownCommand) => "unbekannter Befehl: {0}",
        (Locale::DeDe, MessageKey::ErrUnknownPowerMode) => "unbekannter Energiemodus: {0}",
        (Locale::DeDe, MessageKey::ErrUnknownLocale) => "nicht unterstützte Sprache: {0}",
        (Locale::DeDe, MessageKey::ErrMissingOptionValue) => "fehlender Wert für Option: {0}",
        (Locale::DeDe, MessageKey::ErrDoctorStrictFailed) => {
            "strenge Sicherheitsprüfung fehlgeschlagen ({0} Befunde)"
        }

        // ---- es-ES (Spanish) ----
        (Locale::EsEs, MessageKey::HelpHeader) => {
            "beonux-ctl {0} - control de estación de trabajo inmutable beonux"
        }
        (Locale::EsEs, MessageKey::HelpUsage) => {
            "Uso:\n  \
             beonux-ctl status [--json]            Mostrar metadatos, integridad y estado del hardware\n  \
             beonux-ctl doctor [--json] [--strict] Auditar puertos abiertos, sudo-rs y herramientas\n  \
             beonux-ctl check-update               Comprobar actualizaciones atómicas A/B en GitHub\n  \
             beonux-ctl update                     Aplicar actualización A/B mediante systemd-sysupdate\n  \
             beonux-ctl dotfiles <repositorio>     Aplicar tus propios dotfiles con chezmoi\n  \
             beonux-ctl power-mode [modo]          Mostrar o definir el modo de energía (saver|balanced|performance)\n  \
             beonux-ctl locale [list]              Mostrar el idioma activo o los idiomas compatibles\n\n\
             Opciones globales:\n  \
             --lang <código> Seleccionar idioma de salida (en-GB, en-US, fr-FR, de-DE, es-ES, ja-JP)\n  \
             --json          Emitir salida JSON estructurada (status, doctor, locale)\n  \
             --strict        Devolver código de error si la auditoría detecta hallazgos"
        }
        (Locale::EsEs, MessageKey::StatusHeader) => "=== Estado del sistema beonux ===",
        (Locale::EsEs, MessageKey::DoctorHeader) => "=== Diagnóstico de seguridad y hardware beonux ===",
        (Locale::EsEs, MessageKey::LabelKernel) => "Núcleo",
        (Locale::EsEs, MessageKey::LabelVerity) => "dm-verity",
        (Locale::EsEs, MessageKey::LabelAppArmor) => "AppArmor",
        (Locale::EsEs, MessageKey::LabelFirewall) => "Cortafuegos",
        (Locale::EsEs, MessageKey::LabelNts) => "Hora NTS",
        (Locale::EsEs, MessageKey::LabelAmdEpp) => "AMD EPP",
        (Locale::EsEs, MessageKey::StateActive) => "activo",
        (Locale::EsEs, MessageKey::StateInactive) => "inactivo",
        (Locale::EsEs, MessageKey::StateAvailable) => "disponible",
        (Locale::EsEs, MessageKey::StateMissing) => "ausente",
        (Locale::EsEs, MessageKey::StateUnavailable) => "no disponible",
        (Locale::EsEs, MessageKey::StateUnset) => "sin definir",
        (Locale::EsEs, MessageKey::PowerSaver) => "Ahorro",
        (Locale::EsEs, MessageKey::PowerBalanced) => "Equilibrado",
        (Locale::EsEs, MessageKey::PowerPerformance) => "Rendimiento",
        (Locale::EsEs, MessageKey::PowerModeSet) => "Modo de energía: {0} (sugerencia AMD EPP: {1})",
        (Locale::EsEs, MessageKey::PowerModeCurrent) => {
            "Modo de energía: {0} (indica saver | balanced | performance)"
        }
        (Locale::EsEs, MessageKey::SocketsListening) => "{0} en escucha",
        (Locale::EsEs, MessageKey::LocalesHeader) => "Idiomas compatibles con beonux:",
        (Locale::EsEs, MessageKey::LocaleCurrent) => "Idioma activo: {0} ({1})",
        (Locale::EsEs, MessageKey::CommandReady) => {
            "Comando '{0}' listo (se ejecuta en el equipo destino beonux)."
        }
        (Locale::EsEs, MessageKey::ErrDotfilesRepoRequired) => {
            "dotfiles requiere un repositorio: beonux-ctl dotfiles <repositorio>"
        }
        (Locale::EsEs, MessageKey::ErrUnknownCommand) => "comando desconocido: {0}",
        (Locale::EsEs, MessageKey::ErrUnknownPowerMode) => "modo de energía desconocido: {0}",
        (Locale::EsEs, MessageKey::ErrUnknownLocale) => "idioma no compatible: {0}",
        (Locale::EsEs, MessageKey::ErrMissingOptionValue) => "falta un valor para la opción: {0}",
        (Locale::EsEs, MessageKey::ErrDoctorStrictFailed) => {
            "la auditoría estricta de seguridad falló con {0} hallazgo(s)"
        }

        // ---- ja-JP (Japanese) ----
        (Locale::JaJp, MessageKey::HelpHeader) => {
            "beonux-ctl {0} - イミュータブルワークステーション beonux 制御ツール"
        }
        (Locale::JaJp, MessageKey::HelpUsage) => {
            "使い方:\n  \
             beonux-ctl status [--json]            OS メタデータ・整合性・ハードウェア状態を表示\n  \
             beonux-ctl doctor [--json] [--strict] 待機ソケット・sudo-rs・ツールを監査\n  \
             beonux-ctl check-update               GitHub Releases のアトミック A/B 更新を確認\n  \
             beonux-ctl update                     systemd-sysupdate でアトミック A/B 更新を適用\n  \
             beonux-ctl dotfiles <リポジトリ>       chezmoi で自身の dotfiles を適用\n  \
             beonux-ctl power-mode [モード]         電源モードを表示または設定 (saver|balanced|performance)\n  \
             beonux-ctl locale [list]              現在のロケールまたは対応ロケール一覧を表示\n\n\
             共通オプション:\n  \
             --lang <コード> 表示ロケールを上書き (en-GB, en-US, fr-FR, de-DE, es-ES, ja-JP)\n  \
             --json          構造化 JSON を出力 (status, doctor, locale)\n  \
             --strict        監査で問題が検出された場合に非ゼロ終了コードを返す"
        }
        (Locale::JaJp, MessageKey::StatusHeader) => "=== beonux システム状態 ===",
        (Locale::JaJp, MessageKey::DoctorHeader) => "=== beonux セキュリティ・ハードウェア診断 ===",
        (Locale::JaJp, MessageKey::LabelKernel) => "カーネル",
        (Locale::JaJp, MessageKey::LabelVerity) => "dm-verity",
        (Locale::JaJp, MessageKey::LabelAppArmor) => "AppArmor",
        (Locale::JaJp, MessageKey::LabelFirewall) => "ファイアウォール",
        (Locale::JaJp, MessageKey::LabelNts) => "NTS 時刻同期",
        (Locale::JaJp, MessageKey::LabelAmdEpp) => "AMD EPP",
        (Locale::JaJp, MessageKey::StateActive) => "有効",
        (Locale::JaJp, MessageKey::StateInactive) => "無効",
        (Locale::JaJp, MessageKey::StateAvailable) => "利用可能",
        (Locale::JaJp, MessageKey::StateMissing) => "未検出",
        (Locale::JaJp, MessageKey::StateUnavailable) => "利用不可",
        (Locale::JaJp, MessageKey::StateUnset) => "未設定",
        (Locale::JaJp, MessageKey::PowerSaver) => "省電力",
        (Locale::JaJp, MessageKey::PowerBalanced) => "バランス",
        (Locale::JaJp, MessageKey::PowerPerformance) => "パフォーマンス",
        (Locale::JaJp, MessageKey::PowerModeSet) => "電源モード: {0} (AMD EPP ヒント: {1})",
        (Locale::JaJp, MessageKey::PowerModeCurrent) => {
            "電源モード: {0} (saver | balanced | performance を指定)"
        }
        (Locale::JaJp, MessageKey::SocketsListening) => "待機中 {0} 件",
        (Locale::JaJp, MessageKey::LocalesHeader) => "beonux 対応ロケール:",
        (Locale::JaJp, MessageKey::LocaleCurrent) => "現在のロケール: {0} ({1})",
        (Locale::JaJp, MessageKey::CommandReady) => {
            "コマンド '{0}' の準備完了 (beonux 対象ホスト上で実行されます)。"
        }
        (Locale::JaJp, MessageKey::ErrDotfilesRepoRequired) => {
            "dotfiles にはリポジトリ引数が必要です: beonux-ctl dotfiles <リポジトリ>"
        }
        (Locale::JaJp, MessageKey::ErrUnknownCommand) => "不明なコマンドです: {0}",
        (Locale::JaJp, MessageKey::ErrUnknownPowerMode) => "不明な電源モードです: {0}",
        (Locale::JaJp, MessageKey::ErrUnknownLocale) => "未対応のロケールです: {0}",
        (Locale::JaJp, MessageKey::ErrMissingOptionValue) => "オプションの値がありません: {0}",
        (Locale::JaJp, MessageKey::ErrDoctorStrictFailed) => {
            "厳格セキュリティ監査が {0} 件の検出事項により失敗しました"
        }
    }
}

/// Format a localized message template by replacing positional placeholders
/// `{0}`, `{1}`, ... with the supplied arguments.
///
/// # Examples
///
/// ```
/// use beonux_ctl::i18n::{format_message, Locale, MessageKey};
///
/// let msg = format_message(Locale::FrFr, MessageKey::PowerModeSet, &["Équilibré", "balance_performance"]);
/// assert_eq!(msg, "Mode d'énergie : Équilibré (indicateur AMD EPP : balance_performance)");
/// ```
pub fn format_message(locale: Locale, key: MessageKey, args: &[&str]) -> String {
    let mut rendered = translate(locale, key).to_string();
    for (idx, value) in args.iter().enumerate() {
        let token = format!("{{{idx}}}");
        rendered = rendered.replace(&token, value);
    }
    rendered
}

/// Extract sorted, deduplicated placeholder indices (e.g. `0`, `1`) from a
/// message template for localization accuracy tests.
pub fn extract_placeholders(template: &str) -> Vec<usize> {
    let mut indices = Vec::new();
    let bytes = template.as_bytes();
    let mut i = 0;
    while i < bytes.len() {
        if bytes[i] == b'{' {
            let start = i + 1;
            let mut end = start;
            while end < bytes.len() && bytes[end].is_ascii_digit() {
                end += 1;
            }
            if end > start && end < bytes.len() && bytes[end] == b'}' {
                if let Ok(n) = template[start..end].parse::<usize>() {
                    if !indices.contains(&n) {
                        indices.push(n);
                    }
                }
                i = end + 1;
                continue;
            }
        }
        i += 1;
    }
    indices.sort_unstable();
    indices
}
