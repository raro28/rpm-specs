%global upstream_tag       B8-rc1
%global selinux_modulename %{name}

# B8's client CMakeLists (client/CMakeLists.txt) strips the binary and splits its
# debug info into a separate .debug file in a POST_BUILD step. The installed
# binary is therefore already stripped, so rpm's find-debuginfo collects no
# sources and the debugsource subpackage fails with an empty file list. Match
# upstream's stripped release binary: disable rpm's debug packages.
%global debug_package      %{nil}

# Git submodule pins for %%{upstream_tag}, taken from the tag's own gitlinks:
#   git ls-tree -r <tag> | grep ^160000            (top-level submodules)
#   git ls-tree <cimgui> imgui, <cimplot> implot   (nested submodules)
# B8 layout: cimgui/cimplot moved under repos/gui/; imgui nests in cimgui,
# implot in cimplot; LGProtocol and cimplot are new; wayland-protocols now
# tracks the quantum5 GitHub fork (was gitlab.freedesktop.org).
%global commit_lgmp        10e3fef41de71d5ecb4fe34e4a6aa721a86df84d
%global commit_lgproto     62b52724b63b6e179b8fb7e0c7c03e9a8b4e1636
%global commit_purespice   a077e3f4771cb6c7f209f6df77afaae50999a9ef
%global commit_cimgui      4e8fcc13674481a8c4c04abbfea90915e3896fe7
%global commit_imgui       a9e7a8c880cf4a7fbf142b13a41bcbb1f43d0938
%global commit_cimplot     b38705f4399b04a51e7a7641cc38dc68b1f485b4
%global commit_implot      1351ab2c46d7a05a60f3533047bfba8a953520a1
%global commit_nanosvg     cb0ae54e6b147ccdf85401ef3ef20f2c761252c0
%global commit_wp          02e63e74a807afed95bc25a386173110afef24e3

Name:           looking-glass-client
Version:        8.0.0~rc1
Release:        3%{?dist}
Summary:        Low latency KVMFR implementation for guests with VGA PCI Passthrough

# Client and bundled LGMP/PureSpice/LGProtocol: GPL-2.0-or-later. MIT: imgui, cimgui,
# implot, cimplot, wayland-protocols, AMD FidelityFX shaders. Zlib: nanosvg.
License:        GPL-2.0-or-later AND MIT AND Zlib
URL:            https://looking-glass.io/

Source0:        https://github.com/gnif/LookingGlass/archive/refs/tags/%{upstream_tag}.tar.gz#/LookingGlass-%{upstream_tag}.tar.gz
Source1:        %{name}.desktop
Source2:        10-%{name}.conf
Source3:        %{name}.te
Source4:        %{name}.fc

# Submodule tarballs (GitHub archives by commit SHA). Order matches %%prep.
Source10:       https://github.com/gnif/LGMP/archive/%{commit_lgmp}.tar.gz#/LGMP-%{commit_lgmp}.tar.gz
Source11:       https://github.com/gnif/PureSpice/archive/%{commit_purespice}.tar.gz#/PureSpice-%{commit_purespice}.tar.gz
Source12:       https://github.com/cimgui/cimgui/archive/%{commit_cimgui}.tar.gz#/cimgui-%{commit_cimgui}.tar.gz
Source13:       https://github.com/ocornut/imgui/archive/%{commit_imgui}.tar.gz#/imgui-%{commit_imgui}.tar.gz
Source14:       https://github.com/memononen/nanosvg/archive/%{commit_nanosvg}.tar.gz#/nanosvg-%{commit_nanosvg}.tar.gz
Source15:       https://github.com/quantum5/wayland-protocols/archive/%{commit_wp}.tar.gz#/wayland-protocols-%{commit_wp}.tar.gz
Source16:       https://github.com/gnif/LGProtocol/archive/%{commit_lgproto}.tar.gz#/LGProtocol-%{commit_lgproto}.tar.gz
Source17:       https://github.com/cimgui/cimplot/archive/%{commit_cimplot}.tar.gz#/cimplot-%{commit_cimplot}.tar.gz
Source18:       https://github.com/epezent/implot/archive/%{commit_implot}.tar.gz#/implot-%{commit_implot}.tar.gz

Requires:       font(dejavusansmono)
Requires:       texlive-gnu-freefont
Recommends:     %{name}-selinux = %{version}-%{release}

BuildRequires:       desktop-file-utils
BuildRequires:       coreutils
BuildRequires:       cmake
BuildRequires:       fontconfig-devel
BuildRequires:       fuse3-devel
BuildRequires:       gcc
BuildRequires:       gcc-c++
BuildRequires:       libglvnd-devel
BuildRequires:       libxkbcommon-devel
BuildRequires:       libdecor-devel
BuildRequires:       nettle-devel
BuildRequires:       pkgconf-pkg-config
BuildRequires:       spice-protocol
BuildRequires:       wayland-devel
BuildRequires:       wayland-protocols-devel
BuildRequires:       libsamplerate-devel
BuildRequires:       pipewire-devel
BuildRequires:       selinux-policy-devel

