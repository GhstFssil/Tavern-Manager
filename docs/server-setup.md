# Home server: setup guide (Task: Tavern server, B1/B2)

Ricky follows this at the mini PC; Claude wrote it (B1). B2 is done when a Claude Code session on the phone or desktop app can attach to the server. Repos, web hosting, the Cloudflare Tunnel and backups come later (B3, B4).

## 0. The box
Ouvislite AK3V: Intel Celeron N3350 (Apollo Lake, 2 cores, 1.1 GHz, bursts to 2.4 GHz, 6 W), 4 GB RAM (probably soldered, so no upgrade), 64 GB eMMC plus an added 512 GB SSD, 12 V 2.5 A power.

What that means:
- **Enough for the job.** Serving four static sites, git, and one Claude Code session at a time is light. Claude Code does its thinking in the cloud; the box only runs commands.
- **Slow at browser tests.** Playwright checks (Chromium) will run, but slowly. Run one browser at a time, and expect Poly Runner's full suite to take much longer than in a cloud session.
- **Memory is tight.** We add compressed swap in RAM (zram, step 4) so a test run can't knock the box over.
- **Debian goes on the 512 GB SSD** (Ricky, 2026-12-10), not the eMMC: the SSD is faster and bigger and wears better (the eMMC has no SMART). We still keep logs small (step 4). The eMMC is left alone for now; B4 picks a new first backup layer (the eMMC or a USB drive), since the SSD is now the main drive.
- **Risk to test first: Claude Code on an old CPU.** The N3350 has no AVX instructions. Claude Code is mostly tested on newer CPUs. I can't check from here whether it runs on this one, so step 2 tests it **before** anything is wiped.

## 1. What you need
- A USB stick (4 GB or more; it gets erased).
- An Ethernet cable to the router (steadier than Wi-Fi for a server).
- Internet at the screen, if the screen is far from the router: see "Installing away from the router" at the end of this step.
- A keyboard and monitor (HDMI) for the install only. Afterwards the box runs with neither.
- Your usual computer, for SSH and to hold the SSH key.
- Anything on the mini PC you want to keep: copy it off now. Step 4 wipes the whole SSD (the eMMC stays as it is).

Make the USB stick: download the Debian 13 live image `debian-live-13.*-amd64-standard.iso` (console only, no desktop; it also contains the installer) from debian.org (Get Debian > Live images). Write it to the stick with balenaEtcher or Rufus (in Rufus choose DD mode if it asks). On Ubuntu, Etcher isn't needed: right-click the ISO > Open With > Disk Image Writer.

