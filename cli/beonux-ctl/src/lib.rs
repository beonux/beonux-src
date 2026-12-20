//! Zero-dependency, memory-safe control plane library for `beonux` immutable
//! Linux workstations.
//!
//! `beonux-ctl` enforces `#![forbid(unsafe_code)]`, `#![deny(clippy::all)]`,
//! and `#![deny(missing_docs)]`. It provides:
//! - AMD P-State EPP power profile selection ([`PowerMode`])
//! - Strict `os-release`, `SHA256SUMS`, installer image, and `sysupdate.d` parsers
//! - Numeric dotted version ordering ([`compare_versions`])
//! - First-boot administrator account name derivation and validation
//! - Fail-safe A/B boot slot rollback state machine ([`BootState`])
//! - Embedded 6-locale internationalization ([`i18n`])
//! - Structured JSON observability for `status` and `doctor`
//!
//! # Examples
//!
//! ```
//! use beonux_ctl::{compare_versions, parse_os_release, PowerMode};
//! use std::cmp::Ordering;
//!
//! assert_eq!(PowerMode::Saver.next(), PowerMode::Balanced);
//! assert_eq!(compare_versions("0.0.999", "0.1.0").unwrap(), Ordering::Less);
//! let meta = parse_os_release("ID=beonux\nIMAGE_VERSION=\"0.0.1\"\n");
//! assert_eq!(meta.get("ID").map(String::as_str), Some("beonux"));
//! ```

#![forbid(unsafe_code)]
#![deny(clippy::all)]
#![deny(missing_docs)]
#![deny(rustdoc::broken_intra_doc_links)]

pub mod i18n;

use crate::i18n::{format_message, translate, Locale, MessageKey};
use std::cmp::Ordering;
use std::collections::BTreeMap;
use std::fs;
use std::io::Write;
use std::path::Path;
use std::process::Command as ProcCommand;

/// Supported AMD P-State EPP / system power profiles.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum PowerMode {
    /// Minimum power draw (`power` EPP hint).
    Saver,
    /// Balanced responsiveness and efficiency (`balance_performance` EPP hint).
    Balanced,
    /// Peak frequency and throughput (`performance` EPP hint).
    Performance,
}

impl PowerMode {
    /// Parse a power mode name (case-insensitive).
    pub fn parse(input: &str) -> Option<Self> {
        match input.trim().to_ascii_lowercase().as_str() {
            "saver" | "power-saver" | "powersave" => Some(Self::Saver),
            "balanced" | "balance_performance" => Some(Self::Balanced),
            "performance" | "perf" => Some(Self::Performance),
            _ => None,
        }
    }

    /// Cycle to the next mode: `Saver -> Balanced -> Performance -> Saver`.
    pub const fn next(self) -> Self {
        match self {
            Self::Saver => Self::Balanced,
            Self::Balanced => Self::Performance,
            Self::Performance => Self::Saver,
        }
    }

    /// Return the corresponding AMD P-State EPP kernel hint.
    pub const fn epp_hint(self) -> &'static str {
        match self {
            Self::Saver => "power",
            Self::Balanced => "balance_performance",
            Self::Performance => "performance",
        }
    }

    /// Return the default English display label for the shell UI.
    pub const fn label(self) -> &'static str {
        self.localized_label(Locale::EnGb)
    }

    /// Return the localized display label for `locale`.
    pub const fn localized_label(self, locale: Locale) -> &'static str {
        match self {
            Self::Saver => translate(locale, MessageKey::PowerSaver),
            Self::Balanced => translate(locale, MessageKey::PowerBalanced),
            Self::Performance => translate(locale, MessageKey::PowerPerformance),
        }
    }
}

/// Parse `/usr/lib/os-release` key-value content safely, ignoring comments,
/// blank lines, malformed lines, and non-identifier keys.
pub fn parse_os_release(input: &str) -> BTreeMap<String, String> {
    let mut map = BTreeMap::new();
    for raw_line in input.lines() {
        let line = raw_line.trim();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        let Some((key, val)) = line.split_once('=') else {
            continue;
        };
        let key = key.trim();
        if key.is_empty() || !key.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'_') {
            continue;
        }
        let cleaned = strip_matching_quotes(val.trim());
        map.insert(key.to_string(), cleaned.to_string());
    }
    map
}

fn strip_matching_quotes(s: &str) -> &str {
    let bytes = s.as_bytes();
    if bytes.len() >= 2
        && ((bytes[0] == b'"' && bytes[bytes.len() - 1] == b'"')
            || (bytes[0] == b'\'' && bytes[bytes.len() - 1] == b'\''))
    {
        &s[1..s.len() - 1]
    } else {
        s
    }
}

/// A validated entry from a `systemd-sysupdate` `SHA256SUMS` manifest.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ChecksumEntry {
    /// Lowercase 64-character hexadecimal SHA-256 digest.
    pub sha256: String,
    /// Validated single-component filename (no slashes, `..`, or control bytes).
    pub filename: String,
}

/// Parse and strictly validate a `SHA256SUMS` OTA manifest.
///
/// Rejects invalid hex digests, path traversal (`..`), directory separators,
/// extra whitespace tokens, and ASCII control characters.
pub fn parse_sha256sums(input: &str) -> Result<Vec<ChecksumEntry>, String> {
    parse_sha256sums_inner(input, false)
}

/// Select the full disk image entry matching `profile` from a `SHA256SUMS`
/// manifest, safely normalizing a single leading `./` emitted by `sha256sum`.
///
/// Rejects split `/usr` artifacts (`*.usr.raw.zst`, `*.usr-verity*.raw.zst`),
/// path traversal, and malformed digests.
pub fn select_installer_image(input: &str, profile: &str) -> Result<ChecksumEntry, String> {
    let prefix = format!("{profile}_");
    let entries = parse_sha256sums_inner(input, true)?;
    entries
        .into_iter()
        .find(|e| {
            e.filename.starts_with(&prefix)
                && e.filename.ends_with(".raw.zst")
                && !e.filename.contains(".usr")
        })
        .ok_or_else(|| format!("no full disk image found for profile: {profile}"))
}

fn parse_sha256sums_inner(
    input: &str,
    allow_leading_dot_slash: bool,
) -> Result<Vec<ChecksumEntry>, String> {
    let mut entries = Vec::new();
    for (idx, raw_line) in input.lines().enumerate() {
        let line = raw_line.trim();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        let mut parts = line.split_whitespace();
        let digest = parts
            .next()
            .expect("non-empty trimmed line always yields a token");
        let Some(raw_name) = parts.next() else {
            return Err(format!("line {}: missing filename", idx + 1));
        };
        if parts.next().is_some() {
            return Err(format!("line {}: unexpected extra tokens", idx + 1));
        }
        if digest.len() != 64 || !digest.bytes().all(|b| b.is_ascii_hexdigit()) {
            return Err(format!("line {}: invalid sha256 digest", idx + 1));
        }
        let without_star = raw_name.strip_prefix('*').unwrap_or(raw_name);
        let filename = if allow_leading_dot_slash {
            without_star.strip_prefix("./").unwrap_or(without_star)
        } else {
            without_star
        };
        if filename.is_empty()
            || filename.contains('/')
            || filename.contains('\\')
            || filename.contains("..")
            || filename.bytes().any(|b| b.is_ascii_control())
        {
            return Err(format!("line {}: unsafe filename", idx + 1));
        }
        entries.push(ChecksumEntry {
            sha256: digest.to_ascii_lowercase(),
            filename: filename.to_string(),
        });
    }
    Ok(entries)
}

