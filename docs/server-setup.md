# Home server: setup guide (Task: Tavern server, B1/B2)

Ricky follows this at the mini PC; Claude wrote it (B1). B2 is done when a Claude Code session on the phone or desktop app can attach to the server. Repos, web hosting, the Cloudflare Tunnel and backups come later (B3, B4).

## 0. The box
Ouvislite AK3V: Intel Celeron N3350 (Apollo Lake, 2 cores, 1.1 GHz, bursts to 2.4 GHz, 6 W), 4 GB RAM (probably soldered, so no upgrade), 64 GB eMMC, 12 V 2.5 A power.

What that means:
- **Enough for the job.** Serving four static sites, git, and one Claude Code session at a time is light. Claude Code does its thinking in the cloud; the box only runs commands.
- **Slow at browser tests.** Playwright checks (Chromium) will run, but slowly. Run one browser at a time, and expect Poly Runner's full suite to take much longer than in a cloud session.
- **Memory is tight.** We add compressed swap in RAM (zram, step 4) so a test run can't knock the box over.
- **eMMC is soldered storage.** It wears out with writes and has no SMART, so we keep logs small (step 4). A second drive (a 2.5" SATA bay under the bottom panel, if this model has one) would carry B4's first backup layer.
- **Risk to test first: Claude Code on an old CPU.** The N3350 has no AVX instructions. Claude Code is mostly tested on newer CPUs. I can't check from here whether it runs on this one, so step 2 tests it **before** anything is wiped.

## 1. What you need
- A USB stick (4 GB or more; it gets erased).
- An Ethernet cable to the router (steadier than Wi-Fi for a server).
- A keyboard and monitor (HDMI) for the install only. Afterwards the box runs with neither.
- Your usual computer, for SSH and to hold the SSH key.
- Anything on the mini PC you want to keep: copy it off now. Step 4 wipes the whole drive.

Make the USB stick: download the Debian 13 live image `debian-live-13.*-amd64-standard.iso` (console only, no desktop; it also contains the installer) from debian.org (Get Debian > Live images). Write it to the stick with balenaEtcher or Rufus (in Rufus choose DD mode if it asks).

## 2. Two quick checks from the live stick (nothing is changed on the box)
No benchmark (Ricky, 2026-12-09: the box works, and B4 backs everything up). Only these two, before the wipe:

Boot from the stick: power on and tap the boot menu key (usually F7 or F11; Esc or Del opens the BIOS, where you can pick the boot device). Choose **Live system**. It logs in by itself (user `user`, password `live`). Ethernet normally connects by itself; check with `ping -c1 deb.debian.org`.

1. **Claude Code runs here?**
   ```
   sudo apt update && sudo apt install -y curl
   curl -fsSL https://claude.ai/install.sh | bash
   ~/.local/bin/claude --version
   ```
   A version number means yes. "Illegal instruction" or a crash means no: stop here and tell Claude before wiping anything. The box can still serve the sites, but the plan changes.
2. **Second drive?** `lsblk -d -o NAME,SIZE,MODEL,TRAN`. The eMMC shows as `mmcblk0`. Any `sda` that isn't the USB stick is a second drive. Look at the bottom panel too: a 2.5" bay counts as "room for a second drive" (B4's first backup layer).

## 3. BIOS settings
Open the BIOS (Del or Esc at power on). Find and set:
- **Restore on AC power loss: Power On**, so the box comes back by itself after a power cut. It's often under Chipset or Power.
- **Boot order:** the eMMC first after the install (the USB stick is only for now).
- Leave Secure Boot as it is; Debian boots either way.

## 4. Install Debian 13 (headless)
Boot the stick again and choose **Start installer** (the text installer is fine).
- Language, location, keyboard: yours. Time zone: Central.
- Hostname: `tavern`. Domain: leave blank.
- **Root password: leave blank.** Your user then gets `sudo`, and root can't log in.
- Your user: name `ricky` (or your choice; the rest of this guide says `ricky`), with a strong password. After step 5 you only need it for `sudo`.
- Partitioning: **Guided - use entire disk**, pick **mmcblk0** (the 64 GB eMMC, *not* the USB stick), **All files in one partition**. Confirm the wipe.
- Software selection: untick everything except **SSH server** and **standard system utilities**. No desktop.
- GRUB: install to the eMMC.
- Remove the stick when it says so; the box reboots into Debian.

