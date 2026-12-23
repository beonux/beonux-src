#![no_main]
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    if let Ok(text) = std::str::from_utf8(data) {
        let (profile, manifest) = text.split_once('\n').unwrap_or(("beonux-znver4", text));
        if let Ok(entry) = beonux_ctl::select_installer_image(manifest, profile) {
            assert_eq!(entry.sha256.len(), 64);
            assert!(entry.filename.starts_with(&format!("{profile}_")));
            assert!(entry.filename.ends_with(".raw.zst"));
            assert!(!entry.filename.contains(".usr"));
            assert!(!entry.filename.contains(".."));
            assert!(!entry.filename.contains('/'));
        }
    }
});
