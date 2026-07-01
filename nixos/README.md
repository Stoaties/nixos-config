# NixOS configuration

This rice runs on **NixOS**. The desktop configs (Hyprland, Waybar, eww, …) live in
`~/.config` and are handled by `install.sh`, but the **system-level** bits (enabling
Hyprland, installing packages, fonts, and the hyprlock PAM service) must be in your
NixOS configuration.

`configuration.reference.nix` lists everything the rice needs. Two ways to use it:

**A. Merge into your existing config** — copy the `programs.hyprland`,
`security.pam.services.hyprlock`, `environment.systemPackages`, and `fonts.packages`
lines into your `configuration.nix`.

**B. Import it as a module** — drop `configuration.reference.nix` next to your
`configuration.nix` and add it to your imports:

```nix
imports = [ ./hardware-configuration.nix ./configuration.reference.nix ];
```

Then rebuild:

```bash
sudo nixos-rebuild switch
```

## Keep your own config in this repo (optional)

To version your actual machine config here too:

```bash
cp /etc/nixos/*.nix nixos/          # from YOUR machine (has the real files)
# scrub anything private (hashedPasswords, keys) before committing
```

> ⚠️ The single most important line — without it the lock screen crashes:
> ```nix
> security.pam.services.hyprlock = { };
> ```
