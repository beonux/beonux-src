//! Zero-dependency performance benchmark harness covering 100% of `beonux-ctl`
//! features and control-plane operations.

#![forbid(unsafe_code)]
#![deny(clippy::all)]
#![deny(missing_docs)]

use beonux_ctl::i18n::{format_message, translate, Locale, MessageKey};
use beonux_ctl::{
    compare_versions, derive_account_name, escape_json, parse_os_release, parse_sha256sums,
    parse_sysupdate_transfer, select_installer_image, valid_account_name, BootHealth, BootSlot,
    BootState, CliOptions, DoctorSnapshot, PowerMode, StatusSnapshot,
};
use std::hint::black_box;
use std::time::Instant;

fn bench<F: FnMut()>(name: &str, iterations: u64, mut f: F) {
    // Warm-up
    for _ in 0..(iterations / 10).max(1) {
        f();
    }
    let start = Instant::now();
    for _ in 0..iterations {
        f();
    }
    let elapsed = start.elapsed();
    let ns_per_op = elapsed.as_nanos() as f64 / iterations as f64;
    let ops_per_sec = if elapsed.as_secs_f64() > 0.0 {
        iterations as f64 / elapsed.as_secs_f64()
    } else {
        0.0
    };
    println!("  {name:<36} {ns_per_op:>10.1} ns/op  ({ops_per_sec:>12.0} ops/s)");
}

fn main() {
    println!("=== beonux-ctl Native Rust Benchmarks (100% Feature Coverage) ===");

    let os_release = "\
NAME=\"beonux\"\n\
PRETTY_NAME=\"beonux\"\n\
ID=beonux\n\
ID_LIKE=arch\n\
VERSION_ID=\"0.0.1\"\n\
IMAGE_ID=\"beonux-znver4\"\n\
IMAGE_VERSION=\"0.0.1\"\n";

    let digest = "0123456789abcdef".repeat(4);
    let sha_manifest = format!(
        "{digest}  beonux-znver4_0.0.1.efi\n\
         {digest}  beonux-znver4_0.0.1.usr.raw.zst\n\
         {digest}  beonux-znver4_0.0.1.usr-verity.raw.zst\n\
         {digest}  beonux-znver4_0.0.1.usr-verity-sig.raw.zst\n\
         {digest}  beonux-znver4_0.0.1.raw.zst\n"
    );
    let installer_manifest = format!(
        "{digest}  ./beonux-znver4_0.0.1.usr.raw.zst\n\
         {digest}  ./beonux-znver4_0.0.1.raw.zst\n"
    );
    let transfer_ini = "\
[Transfer]\nProtectVersion=%A\n\
[Source]\nType=url-file\nMatchPattern=%M_@v.usr.raw.zst\n\
[Target]\nType=partition\nMatchPartitionType=usr\nInstancesMax=2\n";

    let status_snap = StatusSnapshot {
        pretty_name: "beonux".to_string(),
        image_id: "beonux-znver4".to_string(),
        image_version: "0.0.1".to_string(),
        kernel: "6.19.0-cachyos".to_string(),
        dm_verity_active: true,
        apparmor: "Yes".to_string(),
        firewall_active: true,
        nts_active: true,
        amd_epp: "amd-pstate-epp".to_string(),
        locale: Locale::EnGb,
    };

    let doctor_snap = DoctorSnapshot {
        sudo_version: "sudo-rs 0.2.8".to_string(),
        mise_version: "2026.12.0".to_string(),
        chezmoi_available: true,
        listening_sockets: 0,
        default_browser: "com.google.Chrome.desktop".to_string(),
        default_files: "yazi.desktop".to_string(),
        locale: Locale::EnGb,
    };

    bench("parse_os_release", 50_000, || {
        black_box(parse_os_release(black_box(os_release)));
    });

    bench("parse_sha256sums (5 entries)", 25_000, || {
        let _ = black_box(parse_sha256sums(black_box(&sha_manifest)));
    });

    bench("select_installer_image", 25_000, || {
        let _ = black_box(select_installer_image(
            black_box(&installer_manifest),
            black_box("beonux-znver4"),
        ));
    });

    bench("compare_versions (rollover)", 100_000, || {
        let _ = black_box(compare_versions(black_box("0.0.999"), black_box("0.1.0")));
    });

    bench("power_mode parse+cycle+epp", 200_000, || {
        let pm = PowerMode::parse(black_box("balanced")).unwrap();
        black_box(pm.next().epp_hint());
    });

    bench("cli_options parse", 50_000, || {
        let _ = black_box(CliOptions::parse(
            black_box(["beonux-ctl", "--lang", "fr-FR", "--json", "status"]),
            Locale::EnGb,
        ));
    });

    bench("i18n all 6 locales x 31 keys", 10_000, || {
        for loc in Locale::ALL {
            for key in MessageKey::ALL {
                black_box(translate(loc, key));
            }
        }
    });

    bench("i18n format_message", 50_000, || {
        black_box(format_message(
            Locale::JaJp,
            MessageKey::PowerModeSet,
            black_box(&["省電力", "power"]),
        ));
    });

    bench("account derive+validate", 50_000, || {
        let derived = derive_account_name(black_box("Zoë Ångström"));
        black_box(valid_account_name(&derived));
    });

    bench("parse_sysupdate_transfer", 50_000, || {
        let _ = black_box(parse_sysupdate_transfer(black_box(transfer_ini)));
    });

    bench("ab_boot_state rollback cycle", 200_000, || {
        let s = BootState {
            active: BootSlot::SlotA,
            blessed: BootSlot::SlotA,
            tries_left: 0,
        };
        let staged = s.stage_update(3);
        let bad = BootHealth {
            greetd_active: true,
            failed_units: 1,
            shell_ready: false,
        };
        black_box(staged.step_boot(bad).step_boot(bad).step_boot(bad));
    });

    bench("status_snapshot to_json", 50_000, || {
        black_box(status_snap.to_json());
    });

    bench("doctor_snapshot to_json", 50_000, || {
        black_box(doctor_snap.to_json());
    });

    bench("escape_json", 100_000, || {
        black_box(escape_json(black_box("beonux \"immutable\"\npath\\usr")));
    });
}