/// Compare two dotted numeric version strings (e.g. `0.0.999` vs `0.1.0`)
/// using numeric segment ordering matching `systemd-sysupdate` / `strverscmp`.
pub fn compare_versions(a: &str, b: &str) -> Result<Ordering, String> {
    let parse = |s: &str| -> Result<Vec<u64>, String> {
        let trimmed = s.strip_prefix('v').unwrap_or(s);
        if trimmed.is_empty() {
            return Err("empty version string".to_string());
        }
        trimmed
            .split('.')
            .map(|part| {
                part.parse::<u64>()
                    .map_err(|_| format!("invalid numeric version segment: {part}"))
            })
            .collect()
    };

    let va = parse(a)?;
    let vb = parse(b)?;
    let max_len = va.len().max(vb.len());
    for i in 0..max_len {
        let pa = va.get(i).copied().unwrap_or(0);
        let pb = vb.get(i).copied().unwrap_or(0);
        match pa.cmp(&pb) {
            Ordering::Equal => continue,
            non_eq => return Ok(non_eq),
        }
    }
    Ok(Ordering::Equal)
}

/// Derive a default POSIX account name from a person's display name:
/// lower-case first word, basic Latin accents folded, ASCII alphanumerics only.
pub fn derive_account_name(full_name: &str) -> String {
    let mut word = String::new();
    for ch in full_name.chars() {
        let folded = fold_latin_char(ch);
        if folded.is_ascii_alphanumeric() {
            word.push(folded.to_ascii_lowercase());
        } else if ch.is_whitespace() && !word.is_empty() {
            break;
        }
    }
    word.truncate(32);
    word
}

fn fold_latin_char(ch: char) -> char {
    match ch {
        'à' | 'á' | 'â' | 'ã' | 'ä' | 'å' | 'À' | 'Á' | 'Â' | 'Ã' | 'Ä' | 'Å' => 'a',
        'ç' | 'Ç' => 'c',
        'è' | 'é' | 'ê' | 'ë' | 'È' | 'É' | 'Ê' | 'Ë' => 'e',
        'ì' | 'í' | 'î' | 'ï' | 'Ì' | 'Í' | 'Î' | 'Ï' => 'i',
        'ñ' | 'Ñ' => 'n',
        'ò' | 'ó' | 'ô' | 'õ' | 'ö' | 'ø' | 'Ò' | 'Ó' | 'Ô' | 'Õ' | 'Ö' | 'Ø' => 'o',
        'ù' | 'ú' | 'û' | 'ü' | 'Ù' | 'Ú' | 'Û' | 'Ü' => 'u',
        'ý' | 'ÿ' | 'Ý' => 'y',
        other => other,
    }
}

/// Validate a POSIX account name (`^[a-z][a-z0-9_-]{0,31}$`), preventing
/// `/etc/passwd` delimiter injection and invalid characters.
pub fn valid_account_name(name: &str) -> bool {
    let bytes = name.as_bytes();
    if bytes.is_empty() || bytes.len() > 32 {
        return false;
    }
    if !bytes[0].is_ascii_lowercase() {
        return false;
    }
    bytes[1..]
        .iter()
        .all(|b| b.is_ascii_lowercase() || b.is_ascii_digit() || *b == b'_' || *b == b'-')
}

/// Parsed `systemd-sysupdate` transfer definition.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SysupdateTransfer {
    /// Source `MatchPattern` value.
    pub source_pattern: String,
    /// Target `Type` (`regular-file` or `partition`).
    pub target_type: String,
    /// Optional `MatchPartitionType` when targeting GPT partitions.
    pub partition_type: Option<String>,
    /// Maximum A/B instances retained (`InstancesMax`).
    pub instances_max: u32,
}

/// Parse and validate a `systemd-sysupdate` `.transfer` INI definition.
pub fn parse_sysupdate_transfer(input: &str) -> Result<SysupdateTransfer, String> {
    let mut section = "";
    let mut source_pattern = None;
    let mut target_type = None;
    let mut partition_type = None;
    let mut instances_max = None;

    for raw in input.lines() {
        let line = raw.trim();
        if line.is_empty() || line.starts_with('#') || line.starts_with(';') {
            continue;
        }
        if line.starts_with('[') && line.ends_with(']') {
            section = &line[1..line.len() - 1];
            continue;
        }
        let Some((key, val)) = line.split_once('=') else {
            return Err(format!("malformed transfer line: {line}"));
        };
        let key = key.trim();
        let val = val.trim();
        match (section, key) {
            ("Source", "MatchPattern") => source_pattern = Some(val.to_string()),
            ("Target", "Type") => target_type = Some(val.to_string()),
            ("Target", "MatchPartitionType") => partition_type = Some(val.to_string()),
            ("Target", "InstancesMax") => {
                let parsed = val
                    .parse::<u32>()
                    .map_err(|_| format!("invalid InstancesMax: {val}"))?;
                instances_max = Some(parsed);
            }
            _ => {}
        }
    }

    let source_pattern =
        source_pattern.ok_or_else(|| "missing [Source] MatchPattern".to_string())?;
    let target_type = target_type.ok_or_else(|| "missing [Target] Type".to_string())?;
    let instances_max = instances_max.ok_or_else(|| "missing [Target] InstancesMax".to_string())?;
    if instances_max < 2 {
        return Err("InstancesMax must be >= 2 for A/B rollback".to_string());
    }
    if target_type == "partition" && partition_type.is_none() {
        return Err("partition transfer requires MatchPartitionType".to_string());
    }

    Ok(SysupdateTransfer {
        source_pattern,
        target_type,
        partition_type,
        instances_max,
    })
}

/// Active A/B immutable `/usr` partition slot.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum BootSlot {
    /// Primary slot A.
    SlotA,
    /// Secondary slot B.
    SlotB,
}

impl BootSlot {
    /// Return the alternate idle slot.
    pub const fn other(self) -> Self {
        match self {
            Self::SlotA => Self::SlotB,
            Self::SlotB => Self::SlotA,
        }
    }
}

/// Observed boot health signals checked by `beonux-health.service`.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct BootHealth {
    /// Whether `greetd.service` is active.
    pub greetd_active: bool,
    /// Number of failed systemd units (`0` required).
    pub failed_units: u32,
    /// Whether `niri` and `beonux-shell` payloads are present and healthy.
    pub shell_ready: bool,
}

impl BootHealth {
    /// Return `true` only when every health invariant passes.
    pub const fn is_healthy(self) -> bool {
        self.greetd_active && self.failed_units == 0 && self.shell_ready
    }
}

/// Fail-safe A/B boot-counting state machine (mirrors `proofs/BeonuxProofs/Security.lean`).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct BootState {
    /// Currently booted slot.
    pub active: BootSlot,
    /// Last known-good blessed slot.
    pub blessed: BootSlot,
    /// Remaining boot attempts for an unblessed candidate slot.
    pub tries_left: u8,
}

