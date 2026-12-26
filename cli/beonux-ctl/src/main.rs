//! Binary entry point for `beonux-ctl`.

#![forbid(unsafe_code)]
#![deny(clippy::all)]
#![deny(missing_docs)]

use beonux_ctl::{execute_cli, host_locale_from_env, HostProbe};
use std::env;
use std::io;
use std::process::ExitCode;

fn main() -> ExitCode {
    let probe = HostProbe;
    let locale = host_locale_from_env();
    let mut stdout = io::stdout().lock();
    let mut stderr = io::stderr().lock();
    let code = execute_cli(env::args(), locale, &probe, &mut stdout, &mut stderr);
    ExitCode::from(code)
}
