#![no_main]
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    if let Ok(text) = std::str::from_utf8(data) {
        if let Ok(entries) = beonux_ctl::parse_sha256sums(text) {
            for e in entries {
                assert_eq!(e.sha256.len(), 64);
                assert!(!e.filename.contains(".."));
                assert!(!e.filename.contains('/'));
            }
        }
    }
});