impl BootState {
    /// Stage an atomic A/B update into the idle slot with `tries` boot attempts.
    pub const fn stage_update(self, tries: u8) -> Self {
        Self {
            active: self.blessed.other(),
            blessed: self.blessed,
            tries_left: tries,
        }
    }

    /// Apply `beonux-health.service` verification to the current boot state.
    ///
    /// - If healthy, the active slot is blessed and `tries_left` resets to `0`.
    /// - If unhealthy and `tries_left > 1`, decrements `tries_left` without blessing.
    /// - If unhealthy and `tries_left <= 1`, rolls back deterministically to `blessed`.
    pub const fn step_boot(self, health: BootHealth) -> Self {
        if health.is_healthy() {
            Self {
                active: self.active,
                blessed: self.active,
                tries_left: 0,
            }
        } else if self.tries_left > 1 {
            Self {
                active: self.active,
                blessed: self.blessed,
                tries_left: self.tries_left - 1,
            }
        } else {
            Self {
                active: self.blessed,
                blessed: self.blessed,
                tries_left: 0,
            }
        }
    }
}

/// Parsed CLI subcommand.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum Command {
    /// Show OS metadata, integrity, and hardware state.
    Status,
    /// Audit listening sockets, `sudo-rs`, `mise`, `chezmoi`, and XDG defaults.
    Doctor,
    /// Check GitHub Releases for atomic A/B updates.
    CheckUpdate,
    /// Apply an atomic A/B update via `systemd-sysupdate`.
    Update,
    /// Opt-in personal dotfiles synchronization via `chezmoi`.
    Dotfiles(String),
    /// Show or set the system power mode.
    PowerMode(Option<PowerMode>),
    /// Show active locale or list all supported locales (`list == true`).
    Locale {
        /// Whether to list every supported locale.
        list: bool,
    },
    /// Print crate version.
    Version,
    /// Print usage help.
    Help,
}

/// Parsed CLI invocation including global flags.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct CliOptions {
    /// Selected subcommand.
    pub command: Command,
    /// Effective display locale.
    pub locale: Locale,
    /// Whether structured JSON output was requested.
    pub json: bool,
    /// Whether strict audit exit codes were requested.
    pub strict: bool,
}

impl Command {
    /// Parse CLI arguments using the default `en-GB` locale.
    pub fn parse<I, S>(args: I) -> Result<Self, String>
    where
        I: IntoIterator<Item = S>,
        S: AsRef<str>,
    {
        CliOptions::parse(args, Locale::EnGb).map(|o| o.command)
    }
}

impl CliOptions {
    /// Parse CLI arguments, supporting global flags (`--lang`, `--json`, `--strict`)
    /// before or after the subcommand.
    pub fn parse<I, S>(args: I, default_locale: Locale) -> Result<Self, String>
    where
        I: IntoIterator<Item = S>,
        S: AsRef<str>,
    {
        let raw: Vec<String> = args
            .into_iter()
            .skip(1)
            .map(|s| s.as_ref().to_string())
            .collect();
        Self::parse_owned(&raw, default_locale)
    }

    fn parse_owned(raw: &[String], default_locale: Locale) -> Result<Self, String> {
        let mut locale = default_locale;
        let mut json = false;
        let mut strict = false;
        let mut positional = Vec::new();

        let mut i = 0;
        while i < raw.len() {
            let arg = raw[i].as_str();
            if arg == "--json" {
                json = true;
            } else if arg == "--strict" {
                strict = true;
            } else if arg == "--lang" {
                i += 1;
                let Some(val) = raw.get(i) else {
                    return Err(format_message(
                        locale,
                        MessageKey::ErrMissingOptionValue,
                        &["--lang"],
                    ));
                };
                locale = Locale::parse(val)
                    .ok_or_else(|| format_message(locale, MessageKey::ErrUnknownLocale, &[val]))?;
            } else if let Some(val) = arg.strip_prefix("--lang=") {
                locale = Locale::parse(val)
                    .ok_or_else(|| format_message(locale, MessageKey::ErrUnknownLocale, &[val]))?;
            } else {
                positional.push(arg);
            }
            i += 1;
        }

        let Some(&cmd) = positional.first() else {
            return Ok(Self {
                command: Command::Help,
                locale,
                json,
                strict,
            });
        };

        let command = match cmd {
            "status" => Command::Status,
            "doctor" => Command::Doctor,
            "check-update" => Command::CheckUpdate,
            "update" => Command::Update,
            "dotfiles" => match positional.get(1) {
                Some(&repo) if !repo.trim().is_empty() => Command::Dotfiles(repo.to_string()),
                _ => {
                    return Err(translate(locale, MessageKey::ErrDotfilesRepoRequired).to_string());
                }
            },
            "power-mode" => match positional.get(1) {
                None => Command::PowerMode(None),
                Some(&mode) => PowerMode::parse(mode)
                    .map(|pm| Command::PowerMode(Some(pm)))
                    .ok_or_else(|| {
                        format_message(locale, MessageKey::ErrUnknownPowerMode, &[mode])
                    })?,
            },
            "locale" => {
                let list = matches!(positional.get(1).copied(), Some("list" | "--list"));
                Command::Locale { list }
            }
            "-V" | "--version" | "version" => Command::Version,
            "-h" | "--help" | "help" => Command::Help,
            other => {
                return Err(format_message(
                    locale,
                    MessageKey::ErrUnknownCommand,
                    &[other],
                ));
            }
        };

        Ok(Self {
            command,
            locale,
            json,
            strict,
        })
    }
}

/// Machine-readable snapshot returned by `beonux-ctl status`.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct StatusSnapshot {
    /// Human-readable OS name from `os-release`.
    pub pretty_name: String,
    /// Image identifier (`IMAGE_ID`).
    pub image_id: String,
    /// Image version (`IMAGE_VERSION`).
    pub image_version: String,
    /// Running kernel release (`uname -r`).
    pub kernel: String,
    /// Whether `dm-verity` protects `/usr`.
    pub dm_verity_active: bool,
    /// AppArmor status string.
    pub apparmor: String,
    /// Whether `nftables` is active.
    pub firewall_active: bool,
    /// Whether `ntpd-rs` is active.
    pub nts_active: bool,
    /// CPU frequency scaling driver (`amd-pstate-epp`, etc.).
    pub amd_epp: String,
    /// Active CLI display locale.
    pub locale: Locale,
}

impl StatusSnapshot {
    /// Serialize the status snapshot to deterministic, escaped JSON.
    pub fn to_json(&self) -> String {
        format!(
            "{{\"schema\":\"beonux.status.v1\",\"locale\":\"{}\",\"pretty_name\":\"{}\",\"image_id\":\"{}\",\"image_version\":\"{}\",\"kernel\":\"{}\",\"dm_verity_active\":{},\"apparmor\":\"{}\",\"firewall_active\":{},\"nts_active\":{},\"amd_epp\":\"{}\"}}",
            escape_json(self.locale.code()),
            escape_json(&self.pretty_name),
            escape_json(&self.image_id),
            escape_json(&self.image_version),
            escape_json(&self.kernel),
            self.dm_verity_active,
            escape_json(&self.apparmor),
            self.firewall_active,
            self.nts_active,
            escape_json(&self.amd_epp),
        )
    }
}

