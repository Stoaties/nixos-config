# Reference NixOS options for this rice.
# I could not read your real /etc/nixos config (it's not on the setup machine),
# so this lists what the configs REQUIRE. Merge these into your configuration.nix
# (or import this file as a module), then `sudo nixos-rebuild switch`.

{ pkgs, ... }:

{
  # --- Hyprland compositor ---
  programs.hyprland.enable = true;

  # --- REQUIRED for the lock screen to authenticate (else hyprlock crashes) ---
  security.pam.services.hyprlock = { };

  # --- Packages used by the rice ---
  environment.systemPackages = with pkgs; [
    # bar / launcher / notifications / lock / wallpaper
    waybar
    rofi-wayland          # rofi (wayland fork)
    dunst
    hyprlock
    hyprpaper
    mpvpaper              # animated (gif/video) wallpapers

    # control center + theming
    eww                  # the control-center widgets
    cava                 # audio visualizer (music panel)
    mpv                  # background music (themer)
    playerctl            # media controls (media panel)
    python3              # themer app + eww scripts

    # terminal + utilities
    kitty
    grim slurp swappy    # screenshots
    wl-clipboard
    brightnessctl
    pavucontrol
    networkmanagerapplet # nm-connection-editor
    jq
    dunst

    # icons for rofi (breeze-dark app icons)
    kdePackages.breeze-icons
  ];

  # --- Fonts (waybar / eww / kitty use JetBrainsMono Nerd Font + Font Awesome) ---
  fonts.packages = with pkgs; [
    nerd-fonts.jetbrains-mono
    font-awesome
  ];

  # --- Nice to have: screenshare portal for Hyprland ---
  # xdg.portal = {
  #   enable = true;
  #   extraPortals = [ pkgs.xdg-desktop-portal-hyprland ];
  # };
}