%description
Looking Glass is an open source application that allows the use of a KVM
(Kernel-based Virtual Machine) configured for VGA PCI Pass-through
without an attached physical monitor, keyboard or mouse. This is the final
step required to move away from dual booting with other operating systems
for legacy programs that require high performance graphics.

%package selinux
Summary:        SELinux policy module for %{name}
BuildArch:      noarch
%{?selinux_requires}
Requires(post): %{name} = %{version}-%{release}

%description selinux
SELinux policy module for %{name}. Grants the client the access it needs to
the KVMFR shared-memory device under /dev/shm.

%prep
%autosetup -n LookingGlass-%{upstream_tag}
# Populate git submodule directories (upstream's GitHub archive doesn't recurse).
# B8 nests the GUI submodules: cimgui/cimplot live under repos/gui/, imgui
# nests in cimgui, implot in cimplot. Order matches Source10..18.
mkdir -p repos/LGMP repos/PureSpice repos/nanosvg repos/wayland-protocols \
         repos/LGProtocol repos/gui/cimgui repos/gui/cimgui/imgui \
         repos/gui/cimplot repos/gui/cimplot/implot
tar xf %{SOURCE10} --strip-components=1 -C repos/LGMP
tar xf %{SOURCE11} --strip-components=1 -C repos/PureSpice
tar xf %{SOURCE12} --strip-components=1 -C repos/gui/cimgui
tar xf %{SOURCE13} --strip-components=1 -C repos/gui/cimgui/imgui
tar xf %{SOURCE14} --strip-components=1 -C repos/nanosvg
tar xf %{SOURCE15} --strip-components=1 -C repos/wayland-protocols
tar xf %{SOURCE16} --strip-components=1 -C repos/LGProtocol
tar xf %{SOURCE17} --strip-components=1 -C repos/gui/cimplot
tar xf %{SOURCE18} --strip-components=1 -C repos/gui/cimplot/implot

# Bundled components' license texts, renamed to distinct basenames for %%license; the
# FidelityFX/Drobot MIT notices exist only in the shader headers and are extracted.
cp -p repos/gui/cimgui/LICENSE LICENSE.cimgui
cp -p repos/gui/cimgui/imgui/LICENSE.txt LICENSE.imgui
cp -p repos/gui/cimplot/LICENSE LICENSE.cimplot
cp -p repos/gui/cimplot/implot/LICENSE LICENSE.implot
cp -p repos/nanosvg/LICENSE.txt LICENSE.nanosvg
cp -p repos/wayland-protocols/COPYING LICENSE.wayland-protocols
sed -n '/^\/\/ Copyright (c) .*\(Advanced Micro\|Michal Drobot\)/,/THE SOFTWARE\.$/{s|^// \?||;p;/THE SOFTWARE\.$/{s/.*//;p}}' client/renderers/EGL/shader/ffx_a.h client/renderers/EGL/shader/ffx_cas.h > LICENSE.fidelityfx; test -s LICENSE.fidelityfx

%build
pushd client
%cmake \
    -DENABLE_BACKTRACE=no \
    -DENABLE_X11=no \
    -DENABLE_PULSEAUDIO=no \
    -DENABLE_USB_AUDIO=no \
    -DENABLE_LIBDECOR=yes \
    -DOPTIMIZE_FOR_NATIVE=x86-64-v3 \
    .
%cmake_build
popd

%install
mkdir -p %{buildroot}%{_bindir}
cp -a ./client/%{_vpath_builddir}/%{name} %{buildroot}%{_bindir}/.

mkdir -p %{buildroot}%{_datadir}/pixmaps
cp -a ./resources/lg-logo.png %{buildroot}%{_datadir}/pixmaps/%{name}.png

mkdir -p %{buildroot}%{_sysconfdir}/tmpfiles.d
cp -a %{SOURCE2} %{buildroot}%{_sysconfdir}/tmpfiles.d/.

desktop-file-install                                    \
--delete-original                                       \
--dir=%{buildroot}%{_datadir}/applications              \
%{SOURCE1}

mkdir -p %{buildroot}%{_datadir}/selinux/packages
mkdir -p selinux_build
cp -a %{SOURCE3} selinux_build/%{selinux_modulename}.te
cp -a %{SOURCE4} selinux_build/%{selinux_modulename}.fc
make -f /usr/share/selinux/devel/Makefile -C selinux_build
cp -a selinux_build/%{selinux_modulename}.pp %{buildroot}%{_datadir}/selinux/packages/

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/%{name}.desktop