/// Machine-readable audit snapshot returned by `beonux-ctl doctor`.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct DoctorSnapshot {
    /// `sudo --version` output or `"missing"`.
    pub sudo_version: String,
    /// `mise --version` first line or `"missing"`.
    pub mise_version: String,
    /// Whether `chezmoi` is installed.
    pub chezmoi_available: bool,
    /// Number of listening TCP/UDP sockets (`0` expected on workstation).
    pub listening_sockets: usize,
    /// Default `text/html` XDG handler.
    pub default_browser: String,
    /// Default `inode/directory` XDG handler.
    pub default_files: String,
    /// Active CLI display locale.
    pub locale: Locale,
}

impl DoctorSnapshot {
    /// Count critical security audit findings (open listening sockets or
    /// missing `sudo-rs`).
    pub fn critical_findings(&self) -> usize {
        let mut count = 0;
        if self.listening_sockets > 0 {
            count += 1;
        }
        if !self.sudo_version.contains("sudo-rs") {
            count += 1;
        }
        count
    }

    /// Serialize the doctor snapshot to deterministic, escaped JSON.
    pub fn to_json(&self) -> String {
        format!(
            "{{\"schema\":\"beonux.doctor.v1\",\"locale\":\"{}\",\"sudo\":\"{}\",\"mise\":\"{}\",\"chezmoi_available\":{},\"listening_sockets\":{},\"default_browser\":\"{}\",\"default_files\":\"{}\",\"critical_findings\":{}}}",
            escape_json(self.locale.code()),
            escape_json(&self.sudo_version),
            escape_json(&self.mise_version),
            self.chezmoi_available,
            self.listening_sockets,
            escape_json(&self.default_browser),
            escape_json(&self.default_files),
            self.critical_findings(),
        )
    }
}

/// Escape a string according to RFC 8259 JSON string rules.
pub fn escape_json(input: &str) -> String {
    let mut out = String::with_capacity(input.len());
    for ch in input.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => {
                out.push_str(&format!("\\u{:04x}", c as u32));
            }
            c => out.push(c),
        }
    }
    out
}

/// Abstraction over host OS probes so every CLI path is 100% unit-testable
/// without mutating or depending on the host machine.
pub trait SystemProbe {
    /// Read a text file from the target system.
    fn read_file(&self, path: &str) -> Option<String>;
    /// Check whether a path exists on the target system.
    fn path_exists(&self, path: &str) -> bool;
    /// Run a read-only probe command and return trimmed stdout on exit 0.
    fn cmd_stdout(&self, bin: &str, args: &[&str]) -> Option<String>;
    /// Run a read-only probe command and return `true` on exit 0.
    fn cmd_ok(&self, bin: &str, args: &[&str]) -> bool;
}

/// Production [`SystemProbe`] backed by the live Linux host.
#[derive(Debug, Default, Clone, Copy)]
pub struct HostProbe;

impl SystemProbe for HostProbe {
    fn read_file(&self, path: &str) -> Option<String> {
        fs::read_to_string(path).ok()
    }

    fn path_exists(&self, path: &str) -> bool {
        Path::new(path).exists()
    }

    fn cmd_stdout(&self, bin: &str, args: &[&str]) -> Option<String> {
        ProcCommand::new(bin)
            .args(args)
            .output()
            .ok()
            .filter(|o| o.status.success())
            .map(|o| String::from_utf8_lossy(&o.stdout).trim().to_string())
    }

    fn cmd_ok(&self, bin: &str, args: &[&str]) -> bool {
        ProcCommand::new(bin)
            .args(args)
            .output()
            .map(|o| o.status.success())
            .unwrap_or(false)
    }
}

/// Gather a [`StatusSnapshot`] using `probe`.
pub fn collect_status<P: SystemProbe>(probe: &P, locale: Locale) -> StatusSnapshot {
    let content = probe.read_file("/usr/lib/os-release").unwrap_or_default();
    let meta = parse_os_release(&content);
    let pretty_name = meta
        .get("PRETTY_NAME")
        .cloned()
        .unwrap_or_else(|| "beonux".to_string());
    let image_id = meta
        .get("IMAGE_ID")
        .cloned()
        .unwrap_or_else(|| "beonux".to_string());
    let image_version = meta
        .get("IMAGE_VERSION")
        .cloned()
        .unwrap_or_else(|| env!("CARGO_PKG_VERSION").to_string());
    let kernel = probe
        .cmd_stdout("uname", &["-r"])
        .unwrap_or_else(|| "unknown".to_string());
    let dm_verity_active = probe.path_exists("/dev/mapper/usr")
        || probe
            .cmd_stdout("lsblk", &["-o", "NAME,TYPE"])
            .is_some_and(|s| s.contains("verity"));
    let apparmor = probe
        .cmd_stdout("aa-enabled", &[])
        .unwrap_or_else(|| translate(locale, MessageKey::StateUnavailable).to_string());
    let firewall_active = probe.cmd_ok("systemctl", &["is-active", "--quiet", "nftables"]);
    let nts_active = probe.cmd_ok("systemctl", &["is-active", "--quiet", "ntpd-rs"]);
    let amd_epp = probe
        .read_file("/sys/devices/system/cpu/cpu0/cpufreq/scaling_driver")
        .map(|s| s.trim().to_string())
        .unwrap_or_else(|| "n/a".to_string());

    StatusSnapshot {
        pretty_name,
        image_id,
        image_version,
        kernel,
        dm_verity_active,
        apparmor,
        firewall_active,
        nts_active,
        amd_epp,
        locale,
    }
}

/// Gather a [`DoctorSnapshot`] using `probe`.
pub fn collect_doctor<P: SystemProbe>(probe: &P, locale: Locale) -> DoctorSnapshot {
    let missing = translate(locale, MessageKey::StateMissing);
    let unset = translate(locale, MessageKey::StateUnset);

    let sudo_version = probe
        .cmd_stdout("sudo", &["--version"])
        .and_then(|s| s.lines().next().map(str::to_string))
        .unwrap_or_else(|| missing.to_string());
    let mise_version = probe
        .cmd_stdout("mise", &["--version"])
        .and_then(|s| s.lines().next().map(str::to_string))
        .unwrap_or_else(|| missing.to_string());
    let chezmoi_available = probe.cmd_ok("chezmoi", &["--version"]);
    let listening_sockets = probe
        .cmd_stdout("ss", &["-tulnH"])
        .map(|s| s.lines().filter(|l| !l.trim().is_empty()).count())
        .unwrap_or(0);
    let default_browser = probe
        .cmd_stdout("xdg-mime", &["query", "default", "text/html"])
        .unwrap_or_else(|| unset.to_string());
    let default_files = probe
        .cmd_stdout("xdg-mime", &["query", "default", "inode/directory"])
        .unwrap_or_else(|| unset.to_string());

    DoctorSnapshot {
        sudo_version,
        mise_version,
        chezmoi_available,
        listening_sockets,
        default_browser,
        default_files,
        locale,
    }
}