Log in at the console, then:
```
sudo apt update && sudo apt full-upgrade -y
sudo apt install -y git tmux curl avahi-daemon zram-tools ufw unattended-upgrades apt-listchanges
sudo timedatectl set-timezone America/Chicago
echo -e 'ALGO=zstd\nPERCENT=50' | sudo tee /etc/default/zramswap && sudo systemctl restart zramswap
sudo mkdir -p /etc/systemd/journald.conf.d && echo -e '[Journal]\nSystemMaxUse=200M' | sudo tee /etc/systemd/journald.conf.d/size.conf
ip -4 addr show | grep inet
```
- `avahi-daemon` makes the box reachable as `tavern.local` on the home network.
- zram gives about 2 GB of compressed swap in RAM. `swapon --show` should list `/dev/zram0`.
- The journald cap keeps logs from wearing the eMMC.
- Note the address on the `inet` line that isn't `127.0.0.1` (like `192.168.1.50/24`). In the router, give the box a **DHCP reservation** so that address never changes.

## 5. SSH keys (log in without a password)
On **your computer** (Windows: PowerShell; Mac/Linux: Terminal):
```
ssh-keygen -t ed25519 -C "ricky-laptop"
```
Press Enter for the default file and set a passphrase. Then copy the public key to the server:
- Mac/Linux: `ssh-copy-id ricky@tavern.local`
- Windows (PowerShell): `type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh ricky@tavern.local "mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"`

Check that `ssh ricky@tavern.local` logs in without asking for the server password. (Your key's passphrase is fine.) Then turn password logins off, on the server:
```
printf 'PasswordAuthentication no\nKbdInteractiveAuthentication no\nPermitRootLogin no\n' | sudo tee /etc/ssh/sshd_config.d/10-tavern.conf
sudo sshd -t && sudo systemctl reload ssh
```
**Keep this SSH window open**, open a second one, and log in again. Only when that works, close the first. If it fails, fix it from the open window or the console: `sudo rm /etc/ssh/sshd_config.d/10-tavern.conf && sudo systemctl reload ssh`.

Back up the key file (`~/.ssh/id_ed25519`) to somewhere safe, like your password manager. If you lose it you'll need the keyboard and monitor again.

## 6. Firewall
Nothing gets in from outside: SSH only from the home network. B3's Cloudflare Tunnel and Claude's Remote Control both connect outwards, so they need no open ports. Use your network from step 4: `192.168.1.50/24` means `192.168.1.0/24`.
```
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from 192.168.1.0/24 to any port 22 proto tcp
sudo ufw enable
sudo ufw status verbose
```
Check that SSH still works from your computer. Also make sure the router has **no port forwarding** to this box.

## 7. Automatic security updates
```
sudo dpkg-reconfigure -plow unattended-upgrades
```
Answer **Yes**. Then let it restart by itself when an update needs a reboot:
```
printf 'Unattended-Upgrade::Automatic-Reboot "true";\nUnattended-Upgrade::Automatic-Reboot-Time "05:30";\n' | sudo tee /etc/apt/apt.conf.d/52tavern-reboot
sudo unattended-upgrade --dry-run --debug 2>&1 | tail -5
```
05:30 Chicago time is a placeholder. At B3 it moves to a time when no nightly sweep is running.

## 8. Claude Code and Remote Control
On the server (over SSH):
```
curl -fsSL https://claude.ai/install.sh | bash
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc && source ~/.bashrc
claude --version
mkdir -p ~/work && cd ~/work
claude
```
In Claude Code, sign in with `/login`. On a box with no browser it shows a link: open it on your phone or computer, sign in, and paste back the code it gives you. Then quit with `/exit`.

Start Remote Control in a `tmux` window, so it keeps running after you close SSH:
```
tmux new -s claude
cd ~/work && claude remote-control
```
Detach with Ctrl-b then d. (`tmux attach -t claude` brings it back.) At B3 this becomes a service that starts at boot, with the repo working copies as its folders.

**Done check (B2):** open the Claude app on your phone or desktop, find the server's session in Claude Code, and ask it to run `uname -a && free -h && df -h /`. An answer from `tavern` means B2 is done.

## 9. Results (send these to Claude)
| Item | Result |
|---|---|
| Claude Code `--version` on the live stick | |
| Second drive or bay? | |
| Server address (reserved) | |
| Remote Control done check | |
