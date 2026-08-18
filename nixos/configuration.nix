
# and in the NixOS manual (accessible by running ‘nixos-help’).
{ config, pkgs, ... }:

{
  imports =
    [ # Include the results of the hardware scan.
      ./hardware-configuration.nix
    ];
  nix.settings.experimental-features = [ "nix-command" "flakes" ];
  # Bootloader.
  boot.loader.systemd-boot.enable = true;
  boot.loader.efi.canTouchEfiVariables = true;
  boot.initrd.kernelModules = [ "amdgpu" ];
  services.xserver.videoDrivers = [ "amdgpu" ];
  networking.hostName = "nixos"; # Define your hostname.
  # networking.wireless.enable = true;  # Enables wireless support via wpa_supplicant.
  services.avahi.enable = true;
  services.avahi.nssmdns4 = true;
  # Configure network proxy if necessary
  # networking.proxy.default = "http://user:password@proxy:port/";
  # networking.proxy.noProxy = "127.0.0.1,localhost,internal.domain";

  # Enable networking
  networking.networkmanager.enable = true;
  
programs.appimage = {
  enable = true;
  binfmt = true;
};

  # Let generic dynamically-linked binaries run (e.g. the VS Code Claude Code
  # extension's bundled native `claude`, which expects a standard ld-linux).
  programs.nix-ld = {
    enable = true;
    libraries = with pkgs; [
      stdenv.cc.cc.lib
      zlib
    ];
  };

security.pam.services.hyprlock = {};

  # Set your time zone.
  time.timeZone = "America/Toronto";
  # Select internationalisation properties.
  i18n.defaultLocale = "en_CA.UTF-8";
  
  virtualisation.libvirtd.enable = true;
programs.virt-manager.enable = true;

  #enable hyprland
  programs.hyprland.enable = true;
  programs.nm-applet.enable = true;
  environment.sessionVariables.NIXOS_OZONE_WL= "1";
  services.displayManager.sddm.enable = true;
  services.displayManager.sddm.wayland.enable = true;
  services.tailscale.enable = true;
  services.flatpak.enable = true;
  virtualisation.docker = {
  	enable = true;
	package = pkgs.docker_29;
  };

  networking.firewall.allowedTCPPorts = [ 25565 8123 5555 ];
  networking.firewall.allowedUDPPorts = [ 25565 8123 ];
  networking.firewall = {
  	trustedInterfaces = [ "lo" "docker0" "br-+"];
  };

  services.ollama = {
    enable = true;
    acceleration = "rocm";
    rocmOverrideGfx = "10.3.0";
    environmentVariables = {
    	OLLAMA_HOST = "0.0.0.0";
    };
  };

  hardware.graphics = {
    enable = true;
    # Essential for Steam to run 32-bit games and the client UI
    enable32Bit = true;

    extraPackages = with pkgs; [
      rocmPackages.clr
      rocmPackages.hipblas
      rocmPackages.rocblas
    ];
  };



  # Configure keymap in X11
  services.xserver.xkb = {
    layout = "us";
    variant = "";
  };

  environment.variables = {
    XCURSOR_THEME = "Bibata-Modern-Amber";
    XCURSOR_SIZE = "24";
    HSA_OVERRIDE_GFX_VERSION = "10.3.0";
  };


  # Define a user account. Don't forget to set a password with ‘passwd’.
  users.users.stoat = {
    isNormalUser = true;
    description = "stoat";
    extraGroups = [ "networkmanager" "wheel" "docker" "render" "video" "libvirtd" "kvm"];
    packages = with pkgs; [];
  };

  nixpkgs.config.allowUnfree = true;
  # List packages installed in system profile. To search, run:
  # $ nix search wget
  environment.systemPackages = with pkgs; [
	pkgs.neovim	
	slskd
	(wrapHelm kubernetes-helm {
          plugins = with pkgs.kubernetes-helmPlugins; [
            helm-secrets
            helm-diff
            helm-s3
            helm-git
          ];
        }) 
	tor-browser
	trippy
	claude-code
	kicad
	rpi-imager
	betterdiscordctl
	hyprpaper
	github-cli
	docker-buildx
	rocmPackages.rocm-smi
	rocmPackages.rocminfo
	clinfo
	amdgpu_top
	ollama-rocm
	pkgsRocm.llama-cpp
	mission-center
	google-chrome
	vesktop
	mapscii
	cmatrix
	miktex
	texstudio
	zoom-us
	wayland-bongocat
	qtscrcpy
	steam
	wineWowPackages.stable
  	winetricks
	runelite
	jdk17
	prismlauncher
	libreoffice-qt-fresh
	picard
	copyq
	emacs
	spotify
	tree
	firefox	
	ansible
	ngrok
	wireshark
	yt-dlp
	gimp
	python314
	sqlite
	tectonic
	lazygit
	fzf
	ghostscript
	mermaid-cli
	glib
	lua-language-server
	pyright
	nil
	stylua
	tree-sitter
	btop
	terraform
	emote
	virtualbox
	traceroute
	docker_29
	kubectl
	protonvpn-gui
	smile
	nixpkgs-fmt
	terraform-lsp
	black
	isort
	vtsls
	vscode-langservers-extracted
	tailwindcss-language-server
	prettierd
	rustc
	cargo
	rust-analyzer
	rustfmt
	go
	gopls
	gotools
	delve
	clang-tools
	cmake
	bash-language-server
	shfmt
	shellcheck
	marksman
	markdownlint-cli2
	pokerth
	pipewire	
	file
	brave
	(discord.override {
      withOpenASAR = true; 
      commandLineArgs = "--enable-features=UseOzonePlatform --ozone-platform=wayland";
    })
	tailscale
	networkmanager
	networkmanagerapplet
	git
	feishin
	gthumb
	vlc
	jellyfin-ffmpeg
	spotdl
	vscode
	krusader
	wofi
	javaPackages.compiler.temurin-bin.jre-8
	adoptopenjdk-icedtea-web
	pavucontrol
	dunst
	libnotify
	rofi	
	gcc
	ripgrep
	fd
	nodejs
	cargo
	fastfetch
	bibata-cursors
	nwg-displays
	lidarr
	kitty-themes
	filezilla
	bun
	qalculate-qt
	util-linux
	gparted
	pulseaudio
	grim
	slurp
	swappy
	htop
	waybar
	hyprland
	hyprlock
	kdePackages.dolphin	
	brave
	kitty
	zip
	unzip
	vim # Do not forget to add an editor to edit configuration.nix! The Nano editor is also installed by default.
	wget
  ];

  fonts.packages = with pkgs; [
	nerd-fonts.jetbrains-mono
	font-awesome
	noto-fonts
    	noto-fonts-cjk-sans
    	noto-fonts-color-emoji
    	liberation_ttf
    	fira-code
    	fira-code-symbols
    	dina-font
    	proggyfonts

  ];
  # Some programs need SUID wrappers, can be configured further or are
  # started in user sessions.
  # programs.mtr.enable = true;
  # programs.gnupg.agent = {
  #   enable = true;
  #   enableSSHSupport = true;
  # };

  # List services that you want to enable:

  # Enable the OpenSSH daemon.
   services.openssh.enable = true;

  # Open ports in the firewall.
  # networking.firewall.allowedTCPPorts = [ ... ];
  # networking.firewall.allowedUDPPorts = [ ... ];
  # Or disable the firewall altogether.
  # networking.firewall.enable = false;

  # This value determines the NixOS release from which the default
  # settings for stateful data, like file locations and database versions
  # on your system were taken. It‘s perfectly fine and recommended to leave
  # this value at the release version of the first install of this system.
  # Before changing this value read the documentation for this option
  # (e.g. man configuration.nix or on https://nixos.org/nixos/options.html).
  system.stateVersion = "25.11"; # Did you read the comment?

}