/// Execute the `beonux-ctl` CLI against an arbitrary [`SystemProbe`] and
/// output writers, returning a POSIX exit code (`0` success, `1` failure,
/// `2` invalid CLI invocation).
pub fn execute_cli<I, S, P, W, E>(
    args: I,
    default_locale: Locale,
    probe: &P,
    stdout: &mut W,
    stderr: &mut E,
) -> u8
where
    I: IntoIterator<Item = S>,
    S: AsRef<str>,
    P: SystemProbe,
    W: Write,
    E: Write,
{
    let opts = match CliOptions::parse(args, default_locale) {
        Ok(opts) => opts,
        Err(err) => {
            let _ = writeln!(stderr, "beonux-ctl: {err}");
            return 2;
        }
    };
    let loc = opts.locale;

    match opts.command {
        Command::Version => {
            let _ = writeln!(stdout, "beonux-ctl {}", env!("CARGO_PKG_VERSION"));
            0
        }
        Command::Help => {
            let _ = writeln!(
                stdout,
                "{}\n\n{}",
                format_message(loc, MessageKey::HelpHeader, &[env!("CARGO_PKG_VERSION")]),
                translate(loc, MessageKey::HelpUsage)
            );
            0
        }
        Command::Status => {
            let snap = collect_status(probe, loc);
            if opts.json {
                let _ = writeln!(stdout, "{}", snap.to_json());
            } else {
                let active = translate(loc, MessageKey::StateActive);
                let inactive = translate(loc, MessageKey::StateInactive);
                let _ = writeln!(stdout, "{}", translate(loc, MessageKey::StatusHeader));
                let _ = writeln!(stdout, "PRETTY_NAME=\"{}\"", snap.pretty_name);
                let _ = writeln!(stdout, "IMAGE_ID=\"{}\"", snap.image_id);
                let _ = writeln!(stdout, "IMAGE_VERSION=\"{}\"", snap.image_version);
                let _ = writeln!(
                    stdout,
                    "{}: {}",
                    translate(loc, MessageKey::LabelKernel),
                    snap.kernel
                );
                let _ = writeln!(
                    stdout,
                    "{}: {}",
                    translate(loc, MessageKey::LabelVerity),
                    if snap.dm_verity_active {
                        active
                    } else {
                        inactive
                    }
                );
                let _ = writeln!(
                    stdout,
                    "{}: {}",
                    translate(loc, MessageKey::LabelAppArmor),
                    snap.apparmor
                );
                let _ = writeln!(
                    stdout,
                    "{}: {}",
                    translate(loc, MessageKey::LabelFirewall),
                    if snap.firewall_active {
                        active
                    } else {
                        inactive
                    }
                );
                let _ = writeln!(
                    stdout,
                    "{}: {}",
                    translate(loc, MessageKey::LabelNts),
                    if snap.nts_active { active } else { inactive }
                );
                let _ = writeln!(
                    stdout,
                    "{}: {}",
                    translate(loc, MessageKey::LabelAmdEpp),
                    snap.amd_epp
                );
            }
            0
        }
        Command::Doctor => {
            let snap = collect_doctor(probe, loc);
            if opts.json {
                let _ = writeln!(stdout, "{}", snap.to_json());
            } else {
                let _ = writeln!(stdout, "{}", translate(loc, MessageKey::DoctorHeader));
                let _ = writeln!(stdout, "sudo:      {}", snap.sudo_version);
                let _ = writeln!(stdout, "mise:      {}", snap.mise_version);
                let _ = writeln!(
                    stdout,
                    "chezmoi:   {}",
                    if snap.chezmoi_available {
                        translate(loc, MessageKey::StateAvailable)
                    } else {
                        translate(loc, MessageKey::StateMissing)
                    }
                );
                let count = snap.listening_sockets.to_string();
                let _ = writeln!(
                    stdout,
                    "sockets:   {}",
                    format_message(loc, MessageKey::SocketsListening, &[&count])
                );
                let _ = writeln!(stdout, "browser:   {}", snap.default_browser);
                let _ = writeln!(stdout, "files:     {}", snap.default_files);
            }
            if opts.strict && snap.critical_findings() > 0 {
                let findings = snap.critical_findings().to_string();
                let _ = writeln!(
                    stderr,
                    "beonux-ctl: {}",
                    format_message(loc, MessageKey::ErrDoctorStrictFailed, &[&findings])
                );
                return 1;
            }
            0
        }
        Command::PowerMode(Some(pm)) => {
            let _ = writeln!(
                stdout,
                "{}",
                format_message(
                    loc,
                    MessageKey::PowerModeSet,
                    &[pm.localized_label(loc), pm.epp_hint()],
                )
            );
            0
        }
        Command::PowerMode(None) => {
            let _ = writeln!(
                stdout,
                "{}",
                format_message(
                    loc,
                    MessageKey::PowerModeCurrent,
                    &[PowerMode::Balanced.localized_label(loc)],
                )
            );
            0
        }
        Command::Locale { list } => {
            if opts.json {
                let items: Vec<String> = Locale::ALL
                    .iter()
                    .map(|l| {
                        format!(
                            "{{\"code\":\"{}\",\"posix\":\"{}\",\"native_name\":\"{}\"}}",
                            l.code(),
                            l.posix_locale(),
                            escape_json(l.native_name())
                        )
                    })
                    .collect();
                let _ = writeln!(
                    stdout,
                    "{{\"schema\":\"beonux.locale.v1\",\"active\":\"{}\",\"supported\":[{}]}}",
                    loc.code(),
                    items.join(",")
                );
            } else if list {
                let _ = writeln!(stdout, "{}", translate(loc, MessageKey::LocalesHeader));
                for item in Locale::ALL {
                    let _ = writeln!(
                        stdout,
                        "  {} ({}) - {}",
                        item.code(),
                        item.posix_locale(),
                        item.native_name()
                    );
                }
            } else {
                let _ = writeln!(
                    stdout,
                    "{}",
                    format_message(
                        loc,
                        MessageKey::LocaleCurrent,
                        &[loc.code(), loc.native_name()],
                    )
                );
            }
            0
        }
        Command::CheckUpdate => {
            let _ = writeln!(
                stdout,
                "{}",
                format_message(loc, MessageKey::CommandReady, &["check-update"])
            );
            0
        }
        Command::Update => {
            let _ = writeln!(
                stdout,
                "{}",
                format_message(loc, MessageKey::CommandReady, &["update"])
            );
            0
        }
        Command::Dotfiles(repo) => {
            let label = format!("dotfiles {repo}");
            let _ = writeln!(
                stdout,
                "{}",
                format_message(loc, MessageKey::CommandReady, &[&label])
            );
            0
        }
    }
}

