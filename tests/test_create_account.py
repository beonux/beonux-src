#!/usr/bin/env python3
"""
Tests for mkosi.extra/usr/libexec/beonux-create-account (plan item P0.13).

The script runs against stub getent, useradd and chpasswd placed first on
PATH, so it never touches the host's accounts.
"""

import os
import subprocess
import tempfile
import textwrap
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPT = os.path.join(ROOT, "mkosi.extra/usr/libexec/beonux-create-account")

STUBS = {
    "getent": """\
        #!/usr/bin/env bash
        db="$1"; key="${2:-}"
        file="$STUB_DIR/$db"
        [ -f "$file" ] || exit 2
        if [ -z "$key" ]; then cat "$file"; exit 0; fi
        grep -E "^${key}:" "$file" || exit 2
        """,
    "useradd": """\
        #!/usr/bin/env bash
        printf '%s\\n' "$*" >> "$STUB_DIR/useradd.log"
        name="${@: -1}"
        echo "${name}:x:1000:1000::/home/${name}:/usr/bin/zsh" >> "$STUB_DIR/passwd"
        """,
    "chpasswd": """\
        #!/usr/bin/env bash
        cat >> "$STUB_DIR/chpasswd.log"
        """,
}

SYSTEM_PASSWD = "root:x:0:0::/root:/bin/bash\nnobody:x:65534:65534::/:/usr/bin/nologin\n"


class TestCreateAccount(unittest.TestCase):
    """Unit and localization tests for `beonux-create-account`."""

    def setUp(self):
        """Create an isolated temporary directory populated with command stubs."""
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = self.tmp.name
        for name, body in STUBS.items():
            path = os.path.join(self.dir, name)
            with open(path, "w", encoding="utf-8") as f:
                f.write(textwrap.dedent(body))
            os.chmod(path, 0o755)
        self.write("passwd", SYSTEM_PASSWD)
        self.write("group", "wheel:x:998:\nvideo:x:985:\n")

    def tearDown(self):
        """Remove the temporary stub directory."""
        self.tmp.cleanup()

    def write(self, name, text):
        """Write a stub database file into the temporary directory."""
        with open(os.path.join(self.dir, name), "w", encoding="utf-8") as f:
            f.write(text)

    def read(self, name):
        """Read a stub log or database file from the temporary directory."""
        path = os.path.join(self.dir, name)
        if not os.path.exists(path):
            return ""
        with open(path, encoding="utf-8") as f:
            return f.read()

    def run_script(self, stdin, *bash_args, extra_env=None):
        """Invoke `beonux-create-account` with stubbed PATH and optional env overrides."""
        env = dict(os.environ, STUB_DIR=self.dir, PATH=self.dir + os.pathsep + os.environ["PATH"])
        if extra_env:
            env.update(extra_env)
        args = ["bash", *bash_args] if bash_args else ["bash", SCRIPT]
        return subprocess.run(args, input=stdin, capture_output=True, text=True, env=env, timeout=30)

    def call(self, expr, extra_env=None):
        """Source `beonux-create-account` and evaluate a shell helper expression."""
        return self.run_script("", "-c", f'source "{SCRIPT}"; {expr}', extra_env=extra_env)

    def test_account_name_comes_from_the_name(self):
        """Verify display names fold accents and derive lower-case first-word logins."""
        self.assertEqual(self.call('derive_account_name "Ana Moreno"').stdout, "ana\n")
        self.assertEqual(self.call('derive_account_name "Zoë Ångström"').stdout, "zoe\n")

    def test_account_name_rules(self):
        """Verify POSIX account name rules accept valid logins and reject injections."""
        for good in ("ana", "a1", "jean-luc"):
            self.assertEqual(self.call(f'valid_account_name "{good}"').returncode, 0, good)
        for bad in ("", "Ana", "1ana", "ana moreno", "root:x"):
            self.assertNotEqual(self.call(f'valid_account_name "{bad}"').returncode, 0, bad)

    def test_creates_an_administrator_with_the_derived_name(self):
        """Verify first-boot flow provisions a wheel administrator with zsh."""
        result = self.run_script("Ana Moreno\n\ncorrect horse\ncorrect horse\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            self.read("useradd.log"),
            "--create-home --comment Ana Moreno --groups wheel,video --shell /usr/bin/zsh ana\n",
        )
        self.assertEqual(self.read("chpasswd.log"), "ana:correct horse\n")

    def test_asks_again_when_passwords_differ(self):
        """Verify mismatched passwords reprompt until identical entries are given."""
        result = self.run_script("Ana Moreno\nana\none\ntwo\nsame\nsame\n")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("do not match", result.stderr)
        self.assertEqual(self.read("chpasswd.log"), "ana:same\n")

    def test_does_nothing_once_an_account_exists(self):
        """Verify script exits cleanly as a no-op once a human account exists."""
        self.write("passwd", SYSTEM_PASSWD + "ana:x:1000:1000::/home/ana:/usr/bin/zsh\n")
        result = self.run_script("")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.read("useradd.log"), "")

    def test_localized_prompts_for_all_six_locales(self):
        """Verify first-boot account creation renders localized messages in all 6 locales."""
        expected = {
            "en-GB": ("Welcome to beonux", "Account ana created."),
            "en-US": ("Welcome to beonux", "Account ana created."),
            "fr-FR": ("Bienvenue sur beonux", "Compte ana créé."),
            "de-DE": ("Willkommen bei beonux", "Konto ana erstellt."),
            "es-ES": ("Te damos la bienvenida a beonux", "Cuenta ana creada."),
            "ja-JP": ("beonux へようこそ", "アカウント ana を作成しました。"),
        }
        for loc, (welcome, created) in expected.items():
            self.write("passwd", SYSTEM_PASSWD)
            for log in ("useradd.log", "chpasswd.log"):
                p = os.path.join(self.dir, log)
                if os.path.exists(p):
                    os.remove(p)
            res = self.run_script(
                "Ana Moreno\n\nsecret123\nsecret123\n",
                extra_env={"BEONUX_LANG": loc},
            )
            self.assertEqual(res.returncode, 0, f"{loc}: {res.stderr}")
            self.assertIn(welcome, res.stdout, loc)
            self.assertIn(created, res.stdout, loc)


if __name__ == "__main__":
    unittest.main()
