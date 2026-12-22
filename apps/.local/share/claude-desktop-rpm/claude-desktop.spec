%global debug_package %{nil}
%global __os_install_post %{nil}
%global _build_id_links none
%global _binary_payload w6.zstdio
%global payload_root %{_builddir}/payload

Name:           claude-desktop
Version:        4.29.0
Release:        2.repack%{?dist}
Summary:        Desktop application for Claude.ai (repackaged from the official .deb)
License:        Proprietary
URL:            https://claude.ai
ExclusiveArch:  x86_64
AutoReqProv:    no

Requires:       gtk3
Requires:       libnotify
Requires:       nss
Requires:       xdg-utils
Requires:       at-spi2-core
Requires:       libdrm
Requires:       mesa-libgbm
Requires:       libxcb
Requires:       libsecret
Requires:       glib2
Requires:       glibc >= 2.34
Requires:       libXtst
Requires:       libuuid
Requires:       pipewire-libs
Requires:       xdg-desktop-portal
Requires:       (xdg-desktop-portal-gtk or xdg-desktop-portal-gnome or xdg-desktop-portal-kde or xdg-desktop-portal-wlr)
Recommends:     alsa-lib
Recommends:     (libayatana-appindicator-gtk3 or libappindicator-gtk3)
Recommends:     ca-certificates
Recommends:     bubblewrap
Recommends:     socat
Recommends:     openssh-clients
Suggests:       gnome-keyring
Suggests:       qemu-system-x86-core
Suggests:       edk2-ovmf
Suggests:       virtiofsd

%description
Claude Desktop for Linux, repackaged as an RPM from Anthropic's official
Debian package. The apt repository registration and AppArmor profile from
the Debian maintainer scripts are left out. The launcher passes
--password-store=gnome-libsecret so Electron uses the Secret Service on
desktops it does not detect, such as sway.

%prep

%build

%install
mkdir -p %{buildroot}/usr/lib %{buildroot}/usr/bin %{buildroot}/usr/share/applications
cp -a %{payload_root}/usr/lib/claude-desktop %{buildroot}/usr/lib/
cat > %{buildroot}/usr/bin/claude-desktop <<'EOF'
#!/bin/sh
case " $* " in
  *" --password-store="*) exec /usr/lib/claude-desktop/claude-desktop "$@" ;;
esac
exec /usr/lib/claude-desktop/claude-desktop --password-store=gnome-libsecret "$@"
EOF
chmod 0755 %{buildroot}/usr/bin/claude-desktop
chmod 4755 %{buildroot}/usr/lib/claude-desktop/chrome-sandbox
install -m 0644 %{payload_root}/usr/share/applications/com.anthropic.Claude.desktop %{buildroot}/usr/share/applications/
for size in 16x16 32x32 48x48 128x128 256x256; do
  install -D -m 0644 %{payload_root}/usr/share/icons/hicolor/$size/apps/claude-desktop.png \
    %{buildroot}/usr/share/icons/hicolor/$size/apps/claude-desktop.png
done
install -D -m 0644 %{payload_root}/usr/lib/claude-desktop/resources/gnome-search-provider/com.anthropic.Claude.search-provider.ini \
  %{buildroot}/usr/share/gnome-shell/search-providers/com.anthropic.Claude.search-provider.ini
install -D -m 0644 %{payload_root}/usr/lib/claude-desktop/resources/gnome-search-provider/com.anthropic.Claude.SearchProvider.service \
  %{buildroot}/usr/share/dbus-1/services/com.anthropic.Claude.SearchProvider.service
install -D -m 0644 %{payload_root}/usr/lib/claude-desktop/resources/linux-mime/com.anthropic.Claude.xml \
  %{buildroot}/usr/share/mime/packages/com.anthropic.Claude.xml

%post
update-mime-database /usr/share/mime &>/dev/null || :
update-desktop-database /usr/share/applications &>/dev/null || :
touch --no-create /usr/share/icons/hicolor &>/dev/null || :
gtk-update-icon-cache -q /usr/share/icons/hicolor &>/dev/null || :

%postun
update-mime-database /usr/share/mime &>/dev/null || :
update-desktop-database /usr/share/applications &>/dev/null || :
gtk-update-icon-cache -q /usr/share/icons/hicolor &>/dev/null || :

%files
/usr/lib/claude-desktop
/usr/bin/claude-desktop
/usr/share/applications/com.anthropic.Claude.desktop
/usr/share/icons/hicolor/*/apps/claude-desktop.png
/usr/share/gnome-shell/search-providers/com.anthropic.Claude.search-provider.ini
/usr/share/dbus-1/services/com.anthropic.Claude.SearchProvider.service
/usr/share/mime/packages/com.anthropic.Claude.xml