%files
%license LICENSE LICENSE.cimgui LICENSE.imgui LICENSE.cimplot LICENSE.implot
%license LICENSE.nanosvg LICENSE.wayland-protocols LICENSE.fidelityfx
%attr(0755,root,root) %{_bindir}/%{name}
%attr(0644,root,root) %{_datadir}/pixmaps/%{name}.png
%attr(0644,root,root) %{_datadir}/applications/%{name}.desktop
%attr(0644,root,root) %{_sysconfdir}/tmpfiles.d/10-%{name}.conf

%files selinux
%attr(0644,root,root) %{_datadir}/selinux/packages/%{selinux_modulename}.pp

%post
systemd-tmpfiles --create %{_sysconfdir}/tmpfiles.d/10-%{name}.conf || :

%postun
if [ $1 -eq 0 ]; then
    systemd-tmpfiles --remove %{_sysconfdir}/tmpfiles.d/10-%{name}.conf || :
fi

%post selinux
%selinux_modules_install -s targeted %{_datadir}/selinux/packages/%{selinux_modulename}.pp
restorecon -F /dev/shm/looking-glass || :

%postun selinux
if [ $1 -eq 0 ]; then
    %selinux_modules_uninstall -s targeted %{selinux_modulename}
fi

%posttrans selinux
%selinux_relabel_post -s targeted

%changelog
* Sat Dec 12 2026 Hector Diaz <hdiazc@live.com> - 8.0.0~rc1-3
- Ship license texts and notices of the client and bundled components.

* Sat Dec 12 2026 Hector Diaz <hdiazc@live.com> - 8.0.0~rc1-2
- License: GPL-2.0-only -> GPL-2.0-or-later AND MIT AND Zlib. All 276 client/common
  sources with a notice say "version 2 of the License, or (at your option) any later
  version"; bundled LGMP, PureSpice and LGProtocol are GPL-2.0-or-later. Compiled-in
  MIT code: imgui/cimgui, implot/cimplot, the wayland-protocols XMLs fed to
  wayland-scanner, AMD FidelityFX CAS/FSR1 shaders (client/renderers/EGL/shader/ffx_*.h).
  Zlib: nanosvg (nanosvg.h, nanosvgrast.h).

* Mon Nov 16 2026 Hector Diaz <hdiazc@live.com> - 8.0.0~rc1-1
- Update to upstream B8-rc1; submodule pins re-derived from the tag's gitlinks.
  B8 moves the bundled GUI submodules under repos/gui/ (cimgui + new cimplot),
  with imgui nested in cimgui and implot in cimplot; adds LGProtocol (header-only
  KVMFR/LGMP interface); wayland-protocols now tracks the quantum5 GitHub fork.
- Drop Patch0 (purespice-nettle4-sha1-digest): B8 PureSpice guards sha1_digest()
  on USE_NETTLE_GE_4 upstream, so the hand patch is obsolete.
- Add BuildRequires fuse3-devel (client now unconditionally requires fuse3>=3.10).
  Add -DENABLE_USB_AUDIO=no (new in B8, defaults on, pulls libusbredirparser);
  keep ENABLE_X11=no + ENABLE_PULSEAUDIO=no (Wayland + PipeWire only).
- Set debug_package %%{nil}: B8's client CMakeLists strips the binary in a
  POST_BUILD step, leaving find-debuginfo nothing to collect (empty debugsource
  -> fatal). Drops the -debuginfo/-debugsource subpackages B7 produced.

* Sun Nov 01 2026 Hector Diaz <hdiazc@live.com> - 7.0.0-16
- Fedora 45 build fix. F45 ships nettle 4.0, which dropped the length argument
  from sha1_digest(ctx, length, digest) -> sha1_digest(ctx, digest); the bundled
  PureSpice submodule (repos/PureSpice/src/rsa.c) still used the 3-arg form, so
  gcc rejected it (int-to-pointer, fatal under -Werror). Add Patch0 guarding the
  call on NETTLE_VERSION_MAJOR: 2-arg on nettle >= 4, 3-arg otherwise -- builds on
  both F44 (nettle 3.10) and F45 (nettle 4.0), no distro conditional. Patch0 is
  applied by hand after %%prep unpacks the submodule (%%autosetup -N).

* Sat Aug 29 2026 Hector Diaz <hdiazc@live.com> - 7.0.0-15
- Desktop entry: drop win:jitRender=yes from all Exec lines. JIT render caused
  idle-input frame-pacing stutter on GNOME/Wayland (smooth only while the pointer
  moved); continuous render presents a steady 60 fps. Guest was verified healthy
  during the stutter (perf kvm:kvm_exit, in-guest 60 fps), so the fault was
  presentation-side, not the VM.

