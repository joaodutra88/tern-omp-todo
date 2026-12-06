# Security

The plugin is CSS and a window entry. It reads its own `css/` files and installs them as style sheets with `tern.css`. It runs no process, makes no network request and reads no credentials.

It writes two keys to its data folder with `tern.kv`: `layout`, the layout you picked, and `minimized`, whether you minimized the list. It reads nothing else and writes nothing else.

If you find a way for the plugin to read data, run code or reach the network, please don't open a public issue. Report it privately from the repository's **Security** tab, using **Report a vulnerability**.

Only the latest release is supported.
