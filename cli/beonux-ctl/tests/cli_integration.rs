//! Black-box integration tests exercising the compiled `beonux-ctl` binary
//! across subcommands, flags, exit codes, and all six supported locales.

use std::process::Command;

fn bin() -> &'static str {
    env!("CARGO_BIN_EXE_beonux-ctl")
}

#[test]
fn binary_version_help_and_error_exit_codes() {
    let out = Command::new(bin()).arg("--version").output().unwrap();
    assert!(out.status.success());
    assert!(String::from_utf8_lossy(&out.stdout).contains("beonux-ctl 0.0.1"));

    let out = Command::new(bin()).arg("--help").output().unwrap();
    assert!(out.status.success());
    assert!(String::from_utf8_lossy(&out.stdout).contains("Usage:"));

    let out = Command::new(bin()).arg("unknown-cmd").output().unwrap();
    assert_eq!(out.status.code(), Some(2));
}

#[test]
fn binary_json_observability_and_all_locales() {
    for (lang, expected_token) in [
        ("en-GB", "Supported beonux locales:"),
        ("en-US", "Supported beonux locales:"),
        ("fr-FR", "Langues prises en charge par beonux"),
        ("de-DE", "Unterstützte beonux-Sprachen"),
        ("es-ES", "Idiomas compatibles con beonux"),
        ("ja-JP", "beonux 対応ロケール"),
    ] {
        let out = Command::new(bin())
            .args(["--lang", lang, "locale", "list"])
            .output()
            .unwrap();
        assert!(out.status.success(), "failed for {lang}");
        let stdout = String::from_utf8_lossy(&out.stdout);
        assert!(
            stdout.contains(expected_token),
            "locale {lang} output missing {expected_token:?}: {stdout}"
        );
    }

    let out = Command::new(bin())
        .args(["status", "--json"])
        .output()
        .unwrap();
    assert!(out.status.success());
    let stdout = String::from_utf8_lossy(&out.stdout);
    assert!(stdout.contains("\"schema\":\"beonux.status.v1\""));

    let out = Command::new(bin())
        .args(["doctor", "--json"])
        .output()
        .unwrap();
    assert!(out.status.success());
    let stdout = String::from_utf8_lossy(&out.stdout);
    assert!(stdout.contains("\"schema\":\"beonux.doctor.v1\""));
}
