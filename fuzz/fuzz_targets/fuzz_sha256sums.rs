#![no_main]
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    if let Ok(text) = std::str::from_utf8(data) {
        if let Ok(entries) = beonux_ctl::parse_sha256sums(text) {
            for e in entries {
                assert_eq!(e.sha256.len(), 64);
                assert!(e.sha256.bytes().all(|b| b.is_ascii_hexdigit() && !b.is_ascii_uppercase()));
                assert!(!e.filename.is_empty());
                assert!(!e.filename.contains(".."));
                assert!(!e.filename.contains('/'));
                assert!(!e.filename.contains('\\'));
                assert!(!e.filename.bytes().any(|b| b.is_ascii_control()));
            }
        }
    }
});
