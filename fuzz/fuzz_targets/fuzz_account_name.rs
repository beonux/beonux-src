#![no_main]
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    if let Ok(text) = std::str::from_utf8(data) {
        let derived = beonux_ctl::derive_account_name(text);
        assert!(derived.len() <= 32);
        assert!(derived.bytes().all(|b| b.is_ascii_lowercase() || b.is_ascii_digit()));

        if beonux_ctl::valid_account_name(text) {
            assert!(!text.is_empty() && text.len() <= 32);
            assert!(!text.contains(':'));
            assert!(!text.contains('/'));
            assert!(!text.contains('\\'));
            assert!(!text.bytes().any(|b| b.is_ascii_whitespace() || b.is_ascii_control()));
        }
    }
});