### Installing away from the router
If the screen and the router are in different rooms, set up the box at the screen with other internet, then move it. It needs internet at the screen for step 2's test and step 4's installs (above all the SSH server, the only way in once it has no screen).
- **Best: phone USB tethering.** Plug an Android phone into the box by USB and turn on USB tethering (Settings > Network > Hotspot & tethering). Debian treats it like an Ethernet cable, on the live stick and in the installer. iPhones often don't work this way; use Wi-Fi then.
- **Or Wi-Fi in the installer**, if it lists your network (it shows Wi-Fi only when the card is recognized).
- **Before moving it** (after step 4's commands), let the Ethernet port connect by itself: `ip -br link` shows its name (starts with `en`, like `enp1s0`), then, with that name: `printf 'allow-hotplug enp1s0\niface enp1s0 inet dhcp\n' | sudo tee /etc/network/interfaces.d/ethernet`. Debian only sets up the connection used during the install.
- Check it: `cat /etc/network/interfaces.d/ethernet` shows the two lines, and `sudo ifquery --list --allow=hotplug` lists the port (plain `ifquery --list` shows only `lo`, which is normal). The port reads `DOWN` until a cable is in.
- **Test SSH before moving it:** from your computer, `ssh ricky@tavern.local` over Wi-Fi (not possible over USB tethering: your computer can't see the box there). If that works, it works at the router too.
- **At the router:** plug in Ethernet, power on, and from your computer `ssh ricky@tavern.local`. Do step 4's address (and DHCP reservation, if the router has one) now (the address changes on Ethernet), then carry on from step 5 over SSH; no screen needed.
- No internet at the screen at all: the install still works, but the SSH server can't be installed, and you'd need a screen at the router once (or a long cable).

## 2. Two quick checks from the live stick (nothing is changed on the box)
No benchmark (Ricky, 2026-12-09: the box works, and B4 backs everything up). Only these two, before the wipe:

Boot from the stick: power on and tap the boot menu key (usually F7 or F11; Esc or Del opens the BIOS, where you can pick the boot device). If the stick is listed twice, pick the one starting with **UEFI:**. Choose **Live system**. It logs in by itself (user `user`, password `live`). Ethernet (or phone USB tethering, step 1) normally connects by itself; check with `ping -c1 deb.debian.org`.

1. **Claude Code runs here?**
   ```
   sudo apt update && sudo apt install -y curl
   curl -fsSL https://claude.ai/install.sh | bash
   ~/.local/bin/claude --version
   ```
   The install shows nothing for several minutes while it downloads; wait up to 10. A version number means yes. "Illegal instruction" or a crash means no: stop here and tell Claude before wiping anything. The box can still serve the sites, but the plan changes.
2. **Which disk is which?** `lsblk -d -o NAME,SIZE,MODEL,TRAN`. The eMMC shows as `mmcblk0` (about 64 GB), the SSD as about 512 GB (often `sda`), and the USB stick at the stick's size (it can also be `sda` or `sdb`). Go by the size, and note the SSD's name for step 4.

## 3. BIOS settings
Open the BIOS (Del or Esc at power on). Find and set:
- **Restore on AC power loss: Power On**, so the box comes back by itself after a power cut. It's often under Chipset or Power.
- **Boot order:** the SSD first after the install (the USB stick is only for now). Otherwise the box may keep starting whatever is on the eMMC. On this box's Aptio BIOS (Boot tab): open **UEFI Hard Disk Drive BBS Priorities**, put **debian** first, then set **Boot Option #1** to `UEFI Hard Disk: debian`. The plain `Hard Disk: Lexar SSD` entry is the Legacy one and won't start Debian.
- **State After G3: Power On** is this BIOS's name for the setting above.
- Optional: **Boot mode select** DUAL to UEFI, so Legacy entries can't start by mistake.
- Leave Secure Boot as it is; Debian boots either way.

## 4. Install Debian 13 (headless)
Boot the stick again and choose **Start installer** (the text installer is fine).
- Language, location, keyboard: yours. Time zone: Central.
- Hostname: `tavern`. Domain: leave blank.
- **Root password: leave blank.** Your user then gets `sudo`, and root can't log in.
- Your user: name `ricky` (or your choice; the rest of this guide says `ricky`), with a strong password. After step 5 you only need it for `sudo`.
- Partitioning: **Guided - use entire disk**, pick the **512 GB SSD** (by size: *not* `mmcblk0`, the eMMC, and *not* the USB stick), **All files in one partition**. Confirm the wipe.
- No software selection screen: the live image's installer copies the live system and skips it. So the SSH server is installed by the commands below (`openssh-server`).
- GRUB: install to the SSD. If the box won't boot Debian afterwards (some cheap BIOSes don't boot from an added drive), first check the BIOS boot order above. Still no `debian` entry: boot the stick, Advanced options > Rescue mode, Reinstall GRUB boot loader to the SSD, and answer **Yes** to "Force GRUB installation to the EFI removable media path".
- Remove the stick when it says so; the box reboots into Debian.

Log in at the console. Text too small on a big TV: `sudo dpkg-reconfigure console-setup` (UTF-8, Terminus, 16x32); for bigger still, add `video=1280x720` to `GRUB_CMDLINE_LINUX_DEFAULT` in `/etc/default/grub`, then `sudo update-grub` and reboot. Then:
```
sudo apt update && sudo apt full-upgrade -y
sudo apt install -y openssh-server git tmux curl avahi-daemon zram-tools ufw unattended-upgrades apt-listchanges
sudo timedatectl set-timezone America/Chicago
echo -e 'ALGO=zstd\nPERCENT=50' | sudo tee /etc/default/zramswap && sudo systemctl restart zramswap
sudo mkdir -p /etc/systemd/journald.conf.d && echo -e '[Journal]\nSystemMaxUse=200M' | sudo tee /etc/systemd/journald.conf.d/size.conf
ip -4 addr show | grep inet   # at the router, on Ethernet
```
- `avahi-daemon` makes the box reachable as `tavern.local` on the home network.
- zram gives about 2 GB of compressed swap in RAM. `sudo swapon --show` should list `/dev/zram0` (without `sudo` it says command not found).
- The journald cap (the 5th line) is optional on the SSD; it just keeps logs tidy.
- Each line is its own command: type one, press Enter, wait, then the next. Installed away from the router: do the last line there, not at the screen (the address changes on Ethernet).
- Note the address on the `inet` line that isn't `127.0.0.1` (like `192.168.1.50/24`). In the router, give the box a **DHCP reservation** so that address never changes. Some gateways have none (T-Mobile Home Internet, 2026-12-10): skip it and use `tavern.local`; nothing here needs a fixed address (the firewall allows the whole network).

## 5. SSH keys (log in without a password)
On **your computer** (Windows: PowerShell; Mac/Linux: Terminal):
```
ssh-keygen -t ed25519 -C "ricky-laptop"
```
Press Enter for the default file and set a passphrase. If it says the file already exists, answer `n` and use the key you have. Then copy the public key to the server:
- Mac/Linux (Ubuntu): `ssh-copy-id ricky@tavern.local`
- Windows (PowerShell): `type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh ricky@tavern.local "mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"`

Check that `ssh ricky@tavern.local` logs in without asking for the server password. (Your key's passphrase is fine.) Then turn password logins off, on the server:
```
printf 'PasswordAuthentication no\nKbdInteractiveAuthentication no\nPermitRootLogin no\n' | sudo tee /etc/ssh/sshd_config.d/10-tavern.conf
sudo sshd -t && sudo systemctl reload ssh
```
**Keep this SSH window open**, open a second one, and log in again. Only when that works, close the first. If it fails, fix it from the open window or the console: `sudo rm /etc/ssh/sshd_config.d/10-tavern.conf && sudo systemctl reload ssh`.

Back up the key file (`~/.ssh/id_ed25519`) to somewhere safe, like your password manager. If you lose it you'll need the keyboard and monitor again.

### Wi-Fi off (if you installed over Wi-Fi)
Once SSH works over Ethernet, keep the server on the cable only. `sudo nano /etc/network/interfaces`, put `#` at the start of each line that mentions the Wi-Fi port (`wlp2s0` or similar) and the indented `wpa-` lines under it, save (Ctrl-O, Enter, Ctrl-X), then `sudo reboot` and log in again over SSH. If SSH doesn't come back, plug a screen in and remove the `#`s.

## 6. Firewall
Nothing gets in from outside: SSH only from the home network. B3's Cloudflare Tunnel and Claude's Remote Control both connect outwards, so they need no open ports. Use your network from step 4: `192.168.1.50/24` means `192.168.1.0/24`.
```
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from 192.168.1.0/24 to any port 22 proto tcp
sudo ufw enable   # answer y to the SSH warning
sudo ufw status verbose
```
Check that SSH still works from your computer. Also make sure the router has **no port forwarding** to this box.

## 7. Automatic security updates
```
sudo dpkg-reconfigure -plow unattended-upgrades
```
Answer **Yes**. Then let it restart by itself when an update needs a reboot:
```
printf 'Unattended-Upgrade::Automatic-Reboot "true";\nUnattended-Upgrade::Automatic-Reboot-Time "13:30";\n' | sudo tee /etc/apt/apt.conf.d/52tavern-reboot
sudo unattended-upgrade --dry-run --debug 2>&1 | tail -5
```
13:30 is Ricky's choice (2026-12-10); keep it. It is the server's local time, so check that `timedatectl` shows `America/Chicago` (`sudo timedatectl set-timezone America/Chicago` if not). A reboot stops Remote Control until step 10 makes it a service.

## 8. Claude Code and Remote Control
On the server (over SSH). If Claude Code is already installed on the server and on the PATH (`claude --version` works), skip to `mkdir`:
```
curl -fsSL https://claude.ai/install.sh | bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc && source ~/.bashrc
claude --version
mkdir -p ~/work && cd ~/work
claude
```
If Claude Code asks whether to trust the folder, say yes. Sign in with `/login` (it may ask by itself). On a box with no browser it shows a link: open it on your phone or computer, sign in, and paste back the code it gives you. Then quit with `/exit`.

Start Remote Control in a `tmux` window, so it keeps running after you close SSH:
```
tmux new -s claude
cd ~/work && claude remote-control
```
Detach with Ctrl-b then d. (`tmux attach -t claude` brings it back.) At B3 this becomes a service that starts at boot (step 10).

**Done check (B2):** open the Claude app on your phone or desktop, find the server's session in Claude Code, and ask it to run `uname -a && free -h && df -h /`. An answer from `tavern` means B2 is done.

## 9. Results (send these to Claude)
| Item | Result |
|---|---|
| Claude Code `--version` on the box | 2.1.345 (2026-12-10) |
| `lsblk` (disk names and sizes) | `sda` 476.9G SSD: `/boot/efi`, `/` 472.1G, 3.8G swap; `mmcblk1` 58.2G eMMC, old partitions untouched (looks like Windows); `zram0` 1.8G swap |
| Server address (reserved) | None: the T-Mobile gateway has no DHCP reservation; use `tavern.local` |
| Remote Control done check | Passed (2026-12-10) |

## 10. Remote Control as a service (B3)
Claude wrote the service file on the box (2026-12-11): `~/.config/systemd/user/claude-remote.service`. It runs `claude remote-control --permission-mode bypassPermissions` (no approval prompts, Ricky's choice 2026-12-11; drop the flag to get them back) in `~/work` as you, starts at boot and restarts 30 s after a crash. It is not on yet: only one Remote Control may serve `~/work`, and the tmux one is the one serving this conversation.

Do this over SSH from your computer, not from a Claude session (step 2 ends every session on the box):
```
sudo loginctl enable-linger ricky                    # your services run at boot without a login
tmux kill-session -t claude                          # stop the old one
systemctl --user enable --now claude-remote          # start the service, and at every boot
systemctl --user status claude-remote                # should say "active (running)"
journalctl --user -u claude-remote -n 20             # its output, if something looks wrong
```
Done 2026-12-11 (Ricky): runs fine with no terminal; after a reboot the first start can fail (`getaddrinfo EAI_AGAIN`, network not up yet) and the 30 s retry connects. If it ever keeps exiting, go back to tmux (step 8) and tell Claude what the journal says.

**Done check:** the server shows up in the Claude app again; then `sudo reboot`, wait two minutes, and it shows up again without SSH.

## 11. Repos on the server (B3)
Done by Claude 2026-12-11 (Ricky made `/srv/git`):
- `/srv/git/<repo>.git`: bare copies of all four repos (`tavern-manager`, `bsh-companion`, `poly-runner`, `lifebrained`), every branch and tag. Full history 18 MB in all (Poly Runner 15 MB).
- `~/work/<repo>`: Claude Code's working copies. `origin` is the server copy.
- `/srv/git/hooks/post-receive` (linked into each repo) deploys and releases a pushed `main` (steps 12 and 14).
- The old outside copies are kept in step until B5: see "Mirror until B5" at the end.

## 12. Web server (B3)
Done 2026-12-11 (Ricky installed Caddy, made `/srv/www`, opened ports 80 and 8081-8083 to the home network only):
- `/etc/caddy/Caddyfile` only says `import /srv/www/Caddyfile` (Debian's original is `Caddyfile.orig`). Claude edits `/srv/www/Caddyfile` and reloads without sudo: `caddy reload --config /etc/caddy/Caddyfile`.
- Plain http on port 80 for the real names (`theunassumingtavern.dev`, `poly-runner.`, `bsh-companion.`, `lifebrained.`); the tunnel adds https. At home: landing `http://tavern.local`, Poly Runner `:8081`, BSH `:8082`, Lifebrained `:8083`. These stay on the home network (no internet use).
- `/srv/www/<repo>` is `main` of each repo (Poly Runner: its `site/` folder), put live in one switch by `/srv/git/hooks/deploy <repo>`. A push of `main` to the server deploys at once.
- Poly Runner's downloads (release zips, `latest.json`) aren't there yet: B3 part 5.
- Copies of the server's scripts and unit files: `tools/server/` (on `next`).

## 13. Cloudflare Tunnel (B3)
Ricky moved DNS to Cloudflare and signed `cloudflared` in; Claude did the rest (2026-12-11):
- `cloudflared` comes from Cloudflare's apt repo and is kept up to date by unattended-upgrades (`/etc/apt/apt.conf.d/52unattended-upgrades-cloudflared`), so the service runs it with `--no-autoupdate`.
- Tunnel `tavern` (id `7ecd06eb-d21a-4344-b421-78da0ec824cd`). Its secret is `~/.cloudflared/7ecd06eb-...json` (read-only, yours only; if lost, `cloudflared tunnel token --cred-file <that path> tavern` writes it again). `~/.cloudflared/cert.pem` is the sign-in that lets Claude add DNS names.
- `~/.cloudflared/config.yml` lists which public names reach Caddy on `:80`; any other name gets 404. Cloudflare does the https. No ports are open to the internet and the home IP stays hidden.
- It runs as user service `cloudflared-tavern` (like `claude-remote`: starts at boot, retries after 30 s). Logs: `journalctl --user -u cloudflared-tavern`. Restarting it doesn't touch Claude sessions.
- Test name: `https://test.theunassumingtavern.dev` serves the landing (Caddy is told it's `theunassumingtavern.dev`). Checked 2026-12-11: byte-identical to `/srv/www`, `.git` hidden.
- Moved 2026-12-11 17:50 (Ricky's go): all four real names are now proxied CNAMEs to the tunnel (`cloudflared tunnel route dns --overwrite-dns tavern <name>`; the apex's A records had to be deleted first). Each was checked byte-identical over https. Adding a name: put it in `config.yml`, restart the service, then route it.
- Poly Runner's downloads (`latest.json`, `files/`) live in `/srv/www/.downloads/poly-runner`, refreshed by each release (step 14); `deploy` puts them beside the site.
- Plain http isn't redirected to https (the tunnel token can't change zone settings). Browsers use https for `.dev` anyway; to be thorough, turn on SSL/TLS > Edge Certificates > Always Use HTTPS in the dashboard.

## 14. Releases (B3)
Done by Claude 2026-12-11. `/srv/git/hooks/release <repo>` makes each repo's releases:
- Rules: landing, BSH and Lifebrained release when a `main` change touches anything but `.md` files, `tests/`, `tools/`, `.gitignore`, `.gitattributes`; Poly Runner when `poly-runner.html`, `desktop/`, `tools/build_release.py` or the release hook change.
- Same results, in `/srv/releases/<repo>/<tag>/`: the zip (Poly Runner: game and desktop zips, built by its own `tools/build_release.py`), the SQL file (BSH `campaigns.sql`, Lifebrained `supabase-setup.sql`), `notes.md`, and `release.json` (tag, commit, date). The tag `vN` goes into `/srv/git/<repo>.git`, on the released commit; it is never moved.
- Poly Runner's three.js and fonts come straight from the npm registry (no node needed), cached in `/srv/releases/.deps`. After a build, its downloads page (`latest.json`, `files/`) is refreshed and redeployed.
- It runs by itself after a push of `main` to the server (in the background). By hand: `/srv/git/hooks/release <repo> --force`. Every run is one line in `/srv/releases/release.log`.
- Checked 2026-12-11: the current releases (landing v6, BSH v7, Lifebrained v7, Poly Runner v218) rebuilt on the server matched the earlier releases file for file, SQL included.

## Mirror until B5
GitHub stays in step until Ricky archives it at B5; then this whole section goes (with `post-receive`'s forward, `sync-from-github`, `git-sync.timer` and the token).
- Every push to the server is forwarded to GitHub by `post-receive`. It never forces: if GitHub has moved on, the push says "NOT forwarded" and `/srv/git/forward.log` says why (both sides changed the same branch: merge and push again). The working copies' `github` remote is for reading only.
- `git-sync.timer` (user timer, every 15 min) fetches pushes made on GitHub (cloud sessions) into the server copies, never forcing; refusals go to the same log. A `main` that arrives this way deploys and releases like a push.
- GitHub login: a fine-grained token (four repos, Contents + Workflows read/write, 90 days, made 2026-12-11, expires 2027-03-11) in `~/.git-credentials`. When it expires, make a new one and run the step from the B3 chat again (`read -rsp`, then `printf` into the file).
- GitHub's `release.yml` still makes its own releases from the same commits (same tags); the server never pushes tags there. At B5 each repo's `release.yml` (and Poly Runner's `pages.yml`) goes.
- Moving the sites back to GitHub Pages (Cloudflare dashboard, DNS only, not proxied): apex A records 185.199.108.153, .109, .110, .111; `poly-runner`, `bsh-companion`, `lifebrained` CNAME to `ghstfssil.github.io`.
