#![no_main]
use beonux_ctl::i18n::{extract_placeholders, format_message, Locale, MessageKey};
use beonux_ctl::{escape_json, CliOptions, PowerMode};
use libfuzzer_sys::fuzz_target;

fuzz_target!(|data: &[u8]| {
    if let Ok(text) = std::str::from_utf8(data) {
        let mut args = vec!["beonux-ctl"];
        args.extend(text.split_whitespace().take(12));
        let _ = CliOptions::parse(args, Locale::EnGb);

        if let Some(pm) = PowerMode::parse(text) {
            assert_eq!(pm.next().next().next(), pm);
            assert!(!pm.epp_hint().is_empty());
        }

        let loc = Locale::from_env_vars(&[Some(text)]);
        let _ = format_message(loc, MessageKey::ErrUnknownCommand, &[text]);
        let _ = extract_placeholders(text);
        let escaped = escape_json(text);
        assert!(!escaped.contains('\n'));
        assert!(!escaped.contains('\r'));
    }
});