/// Detect the active host locale from process environment variables.
pub fn host_locale_from_env() -> Locale {
    let vars = [
        std::env::var("BEONUX_LANG").ok(),
        std::env::var("LC_ALL").ok(),
        std::env::var("LC_MESSAGES").ok(),
        std::env::var("LANG").ok(),
    ];
    let refs: Vec<Option<&str>> = vars.iter().map(|v| v.as_deref()).collect();
    Locale::from_env_vars(&refs)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::i18n::extract_placeholders;
    use std::collections::HashMap;

    #[derive(Default)]
    struct MockProbe {
        files: HashMap<String, String>,
        paths: Vec<String>,
        cmds: HashMap<(String, Vec<String>), String>,
        ok_cmds: Vec<(String, Vec<String>)>,
    }

    impl SystemProbe for MockProbe {
        fn read_file(&self, path: &str) -> Option<String> {
            self.files.get(path).cloned()
        }

        fn path_exists(&self, path: &str) -> bool {
            self.paths.iter().any(|p| p == path)
        }

        fn cmd_stdout(&self, bin: &str, args: &[&str]) -> Option<String> {
            let key = (
                bin.to_string(),
                args.iter().map(|s| (*s).to_string()).collect(),
            );
            self.cmds.get(&key).cloned()
        }

        fn cmd_ok(&self, bin: &str, args: &[&str]) -> bool {
            let key = (
                bin.to_string(),
                args.iter().map(|s| (*s).to_string()).collect(),
            );
            self.ok_cmds.contains(&key)
        }
    }

    #[test]
    fn power_mode_cycle_parse_and_localization() {
        assert_eq!(PowerMode::parse("saver"), Some(PowerMode::Saver));
        assert_eq!(PowerMode::parse("power-saver"), Some(PowerMode::Saver));
        assert_eq!(PowerMode::parse("Balanced"), Some(PowerMode::Balanced));
        assert_eq!(PowerMode::parse("PERF"), Some(PowerMode::Performance));
        assert_eq!(PowerMode::parse("invalid"), None);

        assert_eq!(PowerMode::Saver.next(), PowerMode::Balanced);
        assert_eq!(PowerMode::Balanced.next(), PowerMode::Performance);
        assert_eq!(PowerMode::Performance.next(), PowerMode::Saver);

        // Cycle period 3 invariant
        for mode in [
            PowerMode::Saver,
            PowerMode::Balanced,
            PowerMode::Performance,
        ] {
            assert_eq!(mode.next().next().next(), mode);
        }

        assert_eq!(PowerMode::Saver.epp_hint(), "power");
        assert_eq!(PowerMode::Balanced.epp_hint(), "balance_performance");
        assert_eq!(PowerMode::Performance.epp_hint(), "performance");

        assert_eq!(PowerMode::Saver.label(), "Saver");
        assert_eq!(PowerMode::Balanced.label(), "Balanced");
        assert_eq!(PowerMode::Performance.label(), "Performance");
        assert_eq!(PowerMode::Saver.localized_label(Locale::FrFr), "Économie");
        assert_eq!(
            PowerMode::Balanced.localized_label(Locale::JaJp),
            "バランス"
        );
        assert_eq!(
            PowerMode::Performance.localized_label(Locale::DeDe),
            "Leistung"
        );
    }

    #[test]
    fn os_release_parsing_handles_quotes_comments_and_invalid_keys() {
        let sample = r#"
# beonux metadata
NAME="beonux"
PRETTY_NAME='beonux'
IMAGE_ID=beonux-znver4
INVALID-KEY=ignored
=missing_key
MALFORMED_LINE
"#;
        let parsed = parse_os_release(sample);
        assert_eq!(parsed.get("NAME").map(String::as_str), Some("beonux"));
        assert_eq!(
            parsed.get("PRETTY_NAME").map(String::as_str),
            Some("beonux")
        );
        assert_eq!(
            parsed.get("IMAGE_ID").map(String::as_str),
            Some("beonux-znver4")
        );
        assert!(!parsed.contains_key("INVALID-KEY"));
        assert_eq!(parsed.len(), 3);
    }

    #[test]
    fn sha256sums_accepts_valid_and_rejects_traversal() {
        let valid_hash = "a".repeat(64);
        let manifest = format!(
            "# comment\n\n{valid_hash}  beonux-znver4_0.1.0.efi\n{valid_hash} *beonux-znver4_0.1.0.usr.raw.zst\n"
        );
        let parsed = parse_sha256sums(&manifest).expect("valid manifest");
        assert_eq!(parsed.len(), 2);
        assert_eq!(parsed[0].filename, "beonux-znver4_0.1.0.efi");
        assert_eq!(parsed[1].filename, "beonux-znver4_0.1.0.usr.raw.zst");

        assert!(parse_sha256sums("deadbeef  short.efi").is_err());
        assert!(parse_sha256sums(&format!("{}  badhex.efi", "g".repeat(64))).is_err());
        assert!(parse_sha256sums(&format!("{valid_hash}  ../escape.efi")).is_err());
        assert!(parse_sha256sums(&format!("{valid_hash}  /etc/passwd")).is_err());
        assert!(parse_sha256sums(&format!("{valid_hash}  sub\\evil.efi")).is_err());
        assert!(parse_sha256sums(&format!("{valid_hash}  \x07bell.efi")).is_err());
        assert!(parse_sha256sums(&format!("{valid_hash}  *")).is_err());
        assert!(parse_sha256sums(&valid_hash).is_err());
        assert!(parse_sha256sums(&format!("{valid_hash}  a.efi extra")).is_err());
    }

    #[test]
    fn installer_image_selection_handles_dot_slash_and_skips_usr_splits() {
        let h = "b".repeat(64);
        let manifest = format!(
            "{h}  ./beonux-znver4_0.0.1.usr.raw.zst\n\
             {h}  ./beonux-znver4_0.0.1.usr-verity.raw.zst\n\
             {h}  ./beonux-znver4_0.0.1.raw.zst\n"
        );
        let picked = select_installer_image(&manifest, "beonux-znver4").expect("found");
        assert_eq!(picked.filename, "beonux-znver4_0.0.1.raw.zst");
        assert!(select_installer_image(&manifest, "beonux-v3").is_err());
        assert!(select_installer_image(&format!("{h}  ./../evil.raw.zst"), "beonux-v3").is_err());
    }

    #[test]
    fn version_rollover_ordering() {
        assert_eq!(compare_versions("0.0.1", "0.0.2").unwrap(), Ordering::Less);
        assert_eq!(
            compare_versions("0.0.999", "0.1.0").unwrap(),
            Ordering::Less
        );
        assert_eq!(
            compare_versions("0.1.0", "0.0.999").unwrap(),
            Ordering::Greater
        );
        assert_eq!(
            compare_versions("0.999.999", "1.0.0").unwrap(),
            Ordering::Less
        );
        assert_eq!(
            compare_versions("v0.0.1", "0.0.1").unwrap(),
            Ordering::Equal
        );
        assert_eq!(compare_versions("1.0", "1.0.0").unwrap(), Ordering::Equal);
        assert!(compare_versions("", "0.0.1").is_err());
        assert!(compare_versions("invalid", "0.0.1").is_err());
    }

    #[test]
    fn account_name_derivation_and_validation() {
        assert_eq!(derive_account_name("Ana Moreno"), "ana");
        assert_eq!(derive_account_name("  Zoë Ångström"), "zoe");
        assert_eq!(derive_account_name("Ångström"), "angstrom");
        assert_eq!(
            derive_account_name("Çédric Île Ñoño Øresund Ülrich Ý"),
            "cedric"
        );
        assert_eq!(derive_account_name("Ñoño"), "nono");
        assert_eq!(derive_account_name("Île"), "ile");
        assert_eq!(derive_account_name("Øresund"), "oresund");
        assert_eq!(derive_account_name("Ülrich"), "ulrich");
        assert_eq!(derive_account_name("Ýmir"), "ymir");

        for good in ["ana", "a1", "jean-luc", "user_01"] {
            assert!(valid_account_name(good), "{good}");
        }
        for bad in ["", "Ana", "1ana", "ana moreno", "root:x", &"a".repeat(33)] {
            assert!(!valid_account_name(bad), "{bad}");
        }
    }

    #[test]
    fn sysupdate_transfer_parser_validates_ab_invariants() {
        let valid = "\
# usr partition transfer
[Transfer]
ProtectVersion=%A

[Source]
Type=url-file
MatchPattern=%M_@v.usr.raw.zst

[Target]
Type=partition
MatchPartitionType=usr
InstancesMax=2
";
        let parsed = parse_sysupdate_transfer(valid).expect("valid transfer");
        assert_eq!(parsed.source_pattern, "%M_@v.usr.raw.zst");
        assert_eq!(parsed.target_type, "partition");
        assert_eq!(parsed.partition_type.as_deref(), Some("usr"));
        assert_eq!(parsed.instances_max, 2);

        assert!(parse_sysupdate_transfer("bad line without equals").is_err());
        assert!(parse_sysupdate_transfer("[Target]\nType=regular-file\nInstancesMax=2\n").is_err());
        assert!(
            parse_sysupdate_transfer("[Source]\nMatchPattern=a\n[Target]\nInstancesMax=2\n")
                .is_err()
        );
        assert!(parse_sysupdate_transfer(
            "[Source]\nMatchPattern=a\n[Target]\nType=regular-file\n"
        )
        .is_err());
        assert!(parse_sysupdate_transfer(
            "[Source]\nMatchPattern=a\n[Target]\nType=regular-file\nInstancesMax=abc\n"
        )
        .is_err());
        assert!(parse_sysupdate_transfer(
            "[Source]\nMatchPattern=a\n[Target]\nType=regular-file\nInstancesMax=1\n"
        )
        .is_err());
        assert!(parse_sysupdate_transfer(
            "[Source]\nMatchPattern=a\n[Target]\nType=partition\nInstancesMax=2\n"
        )
        .is_err());
    }

    #[test]
    fn ab_boot_state_machine_never_blesses_unhealthy_slot() {
        let initial = BootState {
            active: BootSlot::SlotA,
            blessed: BootSlot::SlotA,
            tries_left: 0,
        };
        let staged = initial.stage_update(3);
        assert_eq!(staged.active, BootSlot::SlotB);
        assert_eq!(staged.blessed, BootSlot::SlotA);
        assert_eq!(staged.tries_left, 3);
        assert_eq!(BootSlot::SlotB.other(), BootSlot::SlotA);

        let unhealthy = BootHealth {
            greetd_active: true,
            failed_units: 1,
            shell_ready: true,
        };
        let t2 = staged.step_boot(unhealthy);
        assert_eq!(t2.active, BootSlot::SlotB);
        assert_eq!(t2.blessed, BootSlot::SlotA);
        assert_eq!(t2.tries_left, 2);

        let t1 = t2.step_boot(unhealthy);
        assert_eq!(t1.tries_left, 1);

        let rolled_back = t1.step_boot(unhealthy);
        assert_eq!(rolled_back.active, BootSlot::SlotA);
        assert_eq!(rolled_back.blessed, BootSlot::SlotA);
        assert_eq!(rolled_back.tries_left, 0);

        let healthy = BootHealth {
            greetd_active: true,
            failed_units: 0,
            shell_ready: true,
        };
        let promoted = staged.step_boot(healthy);
        assert_eq!(promoted.active, BootSlot::SlotB);
        assert_eq!(promoted.blessed, BootSlot::SlotB);
        assert_eq!(promoted.tries_left, 0);
    }

    #[test]
    fn localization_100_percent_completeness_and_placeholder_parity() {
        assert_eq!(Locale::ALL.len(), 6);
        assert_eq!(Locale::parse(""), None);
        assert_eq!(Locale::parse("C"), None);
        assert_eq!(Locale::parse("en"), Some(Locale::EnGb));
        assert_eq!(Locale::parse("en_US.UTF-8"), Some(Locale::EnUs));
        assert_eq!(Locale::parse("fr_FR.UTF-8@euro"), Some(Locale::FrFr));
        assert_eq!(Locale::parse("de-DE"), Some(Locale::DeDe));
        assert_eq!(Locale::parse("es_ES"), Some(Locale::EsEs));
        assert_eq!(Locale::parse("ja_JP.UTF-8"), Some(Locale::JaJp));

        assert_eq!(
            Locale::from_env_vars(&[None, Some("C"), Some("fr_FR.UTF-8")]),
            Locale::FrFr
        );
        assert_eq!(Locale::from_env_vars(&[None, Some("POSIX")]), Locale::EnGb);

        for loc in Locale::ALL {
            assert!(!loc.code().is_empty());
            assert!(loc.posix_locale().ends_with(".UTF-8"));
            assert!(!loc.native_name().is_empty());
            assert_eq!(Locale::parse(loc.code()), Some(loc));
            assert_eq!(Locale::parse(loc.posix_locale()), Some(loc));
        }

        for key in MessageKey::ALL {
            let base_placeholders = extract_placeholders(translate(Locale::EnGb, key));
            for loc in Locale::ALL {
                let text = translate(loc, key);
                assert!(
                    !text.trim().is_empty(),
                    "empty translation for {loc:?}/{key:?}"
                );
                assert!(
                    !text.contains("Beonux"),
                    "capitalized product name in {loc:?}/{key:?}: {text}"
                );
                assert_eq!(
                    extract_placeholders(text),
                    base_placeholders,
                    "placeholder mismatch for {loc:?}/{key:?}"
                );
            }
        }
        assert_eq!(
            extract_placeholders("{0} {0} {x} {1} {999999999999999999999999999}"),
            vec![0, 1]
        );
    }

    #[test]
    fn cli_parsing_and_execution_cover_all_commands_and_flags() {
        assert_eq!(Command::parse(["beonux-ctl"]).unwrap(), Command::Help);
        assert_eq!(
            Command::parse(["beonux-ctl", "status"]).unwrap(),
            Command::Status
        );
        assert_eq!(
            Command::parse(["beonux-ctl", "doctor"]).unwrap(),
            Command::Doctor
        );
        assert_eq!(
            Command::parse(["beonux-ctl", "check-update"]).unwrap(),
            Command::CheckUpdate
        );
        assert_eq!(
            Command::parse(["beonux-ctl", "update"]).unwrap(),
            Command::Update
        );
        assert_eq!(
            Command::parse(["beonux-ctl", "dotfiles", "https://example.org/dots"]).unwrap(),
            Command::Dotfiles("https://example.org/dots".to_string())
        );
        assert!(Command::parse(["beonux-ctl", "dotfiles"]).is_err());
        assert_eq!(
            Command::parse(["beonux-ctl", "--version"]).unwrap(),
            Command::Version
        );
        assert_eq!(
            Command::parse(["beonux-ctl", "--help"]).unwrap(),
            Command::Help
        );
        assert_eq!(
            Command::parse(["beonux-ctl", "power-mode"]).unwrap(),
            Command::PowerMode(None)
        );
        assert_eq!(
            Command::parse(["beonux-ctl", "power-mode", "performance"]).unwrap(),
            Command::PowerMode(Some(PowerMode::Performance))
        );
        assert_eq!(
            Command::parse(["beonux-ctl", "locale"]).unwrap(),
            Command::Locale { list: false }
        );
        assert_eq!(
            Command::parse(["beonux-ctl", "locale", "list"]).unwrap(),
            Command::Locale { list: true }
        );
        assert!(Command::parse(["beonux-ctl", "power-mode", "turbo"]).is_err());
        assert!(Command::parse(["beonux-ctl", "bogus"]).is_err());
        assert!(Command::parse(["beonux-ctl", "--lang"]).is_err());
        assert!(Command::parse(["beonux-ctl", "--lang", "xx-ZZ"]).is_err());
        assert!(Command::parse(["beonux-ctl", "--lang=xx-ZZ"]).is_err());

        let mut probe = MockProbe::default();
        probe.files.insert(
            "/usr/lib/os-release".to_string(),
            "PRETTY_NAME=\"beonux\"\nIMAGE_ID=beonux-znver4\nIMAGE_VERSION=0.0.1\n".to_string(),
        );
        probe.files.insert(
            "/sys/devices/system/cpu/cpu0/cpufreq/scaling_driver".to_string(),
            "amd-pstate-epp\n".to_string(),
        );
        probe.paths.push("/dev/mapper/usr".to_string());
        probe
            .cmds
            .insert(("uname".into(), vec!["-r".into()]), "6.19.0-cachyos".into());
        probe
            .cmds
            .insert(("aa-enabled".into(), vec![]), "Yes".into());
        probe.cmds.insert(
            ("sudo".into(), vec!["--version".into()]),
            "sudo-rs 0.2.8".into(),
        );
        probe.cmds.insert(
            ("mise".into(), vec!["--version".into()]),
            "2026.12.0".into(),
        );
        probe
            .cmds
            .insert(("ss".into(), vec!["-tulnH".into()]), "".into());
        probe.cmds.insert(
            (
                "xdg-mime".into(),
                vec!["query".into(), "default".into(), "text/html".into()],
            ),
            "com.google.Chrome.desktop".into(),
        );
        probe.cmds.insert(
            (
                "xdg-mime".into(),
                vec!["query".into(), "default".into(), "inode/directory".into()],
            ),
            "yazi.desktop".into(),
        );
        probe.ok_cmds.push((
            "systemctl".into(),
            vec!["is-active".into(), "--quiet".into(), "nftables".into()],
        ));
        probe.ok_cmds.push((
            "systemctl".into(),
            vec!["is-active".into(), "--quiet".into(), "ntpd-rs".into()],
        ));
        probe
            .ok_cmds
            .push(("chezmoi".into(), vec!["--version".into()]));

        let run = |args: &[&str], p: &MockProbe| -> (u8, String, String) {
            let mut out = Vec::new();
            let mut err = Vec::new();
            let code = execute_cli(args, Locale::EnGb, p, &mut out, &mut err);
            (
                code,
                String::from_utf8(out).unwrap(),
                String::from_utf8(err).unwrap(),
            )
        };

        let (code, out, _) = run(&["beonux-ctl", "version"], &probe);
        assert_eq!(code, 0);
        assert!(out.contains("beonux-ctl 0.0.1"));

        let (code, out, _) = run(&["beonux-ctl", "--lang", "fr-FR", "help"], &probe);
        assert_eq!(code, 0);
        assert!(out.contains("Utilisation"));

        let (code, out, _) = run(&["beonux-ctl", "status"], &probe);
        assert_eq!(code, 0);
        assert!(out.contains("dm-verity: active"));

        let (code, out, _) = run(&["beonux-ctl", "status", "--json"], &probe);
        assert_eq!(code, 0);
        assert!(out.contains("\"schema\":\"beonux.status.v1\""));
        assert!(out.contains("\"dm_verity_active\":true"));

        let empty_probe = MockProbe::default();
        let (code, out, _) = run(&["beonux-ctl", "status"], &empty_probe);
        assert_eq!(code, 0);
        assert!(out.contains("dm-verity: inactive"));

        let (code, out, _) = run(&["beonux-ctl", "doctor", "--strict"], &probe);
        assert_eq!(code, 0);
        assert!(out.contains("0 listening"));

        let (code, out, _) = run(&["beonux-ctl", "doctor", "--json"], &probe);
        assert_eq!(code, 0);
        assert!(out.contains("\"critical_findings\":0"));

        let (code, _, err) = run(&["beonux-ctl", "doctor", "--strict"], &empty_probe);
        assert_eq!(code, 1);
        assert!(err.contains("strict security audit failed"));

        let mut noisy = MockProbe::default();
        noisy.cmds.insert(
            ("ss".into(), vec!["-tulnH".into()]),
            "tcp LISTEN 0.0.0.0:22\n".into(),
        );
        assert_eq!(collect_doctor(&noisy, Locale::EnGb).critical_findings(), 2);

        let (code, out, _) = run(
            &["beonux-ctl", "--lang=ja-JP", "power-mode", "saver"],
            &probe,
        );
        assert_eq!(code, 0);
        assert!(out.contains("省電力"));

        let (code, out, _) = run(&["beonux-ctl", "power-mode"], &probe);
        assert_eq!(code, 0);
        assert!(out.contains("Balanced"));

        let (code, out, _) = run(&["beonux-ctl", "locale"], &probe);
        assert_eq!(code, 0);
        assert!(out.contains("en-GB"));

        let (code, out, _) = run(&["beonux-ctl", "locale", "list"], &probe);
        assert_eq!(code, 0);
        assert!(out.contains("ja-JP"));

        let (code, out, _) = run(&["beonux-ctl", "locale", "--json"], &probe);
        assert_eq!(code, 0);
        assert!(out.contains("\"schema\":\"beonux.locale.v1\""));

        let (code, out, _) = run(&["beonux-ctl", "check-update"], &probe);
        assert_eq!(code, 0);
        assert!(out.contains("check-update"));

        let (code, out, _) = run(&["beonux-ctl", "update"], &probe);
        assert_eq!(code, 0);
        assert!(out.contains("update"));

        let (code, out, _) = run(&["beonux-ctl", "dotfiles", "user/repo"], &probe);
        assert_eq!(code, 0);
        assert!(out.contains("dotfiles user/repo"));

        let (code, _, err) = run(&["beonux-ctl", "nope"], &probe);
        assert_eq!(code, 2);
        assert!(err.contains("unknown command"));

        assert_eq!(
            escape_json("a\"b\\c\nd\re\tf\x01"),
            "a\\\"b\\\\c\\nd\\re\\tf\\u0001"
        );

        let mut lsblk_probe = MockProbe::default();
        lsblk_probe.cmds.insert(
            ("lsblk".into(), vec!["-o".into(), "NAME,TYPE".into()]),
            "usr verity\n".into(),
        );
        assert!(collect_status(&lsblk_probe, Locale::EnGb).dm_verity_active);

        // Exercise HostProbe read-only methods safely
        let host = HostProbe;
        let _ = host.read_file("/nonexistent-beonux-path");
        assert!(!host.path_exists("/nonexistent-beonux-path"));
        assert!(host.cmd_stdout("uname", &["-s"]).is_some());
        assert!(host.cmd_ok("uname", &["-s"]));
        assert!(!host.cmd_ok("nonexistent-beonux-bin", &[]));
        let _ = host_locale_from_env();
        assert!(compare_versions("0.0.1", "invalid").is_err());
    }
}