* Sat May 16 2026 Hector Diaz <hdiazc@live.com> - 7.0.0-14
- Pin OPTIMIZE_FOR_NATIVE=x86-64-v3 instead of upstream's AUTO default.
  Upstream's cmake module would pick -march=native at AUTO, baking the
  COPR builder's CPU instructions into the binary; the resulting RPM
  hit SIGILL on Zen 3 hosts. x86-64-v3 is the Haswell/Zen-2+ baseline,
  enables AVX2/BMI/FMA, runs on any reasonably modern x86_64 CPU.

* Sat May 16 2026 Hector Diaz <hdiazc@live.com> - 7.0.0-13
- Two new desktop actions targeting /dev/kvmfr0 (paired with the
  looking-glass-kvmfr-kmod akmod package):
  * "kvmfr (DMA-BUF via /dev/kvmfr0)" - windowed 1080p
  * "Fullscreen + kvmfr"
  Other actions and the default Exec keep using /dev/shm/looking-glass
  until the libvirt XML cutover.

* Sat May 16 2026 Hector Diaz <hdiazc@live.com> - 7.0.0-12
- Fullscreen action: drop input:autoCapture and spice:captureOnStart
  (caused invisible cursor on launch until capture was cycled).
  Fullscreen now matches the default windowed flag set, just with -F -a.
- Drop the Debug action.

* Sat May 16 2026 Hector Diaz <hdiazc@live.com> - 7.0.0-11
- Update desktop entry with launch presets:
  * Default: windowed 1920x1080, raw mouse, JIT render, screensaver inhibit
  * Fullscreen action (auto-capture, capture-on-start)
  * Borderless, Debug (FPS), No audio, Spectator, Clipboard-only, Night vision

* Sat May 16 2026 Hector Diaz <hdiazc@live.com> - 7.0.0-10
- Switch from raro28 pre-bundled tarball to upstream gnif/LookingGlass:
  Use canonical Fedora pattern of one Source: per git submodule, pinned to
  the gitlink commit SHA. Each submodule extracts into its repos/<name>/
  directory during %%prep. Reproducible from upstream alone, no fork needed.
- Upstream tag is B7 (not B7.0.0 as raro28's fork renamed it)

* Sat May 16 2026 Hector Diaz <hdiazc@live.com> - 7.0.0-9
- Optimize for Wayland + PipeWire target environment:
  * -DENABLE_X11=no: drop X11/Xrandr/XScrnSaver/xkb-x11 BRs (Wayland-only)
  * -DENABLE_PULSEAUDIO=no: pipewire-pulse shim is enough, drop pulseaudio-libs-devel
  * -DENABLE_LIBDECOR=yes: upstream recommends for GNOME-on-Wayland
- Add BuildRequires: libxkbcommon-devel (for Wayland keyboard), libdecor-devel

* Sat May 16 2026 Hector Diaz <hdiazc@live.com> - 7.0.0-8
- Disable ENABLE_BACKTRACE to drop libbfd dependency:
  Fedora 44's binutils 2.46 libbfd.a references ZSTD_* symbols but
  binutils-devel doesn't expose libzstd as a link dep, causing link
  failure. Upstream provides ENABLE_BACKTRACE=no as the supported knob.
- Drop unused BuildRequires: binutils-devel

* Sat May 02 2026 Hector Diaz <hdiazc@live.com> - 7.0.0-7
- Split SELinux policy into looking-glass-client-selinux subpackage
- Use %%selinux_* scriptlet macros (upgrade-safe install/uninstall/relabel)
- Guard %%postun against firing on upgrades

* Sat May 02 2026 Hector Diaz <hdiazc@live.com> - 7.0.0-6
- Modernize spec: SPDX license, add URL, drop unused SDL2/make BRs
- Switch to %%cmake_build, virtual font provide, normalize Version (B7.0.0 → 7.0.0)
- Add %%check with desktop-file-validate

* Sat Dec 13 2025 Hector Diaz <hdiazc@live.com> - B7.0.0-5
- Fix SE linux module with proper file context and access rules
- Add tmpfiles.d SELinux context application on boot

* Sat Apr 12 2025 Hector Diaz <hdiazc@live.com> - B7.0.0-4
- SE linux module

* Sat Mar 29 2025 Hector Diaz <hdiazc@live.com> - B7.0.0-3
- B7 release

* Sat Jun 29 2024 Hector Diaz <hdiazc@live.com> - B7.0.0-2
- Update to B7-rc1

* Fri Jan 6 2023 Hector Diaz <hdiazc@live.com> - B6.0.0-1
- B6 release

* Sat Feb 26 2022 Hector Diaz <hdiazc@live.com> - B5.0.1-2
- Remote packaged tar.gz

* Sun Feb 13 2022 Hector Diaz <hdiazc@live.com> - B5.0.1-1
- Initial version of the package
